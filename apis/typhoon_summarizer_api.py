import os
import sys
from typing import List, Dict, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Load .env if present
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass


class SummarizeRequest(BaseModel):
    text: str
    max_length: Optional[int] = 220
    min_length: Optional[int] = 80
    do_sample: Optional[bool] = False
    lang: Optional[str] = "auto"


class SummarizeResponse(BaseModel):
    summary: str
    model: str
    input_length: int
    output_length: int
    processing_time: float
    compression_ratio: float


class TyphoonSummarizer:
    """FastAPI-based summarizer using SCB10X/typhoon-7b model."""

    def __init__(self, model_name: str | None = None):
        # Use SCB10X/typhoon-7b model
        self.model_name = model_name or os.environ.get("TYPHOON_MODEL_NAME", "scb10x/typhoon-7b")
        self.tokenizer = None
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load the Typhoon model and tokenizer."""
        try:
            print(f"Loading {self.model_name} model...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None
            )
            
            if torch.cuda.is_available():
                print("Model loaded on GPU")
            else:
                print("Model loaded on CPU")
                
            # Set pad token if not exists
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
                
        except Exception as e:
            print(f"Error loading model: {e}")
            raise RuntimeError(f"Failed to load {self.model_name}: {e}")

    def is_ready(self) -> bool:
        return self.tokenizer is not None and self.model is not None

    def _contains_thai(self, text: str) -> bool:
        return any("\u0E00" <= ch <= "\u0E7F" for ch in text)

    def _build_prompt(self, text: str, lang: str) -> str:
        """Build enhanced prompt for better summarization."""
        is_thai = (lang == "th") or (lang == "auto" and self._contains_thai(text))
        
        if is_thai:
            prompt = f"""<|im_start|>user
กรุณาสรุปข้อความต่อไปนี้ให้กระชับและครอบคลุมประเด็นสำคัญ โดยเน้น:

1. ประเด็นหลักและข้อเท็จจริงสำคัญ
2. การวิเคราะห์และข้อสรุปที่สำคัญ
3. ข้อมูลเชิงตัวเลขหรือสถิติที่เกี่ยวข้อง
4. การเชื่อมโยงระหว่างประเด็นต่างๆ
5. สรุปที่อ่านง่ายและเข้าใจได้ทันที

ข้อความ:
{text}<|im_end|>
<|im_start|>assistant
สรุปสาระสำคัญ:"""
        else:
            prompt = f"""<|im_start|>user
Please provide a comprehensive summary of the following text, focusing on:

1. Key points and important facts
2. Critical analysis and conclusions
3. Relevant numerical data or statistics
4. Connections between different topics
5. Clear and immediately understandable summary

