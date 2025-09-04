import os
import sys
from typing import Optional, Tuple, List, Dict
import re
import math
from collections import Counter

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


def _clean_text_for_summarization(text: str) -> str:
    """Clean and prepare text for better summarization."""
    # Remove excessive whitespace and normalize
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Remove page break markers
    text = re.sub(r'----- PAGE BREAK -----', '', text)
    
    # Remove common PDF artifacts but keep important punctuation
    text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}\"\']', ' ', text)
    
    return text.strip()


def _extract_keywords(text: str, top_n: int = 20) -> List[str]:
    """Extract important keywords from text using TF-IDF-like scoring."""
    # Remove common stop words (Thai and English)
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
        'ที่', 'ของ', 'ใน', 'และ', 'หรือ', 'แต่', 'จาก', 'ไป', 'มา', 'ให้', 'กับ', 'โดย', 'เพื่อ', 'ต่อ'
    }
    
    # Split into words and filter
    words = re.findall(r'\b\w+\b', text.lower())
    words = [w for w in words if w not in stop_words and len(w) > 2]
    
    # Count word frequencies
    word_freq = Counter(words)
    
    # Calculate word importance (simple TF-IDF approximation)
    total_words = len(words)
    word_scores = {}
    
    for word, freq in word_freq.items():
        # TF-IDF like scoring: (freq / total_words) * log(total_words / freq)
        tf = freq / total_words
        idf = math.log(total_words / freq) if freq > 0 else 0
        word_scores[word] = tf * idf
    
    # Return top keywords
    sorted_keywords = sorted(word_scores.items(), key=lambda x: x[1], reverse=True)
    return [word for word, score in sorted_keywords[:top_n]]


def _calculate_sentence_importance(sentence: str, keywords: List[str], position: float) -> float:
    """Calculate sentence importance using multiple factors."""
    sentence_lower = sentence.lower()
    words = re.findall(r'\b\w+\b', sentence_lower)
    
    # Keyword density
    keyword_count = sum(1 for word in words if word in keywords)
    keyword_density = keyword_count / len(words) if words else 0
    
    # Sentence length factor (prefer medium-length sentences)
    length_factor = 1.0
    if len(sentence) < 30:
        length_factor = 0.7  # Too short
    elif len(sentence) > 200:
        length_factor = 0.8  # Too long
    else:
        length_factor = 1.0  # Optimal length
    
    # Position factor (earlier sentences are more important)
    position_factor = 1.0 - (position * 0.3)  # Reduce importance by 30% at the end
    
    # Special words that indicate importance
    importance_words = {
        'สำคัญ', 'หลัก', 'สำคัญที่สุด', 'สรุป', 'สรุปได้ว่า', 'โดยสรุป',
        'important', 'main', 'key', 'primary', 'essential', 'crucial',
        'conclusion', 'summary', 'therefore', 'thus', 'hence'
    }
    
    importance_bonus = 0
    for word in importance_words:
        if word in sentence_lower:
            importance_bonus += 0.2
    
    # Calculate final score
    score = (keyword_density * 0.4 + 
             length_factor * 0.3 + 
             position_factor * 0.2 + 
             importance_bonus * 0.1)
    
    return min(score, 1.0)  # Cap at 1.0


def _extract_key_sentences_enhanced(text: str, num_sentences: int = 8) -> List[str]:
    """Enhanced key sentence extraction using multiple algorithms."""
    # Split into sentences more accurately
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 15]
    
    if len(sentences) <= num_sentences:
        return sentences
    
    # Extract keywords
    keywords = _extract_keywords(text)
    
    # Score sentences using enhanced algorithm
    scored_sentences = []
    for i, sentence in enumerate(sentences):
        position = i / len(sentences)
        importance = _calculate_sentence_importance(sentence, keywords, position)
        scored_sentences.append((importance, sentence, i))
    
    # Sort by importance score
    scored_sentences.sort(reverse=True)
    
    # Take top sentences but maintain some diversity
    selected_indices = set()
    key_sentences = []
    
    for score, sentence, original_index in scored_sentences:
        if len(key_sentences) >= num_sentences:
            break
            
        # Add sentence if we don't have too many from the same area
        nearby_count = sum(1 for idx in selected_indices 
                          if abs(idx - original_index) < 3)
        
        if nearby_count < 2:  # Don't cluster too many sentences together
            key_sentences.append(sentence)
            selected_indices.add(original_index)
    
    # Sort back to original order for better flow
    key_sentences.sort(key=lambda x: sentences.index(x))
    
    return key_sentences


