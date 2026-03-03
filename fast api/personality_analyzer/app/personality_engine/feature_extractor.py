"""
Feature Extractor Module
Extracts linguistic and psychological features from text
"""
import spacy
from collections import Counter
from typing import Dict, List, Tuple

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    import subprocess
    subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
    nlp = spacy.load("en_core_web_sm")


# ==================== Word Category Lists ====================

# Leadership words
LEADERSHIP_WORDS = {
    'led', 'managed', 'organized', 'directed', 'coordinated', 'supervised',
    'mentored', 'coached', 'guided', 'headed', 'controlled', 'governed',
    'oversaw', 'administered', 'executed', 'implemented', 'strategized',
    'planned', 'allocated', 'delegated', 'motivated', 'inspired', 'empowered',
    'achieved', 'accomplished', 'delivered', 'spearheaded', 'pioneered',
    'launched', 'established', 'built', 'created', 'developed'
}

# Analytical words
ANALYTICAL_WORDS = {
    'analyzed', 'analysis', 'researched', 'investigated',
    'examined', 'evaluated', 'assessed', 'measured', 'tested', 'verified',
    'identified', 'determined', 'calculated', 'computed', 'processed',
    'optimized', 'improved', 'enhanced', 'solved', 'resolved', 'troubleshot',
    'diagnosed', 'designed', 'architected', 'modeled', 'simulated',
    'quantified', 'forecast', 'predicted', 'modeled'
}

# Social/Communication words
SOCIAL_WORDS = {
    'collaborated', 'collaborated', 'cooperated', 'worked', 'team',
    'communicated', 'presented', 'negotiated', 'persuaded', 'influenced',
    'interacted', 'engaged', 'networked', 'connected', 'supported',
    'assisted', 'helped', 'served', 'mentored', 'coached', 'guided',
    'facilitated', 'mediated', 'resolved', 'addressed', 'discussed'
}

# Creative/Innovation words
CREATIVITY_WORDS = {
    'created', 'designed', 'innovated', 'invented', 'developed',
    'conceptualized', 'imagined', 'envisioned', 'brainstormed',
    'initiated', 'proposed', 'suggested', 'improved', 'enhanced',
    'revolutionized', 'transformed', 'pioneered', 'experimented',
    'explored', 'discovered', 'invented', 'originated'
}

# Technical words (common tech terms)
TECHNICAL_WORDS = {
    'programming', 'coding', 'software', 'hardware', 'database', 'server',
    'cloud', 'api', 'frontend', 'backend', 'fullstack', 'mobile', 'web',
    'algorithm', 'data', 'machine', 'learning', 'ai', 'ml', 'deep',
    'neural', 'network', 'security', 'cybersecurity', 'infrastructure',
    'devops', 'agile', 'scrum', 'testing', 'debugging', 'deployment'
}

# Emotional/Empathy words
EMOTIONAL_WORDS = {
    'passionate', 'enthusiastic', 'motivated', 'committed', 'dedicated',
    'caring', 'compassionate', 'empathetic', 'understanding', 'patient',
    'kind', 'generous', 'supportive', 'encouraging', 'positive',
    'optimistic', 'confident', 'resilient', 'adaptable', 'flexible'
}

# First-person pronouns
FIRST_PERSON_PRONOUNS = {'i', 'me', 'my', 'mine', 'myself', 'we', 'us', 'our', 'ours', 'ourselves'}

# Introvert indicators
INTROVERT_WORDS = {
    'independent', 'self', 'autonomous', 'solitary', 'private',
    'reserved', 'quiet', 'thoughtful', 'contemplative', 'reflective'
}


# ==================== Feature Extraction Functions ====================

