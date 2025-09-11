import os
import sys
import requests
from typing import Optional, Dict, Any

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Load .env if present
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass


class TyphoonSummarizerClient:
    """Client for Typhoon Summarizer FastAPI service."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()

    def is_ready(self) -> bool:
        """Check if the Typhoon API service is ready."""
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=5)
            return response.status_code == 200 and response.json().get("model_ready", False)
        except Exception:
            return False

    def get_model_info(self) -> Dict[str, Any]:
        """Get model information from the API."""
        try:
            response = self.session.get(f"{self.base_url}/model-info", timeout=10)
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}

    def summarize(
        self,
        text: str,
        max_length: int = 150,
        min_length: int = 50,
        do_sample: bool = False,
        lang: str = "auto"
    ) -> str:
        """Summarize text using Typhoon API."""
        if not text or len(text.strip()) < 50:
            return text.strip()

        try:
            payload = {
                "text": text,
                "max_length": max_length,
                "min_length": min_length,
                "do_sample": do_sample,
                "lang": lang
            }

            response = self.session.post(
                f"{self.base_url}/summarize",
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                return result.get("summary", "")
            else:
                error_msg = f"API Error: {response.status_code}"
                try:
                    error_detail = response.json().get("detail", "")
                    if error_detail:
                        error_msg += f" - {error_detail}"
                except:
                    pass
                raise RuntimeError(error_msg)

        except requests.exceptions.Timeout:
            raise RuntimeError("API request timed out")
        except requests.exceptions.ConnectionError:
            raise RuntimeError("Cannot connect to Typhoon API service")
        except Exception as e:
            raise RuntimeError(f"Summarization failed: {e}")

    def summarize_long_text(
        self,
        text: str,
        max_chunk_size: int = 1000,
        max_length: int = 150,
        min_length: int = 50,
        lang: str = "auto"
    ) -> str:
        """Summarize long text by splitting into chunks and summarizing each."""
        if len(text) <= max_chunk_size:
            return self.summarize(text, max_length, min_length, False, lang)

        # Split text into chunks
        sentences = text.split('. ')
        chunks = []
        current_chunk = ""

        for sentence in sentences:
            if len(current_chunk) + len(sentence) < max_chunk_size:
                current_chunk += sentence + ". "
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence + ". "

        if current_chunk:
            chunks.append(current_chunk.strip())

        # Summarize each chunk
        chunk_summaries = []
        for chunk in chunks:
            if len(chunk) > 50:  # Only summarize if chunk is long enough
                summary = self.summarize(chunk, max_length, min_length, False, lang)
                chunk_summaries.append(summary)
            else:
                chunk_summaries.append(chunk)

        # Combine summaries
        combined_summary = " ".join(chunk_summaries)

        # If combined summary is still too long, summarize it again
        if len(combined_summary) > max_chunk_size:
            return self.summarize(combined_summary, max_length, min_length, False, lang)
        else:
            return combined_summary


def _contains_thai(text: str) -> bool:
    """Check if text contains Thai characters."""
    return any("\u0E00" <= ch <= "\u0E7F" for ch in text)

# Global client instance
typhoon_client = TyphoonSummarizerClient()