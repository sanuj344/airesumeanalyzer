import re
from typing import List

def normalize_whitespace(text: str) -> str:
    """Collapses multiple whitespace characters into a single space."""
    return re.sub(r"\s+", " ", text).strip()

def remove_special_characters(text: str, keep_chars: str = "#.+") -> str:
    """Removes special characters, optionally preserving specified ones (useful for skill names like c++, c#)."""
    escaped = re.escape(keep_chars)
    pattern = rf"[^a-zA-Z0-9\s{escaped}]"
    return re.sub(pattern, " ", text)

def truncate_text(text: str, max_length: int = 5000) -> str:
    """Truncates text for safe DB storage / display, appending ellipsis."""
    if len(text) <= max_length:
        return text
    return text[:max_length].rsplit(" ", 1)[0] + "..."

def extract_email(text: str) -> str | None:
    """Extracts first valid email found in text."""
    match = re.search(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)
    return match.group(0) if match else None

def extract_phone(text: str) -> str | None:
    """Extracts first valid phone number found in text."""
    match = re.search(r"[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}", text)
    return match.group(0) if match else None

def word_count(text: str) -> int:
    """Returns count of words in text."""
    return len(text.split())

def sentence_count(text: str) -> int:
    """Returns approximate sentence count."""
    return max(1, len(re.split(r"[.!?]+", text)))

def get_top_n_words(text: str, n: int = 10, min_length: int = 3) -> List[str]:
    """Returns top N most frequent words of at least min_length characters."""
    words = re.findall(rf"\b[a-zA-Z]{{{min_length},}}\b", text.lower())
    freq: dict = {}
    for word in words:
        freq[word] = freq.get(word, 0) + 1
    sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return [w for w, _ in sorted_words[:n]]