def _create_narrative_summary_enhanced(sentences: List[str]) -> str:
    """Create a more coherent narrative summary with better flow."""
    if not sentences:
        return ""
    
    if len(sentences) == 1:
        return sentences[0] + "."
    
    # Enhanced connectors for better flow
    connectors = [
        "นอกจากนี้", "อีกทั้ง", "ในขณะเดียวกัน", "ต่อมา", "ในส่วนนี้", 
        "ในเรื่องของ", "โดยเฉพาะ", "เป็นที่น่าสังเกตว่า", "นอกจากนั้น",
        "furthermore", "moreover", "additionally", "meanwhile", "subsequently",
        "specifically", "notably", "in addition", "further"
    ]
    
    summary_parts = []
    for i, sentence in enumerate(sentences):
        if i == 0:
            summary_parts.append(sentence)
        else:
            # Choose connector based on context
            connector = connectors[i % len(connectors)]
            
            # Check if sentence already starts with a connector
            sentence_lower = sentence.lower()
            if any(conn.lower() in sentence_lower for conn in connectors):
                summary_parts.append(sentence)
            else:
                summary_parts.append(f"{connector} {sentence}")
    
    return ". ".join(summary_parts) + "."


def _summarize_with_ai_enhanced(text: str, summarizer, summary_type: str = 'general') -> str:
    """Enhanced AI summarization with different strategies."""
    try:
        # Adjust parameters based on summary type
        if summary_type == 'concise':
            max_ratio = 0.3
            min_length_factor = 0.1
        elif summary_type == 'detailed':
            max_ratio = 0.6
            min_length_factor = 0.2
        else:  # general
            max_ratio = 0.4
            min_length_factor = 0.15
        
        # For longer texts, use hierarchical summarization
        if len(text) > 2000:
            sections = _split_text_into_sections_enhanced(text)
            section_summaries = []
            
            for section in sections:
                if len(section) > 150:
                    max_len = min(200, max(80, int(len(section) * max_ratio)))
                    min_len = max(60, int(len(section) * min_length_factor))
                    
                    summary = summarizer(
                        section,
                        max_length=max_len,
                        min_length=min_len,
                        do_sample=False,
                        truncation=True,
                        num_beams=4  # Use beam search for better quality
                    )
                    section_summaries.append(summary[0]['summary_text'])
                else:
                    section_summaries.append(section)
            
            # Combine section summaries
            combined = " ".join(section_summaries)
            if len(combined) > 1000:
                # Final summary with better parameters
                final_summary = summarizer(
                    combined,
                    max_length=min(500, int(len(combined) * 0.4)),
                    min_length=min(200, int(len(combined) * 0.15)),
                    do_sample=False,
                    truncation=True,
                    num_beams=4
                )
                return final_summary[0]['summary_text']
            else:
                return combined
        else:
            # For shorter texts
            max_len = min(400, max(120, int(len(text) * max_ratio)))
            min_len = max(80, int(len(text) * min_length_factor))
            
            summary = summarizer(
                text,
                max_length=max_len,
                min_length=min_len,
                do_sample=False,
                truncation=True,
                num_beams=4
            )
            return summary[0]['summary_text']
            
    except Exception as e:
        print(f"Warning: Enhanced AI summarization failed: {e}")
        return None


