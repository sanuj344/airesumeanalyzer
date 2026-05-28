import spacy
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.utils.logger import setup_logger
from app.config.settings import settings

logger = setup_logger("nlp_service")

# Auto-download spaCy model if missing
nlp = None
try:
    logger.info(f"Attempting to load spaCy model: {settings.MODEL_NAME}")
    nlp = spacy.load(settings.MODEL_NAME)
except OSError:
    logger.warning(f"spaCy model {settings.MODEL_NAME} not found. Attempting to download.")
    try:
        import spacy.cli
        spacy.cli.download(settings.MODEL_NAME)
        nlp = spacy.load(settings.MODEL_NAME)
        logger.info("spaCy model downloaded and loaded successfully.")
    except Exception as e:
        logger.error(f"Failed to auto-download spaCy model: {e}")
        # Soft fallback: create simple blank model
        logger.warning("Falling back to blank 'en' spacy model")
        nlp = spacy.blank("en")

def preprocess_text(text: str) -> str:
    """
    Cleans, tokenizes, removes stopwords, and lemmatizes text using spaCy.
    """
    if not text:
        return ""
    
    # Simple regex pre-clean (remove special characters but keep alphanumeric)
    cleaned = re.sub(r"[^a-zA-Z0-9\s\#\+\-\.]", "", text)
    
    # Process text using spaCy (disable parser and ner for speed)
    doc = nlp(cleaned.lower(), disable=["parser", "ner"])
    
    # Keep alpha tokens, ignore punctuation, whitespace, and generic stopwords
    processed_tokens = []
    for token in doc:
        # Keep custom acronyms/important words even if treated as stop (like 'us', 'in', etc. if relevant)
        if not token.is_stop and not token.is_punct and not token.is_space:
            # Keep lemmatized form
            processed_tokens.append(token.lemma_)
            
    return " ".join(processed_tokens)

def calculate_cosine_similarity(text1: str, text2: str) -> float:
    """
    Calculates TF-IDF Vector Cosine Similarity between two texts.
    Returns value between 0.0 and 1.0 (multiplied by 100 to get %).
    """
    p1 = preprocess_text(text1)
    p2 = preprocess_text(text2)
    
    if not p1.strip() or not p2.strip():
        logger.warning("One of the inputs for similarity is empty after preprocessing.")
        return 0.0
        
    try:
        vectorizer = TfidfVectorizer(token_pattern=r"(?u)\b\w+\b")
        tfidf_matrix = vectorizer.fit_transform([p1, p2])
        sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
        score = float(sim[0][0])
        # Return percentage rounded to 2 decimal places
        return round(score * 100, 2)
    except Exception as e:
        logger.error(f"Failed to calculate similarity: {e}")
        return 0.0
