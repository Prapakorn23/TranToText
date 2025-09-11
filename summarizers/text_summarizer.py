import os
import sys
from typing import Optional, Tuple
import re

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

try:
	from apis.typhoon_client import typhoon_client
	_HAS_TYPHOON = True
except Exception as e:
	print(f"Warning: Could not import Typhoon client: {e}")
	_HAS_TYPHOON = False


def _clean_text_for_summarization(text: str) -> str:
    """Clean and prepare text for better summarization."""
    # Remove excessive whitespace and normalize
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Remove page break markers
    text = re.sub(r'----- PAGE BREAK -----', '', text)
    
    # Remove common PDF artifacts but keep important punctuation
    text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}\"\']', ' ', text)
    
    return text.strip()


def _extract_key_sentences(text: str, num_sentences: int = 8) -> list:
    """Extract key sentences that represent the main content."""
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 20]
    
    if len(sentences) <= num_sentences:
        return sentences
    
    # Simple scoring based on length and position
    scored_sentences = []
    for i, sentence in enumerate(sentences):
        score = len(sentence) * 0.3  # Length factor
        score += (1.0 - i / len(sentences)) * 0.7  # Position factor (earlier = higher)
        scored_sentences.append((score, sentence))
    
    # Sort by score and take top sentences
    scored_sentences.sort(reverse=True)
    key_sentences = [s[1] for s in scored_sentences[:num_sentences]]
    
    # Sort back to original order to maintain flow
    key_sentences.sort(key=lambda x: sentences.index(x))
    return key_sentences


def _create_narrative_summary(sentences: list) -> str:
    """Create a flowing narrative summary from key sentences."""
    if not sentences:
        return ""
    
    if len(sentences) == 1:
        return sentences[0] + "."
    
    # Join sentences with appropriate connectors
    summary_parts = []
    for i, sentence in enumerate(sentences):
        if i == 0:
            summary_parts.append(sentence)
        else:
            # Add connectors to make it flow better
            connectors = ["นอกจากนี้", "อีกทั้ง", "ในขณะเดียวกัน", "ต่อมา", "ในส่วนนี้", "ในเรื่องของ"]
            connector = connectors[i % len(connectors)]
            summary_parts.append(f"{connector} {sentence}")
    
    return ". ".join(summary_parts) + "."


def _summarize_with_ai(text: str, summarizer) -> str:
    """Use AI to create a more detailed, narrative summary."""
    try:
        # For longer texts, create a more comprehensive summary
        if len(text) > 2000:
            # Split into sections and summarize each
            sections = _split_text_into_sections(text)
            section_summaries = []
            
            for section in sections:
                if len(section) > 100:
                    summary = summarizer(
                        section,
                        max_length=min(180, max(60, len(section) // 3)),
                        min_length=60,
                        do_sample=False,
                        truncation=True
                    )
                    section_summaries.append(summary[0]['summary_text'])
                else:
                    section_summaries.append(section)
            
            # Combine section summaries into a narrative
            combined = " ".join(section_summaries)
            if len(combined) > 800:
                # Final summary to make it more coherent
                final_summary = summarizer(
                    combined,
                    max_length=420,
                    min_length=160,
                    do_sample=False,
                    truncation=True
                )
                return final_summary[0]['summary_text']
            else:
                return combined
        else:
            # For shorter texts, create a detailed summary
            summary = summarizer(
                text,
                max_length=min(320, max(120, len(text) // 2)),
                min_length=80,
                do_sample=False,
                truncation=True
            )
            return summary[0]['summary_text']
            
    except Exception as e:
        print(f"Warning: AI summarization failed: {e}")
        return None


def _split_text_into_sections(text: str) -> list:
    """Split text into logical sections for better summarization."""
    # Split by paragraphs or major breaks
    paragraphs = text.split('\n\n')
    if len(paragraphs) < 2:
        # Split by sentences if no clear paragraphs
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # Group sentences into sections
        section_size = max(3, len(sentences) // 4)
        sections = []
        for i in range(0, len(sentences), section_size):
            section = '. '.join(sentences[i:i+section_size])
            if section:
                sections.append(section + '.')
        return sections
    else:
        return [p.strip() for p in paragraphs if p.strip()]


def _contains_thai(text: str) -> bool:
    return re.search(r"[\u0E00-\u0E7F]", text) is not None


def _get_transformer_summarizer(lang: str, text: str):
    """Choose model based on language preference or detected script."""
    try:
        from transformers import pipeline
        import torch
        
        use_thai = (lang == 'th') or _contains_thai(text)
        if use_thai:
            model_name = "csebuetnlp/mT5_multilingual_XLSum"  # supports Thai
        else:
            model_name = "facebook/bart-large-cnn"
        return pipeline(
            "summarization",
            model=model_name,
            device=0 if torch.cuda.is_available() else -1,
        )
    except Exception as e:
        print(f"Warning: Could not load transformer model: {e}")
        return None


def summarize_text(text: str, lang: str = 'auto', provider: str = 'auto') -> str:
    """
    Create a flowing, narrative summary that reads like a story
    rather than bullet points or short sentences.

    lang: 'th' to force Thai summary, 'auto' to auto-detect
    """
    cleaned_text = _clean_text_for_summarization(text)
    if len(cleaned_text) < 100:
        return cleaned_text

    use_typhoon = provider in ('typhoon', 'auto') and _HAS_TYPHOON
    if use_typhoon:
        try:
            if typhoon_client.is_ready():
                return typhoon_client.summarize_long_text(cleaned_text, lang=lang)
            if provider == 'typhoon':
                return "ไม่สามารถเรียกใช้บริการสรุปด้วย Typhoon ได้ โปรดตรวจสอบ Typhoon API service แล้วลองใหม่อีกครั้ง"
        except Exception as e:
            print(f"Typhoon summarization failed: {e}")
            if provider == 'typhoon':
                return "ไม่สามารถเรียกใช้บริการสรุปด้วย Typhoon ได้ โปรดตรวจสอบ Typhoon API service แล้วลองใหม่อีกครั้ง"
            # else: fall through to local summarizer

    # Fallback to transformer models
    summarizer = _get_transformer_summarizer(lang, cleaned_text)
    if summarizer:
        ai_summary = _summarize_with_ai(cleaned_text, summarizer)
        if ai_summary:
            return ai_summary.strip()

    # Final fallback to extractive summarization
    key_sentences = _extract_key_sentences(cleaned_text)
    return _create_narrative_summary(key_sentences)