def _split_text_into_sections_enhanced(text: str) -> List[str]:
    """Enhanced text splitting with better section detection."""
    # Try to split by clear section markers first
    section_markers = [
        r'\n\s*\d+\.\s+',  # Numbered sections
        r'\n\s*[A-Z][A-Z\s]+\n',  # ALL CAPS headers
        r'\n\s*[A-Z][a-z]+[A-Z][a-z]+\s*\n',  # TitleCase headers
        r'\n\s*[-=*]{3,}\s*\n',  # Separator lines
    ]
    
    for marker in section_markers:
        sections = re.split(marker, text)
        if len(sections) > 1:
            return [s.strip() for s in sections if s.strip()]
    
    # Split by paragraphs
    paragraphs = text.split('\n\n')
    if len(paragraphs) >= 3:
        return [p.strip() for p in paragraphs if p.strip()]
    
    # Split by sentences with better grouping
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 20]
    
    # Group sentences into logical sections
    section_size = max(4, len(sentences) // 3)
    sections = []
    
    for i in range(0, len(sentences), section_size):
        section = '. '.join(sentences[i:i+section_size])
        if section:
            sections.append(section + '.')
    
    return sections


def _get_transformer_summarizer_enhanced(lang: str, text: str, model_type: str = 'auto'):
    """Enhanced model selection with more options."""
    try:
        from transformers import pipeline
        import torch
        
        use_thai = (lang == 'th') or _contains_thai(text)
        
        # Model selection based on type and language
        if model_type == 'fast':
            if use_thai:
                model_name = "csebuetnlp/mT5_multilingual_XLSum"
            else:
                model_name = "sshleifer/distilbart-cnn-12-6"  # Faster model
        elif model_type == 'quality':
            if use_thai:
                model_name = "csebuetnlp/mT5_multilingual_XLSum"
            else:
                model_name = "facebook/bart-large-cnn"  # Higher quality
        else:  # auto
            if use_thai:
                model_name = "csebuetnlp/mT5_multilingual_XLSum"
            else:
                model_name = "facebook/bart-large-cnn"
        
        return pipeline(
            "summarization",
            model=model_name,
            device=0 if torch.cuda.is_available() else -1,
        )
    except Exception as e:
        print(f"Warning: Could not load enhanced transformer model: {e}")
        return None


def _contains_thai(text: str) -> bool:
    return re.search(r"[\u0E00-\u0E7F]", text) is not None


def summarize_text_enhanced(text: str, lang: str = 'auto', provider: str = 'auto', 
                          summary_type: str = 'general', model_type: str = 'auto') -> str:
    """
    Enhanced text summarization with multiple strategies and better algorithms.
    
    Args:
        text: Input text to summarize
        lang: Language preference ('th', 'en', 'auto')
        provider: Model provider ('local', 'auto')
        summary_type: Type of summary ('concise', 'detailed', 'general')
        model_type: Model type ('fast', 'quality', 'auto')
    """
    cleaned_text = _clean_text_for_summarization(text)
    if len(cleaned_text) < 100:
        return cleaned_text

    # Use enhanced AI summarization first
    summarizer = _get_transformer_summarizer_enhanced(lang, cleaned_text, model_type)
    if summarizer:
        ai_summary = _summarize_with_ai_enhanced(cleaned_text, summarizer, summary_type)
        if ai_summary:
            return ai_summary.strip()

    # Enhanced fallback to extractive summarization
    # Adjust number of sentences based on summary type
    if summary_type == 'concise':
        num_sentences = max(3, len(cleaned_text) // 500)
    elif summary_type == 'detailed':
        num_sentences = max(6, len(cleaned_text) // 300)
    else:
        num_sentences = max(4, len(cleaned_text) // 400)
    
    key_sentences = _extract_key_sentences_enhanced(cleaned_text, num_sentences)
    return _create_narrative_summary_enhanced(key_sentences)


# Backward compatibility
def summarize_text(text: str, lang: str = 'auto', provider: str = 'auto') -> str:
    """Backward compatibility wrapper for the original function."""
    return summarize_text_enhanced(text, lang, provider, 'general', 'auto')