def calculate_sentiment_score(text: str) -> float:
    """
    Calculate basic sentiment score (-1 to 1)
    Using simple word-based approach
    """
    positive_words = {'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic',
                     'love', 'like', 'enjoy', 'happy', 'pleased', 'proud', 'successful',
                     'achieved', 'accomplished', 'improved', 'enhanced', 'positive'}
    
    negative_words = {'bad', 'poor', 'terrible', 'awful', 'worst', 'hate', 'dislike',
                     'sad', 'angry', 'frustrated', 'disappointed', 'failed', 'failure',
                     'problem', 'issue', 'difficulty', 'challenge', 'negative'}
    
    text_lower = text.lower()
    words = text_lower.split()
    
    pos_count = sum(1 for word in words if word in positive_words)
    neg_count = sum(1 for word in words if word in negative_words)
    
    total = pos_count + neg_count
    if total == 0:
        return 0.0
    
    return (pos_count - neg_count) / total


def count_word_frequency(text: str, word_set: set) -> int:
    """Count occurrences of words from a specific category"""
    words = text.lower().split()
    return sum(1 for word in words if word in word_set)


def calculate_word_density(text: str, word_set: set) -> float:
    """Calculate density of specific word category (0-1)"""
    words = text.lower().split()
    if not words:
        return 0.0
    
    category_count = sum(1 for word in words if word in word_set)
    return category_count / len(words)


def count_first_person_pronouns(text: str) -> int:
    """Count first-person pronoun usage"""
    words = text.lower().split()
    return sum(1 for word in words if word in FIRST_PERSON_PRONOUNS)


def calculate_first_person_ratio(text: str) -> float:
    """Calculate ratio of first-person pronouns to total words"""
    words = text.lower().split()
    if not words:
        return 0.0
    
    fp_count = count_first_person_pronouns(text)
    return fp_count / len(words)


def extract_features(text: str) -> Dict[str, float]:
    """
    Extract all features from text
    
    Returns dictionary of feature scores
    """
    text_lower = text.lower()
    words = text_lower.split()
    word_count = len(words)
    
    if word_count == 0:
        return {
            'sentiment_score': 0.0,
            'leadership_frequency': 0.0,
            'technical_density': 0.0,
            'emotional_density': 0.0,
            'first_person_ratio': 0.0,
            'analytical_frequency': 0.0,
            'social_frequency': 0.0,
            'creativity_frequency': 0.0,
            'introvert_indicator': 0.0,
        }
    
    # Calculate features
    features = {
        'sentiment_score': calculate_sentiment_score(text),
        'leadership_frequency': count_word_frequency(text, LEADERSHIP_WORDS) / word_count * 100,
        'technical_density': calculate_word_density(text, TECHNICAL_WORDS) * 100,
        'emotional_density': calculate_word_density(text, EMOTIONAL_WORDS) * 100,
        'first_person_ratio': calculate_first_person_ratio(text) * 100,
        'analytical_frequency': count_word_frequency(text, ANALYTICAL_WORDS) / word_count * 100,
        'social_frequency': count_word_frequency(text, SOCIAL_WORDS) / word_count * 100,
        'creativity_frequency': count_word_frequency(text, CREATIVITY_WORDS) / word_count * 100,
        'introvert_indicator': count_word_frequency(text, INTROVERT_WORDS) / word_count * 100,
    }
    
    return features


def get_nlp_analysis(text: str) -> Dict:
    """
    Get comprehensive NLP analysis using spaCy
    
    Returns detailed linguistic analysis
    """
    doc = nlp(text)
    
    return {
        'word_count': len([token for token in doc if not token.is_punct and not token.is_space]),
        'sentence_count': len(list(doc.sents)),
        'avg_word_length': sum(len(token.text) for token in doc if not token.is_punct) / max(len(doc), 1),
        'noun_count': sum(1 for token in doc if token.pos_ == 'NOUN'),
        'verb_count': sum(1 for token in doc if token.pos_ == 'VERB'),
        'adj_count': sum(1 for token in doc if token.pos_ == 'ADJ'),
        'entities': [(ent.text, ent.label_) for ent in doc.ents],
    }