Text:
{text}<|im_end|>
<|im_start|>assistant
Summary:"""
        
        return prompt

    def _generate_summary(self, prompt: str, max_length: int, min_length: int, do_sample: bool) -> str:
        """Generate enhanced summary using the model."""
        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=2048
        )
        
        if torch.cuda.is_available():
            inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model.generate(
                inputs["input_ids"],
                attention_mask=inputs.get("attention_mask"),
                max_new_tokens=max_length,
                min_new_tokens=min_length,
                do_sample=do_sample,
                temperature=0.3 if do_sample else 1.0,  # Lower temperature for more focused output
                top_p=0.85 if do_sample else 1.0,       # More focused sampling
                top_k=40 if do_sample else 0,           # More focused token selection
                repetition_penalty=1.15,               # Reduce repetition
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                no_repeat_ngram_size=3,                # Prevent repetitive phrases
                early_stopping=True
            )
        
        # Decode only the generated part (excluding the input prompt)
        generated_tokens = outputs[0][inputs["input_ids"].shape[1]:]
        summary = self.tokenizer.decode(generated_tokens, skip_special_tokens=True).strip()
        
        return summary

    def _chunk_text_by_tokens(self, text: str, chunk_tokens: int = 1000, overlap_tokens: int = 100) -> List[str]:
        """Split text into chunks based on token count."""
        tokens = self.tokenizer.encode(text, add_special_tokens=False)
        chunks = []
        start = 0
        
        while start < len(tokens):
            end = min(start + chunk_tokens, len(tokens))
            chunk_ids = tokens[start:end]
            chunks.append(self.tokenizer.decode(chunk_ids, skip_special_tokens=True))
            
            if end == len(tokens):
                break
            start = max(0, end - overlap_tokens)
        
        return chunks

    def summarize(
        self,
        text: str,
        max_length: int = 220,
        min_length: int = 80,
        do_sample: bool = False,
        lang: str = "auto"
    ) -> str:
        """Enhanced summarization using Typhoon model with improved analysis."""
        if not self.is_ready():
            raise RuntimeError("Model is not ready. Please check model loading.")
        
        if not text or len(text.strip()) < 50:
            return text.strip()

        try:
            # For short texts, summarize directly with enhanced prompt
            if len(text) <= 2000:
                prompt = self._build_prompt(text, lang)
                return self._generate_summary(prompt, max_length, min_length, do_sample)
            
            # For long texts, use hierarchical summarization
            # 1. First pass: Extract key points
            key_points_prompt = self._build_key_points_prompt(text, lang)
            key_points = self._generate_summary(key_points_prompt, max_length//2, min_length//2, False)
            
            # 2. Second pass: Summarize chunks
            chunks = self._chunk_text_by_tokens(text, chunk_tokens=800, overlap_tokens=100)
            chunk_summaries = []
            
            for i, chunk in enumerate(chunks):
                if len(chunk.strip()) > 50:
                    chunk_prompt = self._build_prompt(chunk, lang)
                    chunk_summary = self._generate_summary(chunk_prompt, max_length//3, min_length//3, False)
                    chunk_summaries.append(f"ส่วนที่ {i+1}: {chunk_summary}")
                else:
                    chunk_summaries.append(f"ส่วนที่ {i+1}: {chunk}")
            
            # 3. Final pass: Combine key points and chunk summaries
            combined_text = f"ประเด็นสำคัญ: {key_points}\n\nรายละเอียดแต่ละส่วน:\n" + "\n".join(chunk_summaries)
            final_prompt = self._build_prompt(combined_text, lang)
            final_summary = self._generate_summary(final_prompt, max_length, min_length, False)
            
            return final_summary.strip()
                
        except Exception as e:
            raise RuntimeError(f"Summarization failed: {e}")

    def _build_key_points_prompt(self, text: str, lang: str) -> str:
        """Build prompt specifically for extracting key points."""
        is_thai = (lang == "th") or (lang == "auto" and self._contains_thai(text))
        
        if is_thai:
            prompt = f"""<|im_start|>user
กรุณาแยกประเด็นสำคัญ 5-8 ประเด็นจากข้อความต่อไปนี้ โดยเน้น:
- ข้อเท็จจริงหลัก
- ข้อมูลสำคัญ
- การวิเคราะห์ที่สำคัญ
- ข้อสรุปที่เกี่ยวข้อง

ข้อความ:
{text}<|im_end|>
<|im_start|>assistant
ประเด็นสำคัญ:"""
        else:
            prompt = f"""<|im_start|>user
Please extract 5-8 key points from the following text, focusing on:
- Main facts
- Important data
- Critical analysis
- Relevant conclusions

Text:
{text}<|im_end|>
<|im_start|>assistant
Key Points:"""
        
        return prompt

    def get_model_info(self) -> Dict[str, str]:
        return {
            "model_name": self.model_name,
            "model_type": "Typhoon-7B",
            "device": "cuda" if torch.cuda.is_available() else "cpu",
            "ready": str(self.is_ready())
        }


# Global summarizer instance
summarizer = TyphoonSummarizer()

# FastAPI app
app = FastAPI(
    title="Typhoon Text Summarizer API",
    description="FastAPI service for text summarization using SCB10X/typhoon-7b",
    version="1.0.0"
)


@app.get("/")
async def root():
    return {
        "message": "Typhoon Text Summarizer API",
        "version": "1.0.0",
        "model_info": summarizer.get_model_info()
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "model_ready": summarizer.is_ready(),
        "model_info": summarizer.get_model_info()
    }


@app.post("/summarize", response_model=SummarizeResponse)
async def summarize_text(request: SummarizeRequest):
    try:
        if not request.text:
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        # Start timing
        import time
        start_time = time.time()
        
        input_length = len(request.text)
        summary = summarizer.summarize(
            text=request.text,
            max_length=request.max_length,
            min_length=request.min_length,
            do_sample=request.do_sample,
            lang=request.lang
        )
        
        # Calculate timing and statistics
        end_time = time.time()
        processing_time = end_time - start_time
        output_length = len(summary)
        compression_ratio = (1 - output_length / input_length) * 100 if input_length > 0 else 0
        
        return SummarizeResponse(
            summary=summary,
            model=summarizer.model_name,
            input_length=input_length,
            output_length=output_length,
            processing_time=processing_time,
            compression_ratio=compression_ratio
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/model-info")
async def get_model_info():
    return summarizer.get_model_info()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
