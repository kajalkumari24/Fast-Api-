"""
Text Cleaner Module
Cleans and preprocesses text for NLP analysis
"""
import re
import spacy
from typing import List, Tuple

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    import subprocess
    subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
    nlp = spacy.load("en_core_web_sm")


def clean_text(text: str) -> str:
    """
    Clean and preprocess text
    
    Steps:
    1. Convert to lowercase
    2. Remove URLs
    3. Remove email addresses
    4. Remove special characters and digits
    5. Remove extra whitespace
    """
    # Convert to lowercase
    text = text.lower()
    
    # Remove URLs
    text = re.sub(r'http\S+|www\.\S+', '', text)
    
    # Remove email addresses
    text = re.sub(r'\S+@\S+', '', text)
    
    # Remove special characters and digits (keep basic punctuation)
    text = re.sub(r'[^a-zA-Z\s]', ' ', text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text


def remove_stopwords(text: str) -> str:
    """Remove stopwords from text using spaCy"""
    doc = nlp(text)
    filtered_tokens = [token.text for token in doc if not token.is_stop]
    return ' '.join(filtered_tokens)


def remove_punctuation(text: str) -> str:
    """Remove punctuation from text"""
    doc = nlp(text)
    filtered_tokens = [token.text for token in doc if not token.is_punct]
    return ' '.join(filtered_tokens)


def get_tokens(text: str) -> List[str]:
    """Get list of tokens from text"""
    doc = nlp(text)
    return [token.text for token in doc]


def get_lemmas(text: str) -> List[str]:
    """Get lemmas of words from text"""
    doc = nlp(text)
    return [token.lemma_ for token in doc]


def preprocess_text(text: str, remove_stops: bool = True) -> Tuple[str, List[str]]:
    """
    Full preprocessing pipeline
    
    Returns:
    - cleaned text
    - list of tokens
    """
    # Clean
    cleaned = clean_text(text)
    
    # Remove stopwords if requested
    if remove_stops:
        cleaned = remove_stopwords(cleaned)
    
    # Get tokens
    tokens = get_tokens(cleaned)
    
    return cleaned, tokens


def extract_sentences(text: str) -> List[str]:
    """Extract sentences from text"""
    doc = nlp(text)
    return [sent.text.strip() for sent in doc.sents]


def get_pos_tags(text: str) -> List[Tuple[str, str]]:
    """Get POS tags for each token"""
    doc = nlp(text)
    return [(token.text, token.pos_) for token in doc]
