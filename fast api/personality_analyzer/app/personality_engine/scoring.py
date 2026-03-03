"""
Personality Scoring Engine
Maps linguistic features to Big Five personality traits
"""
from typing import Dict, List, Tuple
import math

from app.personality_engine.feature_extractor import extract_features


# ==================== Big Five Scoring Weights ====================

# Each trait is calculated using weighted combinations of features
# Values are normalized to 0-100 scale

def calculate_openness(features: Dict[str, float]) -> float:
    """
    Openness: Creative, curious, and open to new experiences
    
    Indicators:
    - Creativity words (high = more open)
    - Analytical words (high = more open to new ideas)
    - First-person ratio (moderate indicates self-expression)
    """
    creativity = features.get('creativity_frequency', 0)
    analytical = features.get('analytical_frequency', 0)
    first_person = features.get('first_person_ratio', 0)
    
    # Openness formula (explainable)
    # Base score + weighted components
    openness = 30 + (creativity * 2) + (analytical * 1.5) + (first_person * 0.5)
    
    # Normalize to 0-100
    return min(100, max(0, openness))


def calculate_conscientiousness(features: Dict[str, float]) -> float:
    """
    Conscientiousness: Organized, responsible, and dependable
    
    Indicators:
    - Leadership words (high = organized, takes charge)
    - Analytical words (high = methodical)
    - Technical density (high = focused on technical details)
    """
    leadership = features.get('leadership_frequency', 0)
    analytical = features.get('analytical_frequency', 0)
    technical = features.get('technical_density', 0)
    
    # Conscientiousness formula
    conscientiousness = 25 + (leadership * 1.8) + (analytical * 1.5) + (technical * 1.2)
    
    return min(100, max(0, conscientiousness))


def calculate_extraversion(features: Dict[str, float]) -> float:
    """
    Extraversion: Outgoing, energetic, and sociable
    
    Indicators:
    - Social words (high = more extraverted)
    - First-person pronouns (high can indicate social focus)
    - Introvert indicators (low = more extraverted)
    """
    social = features.get('social_frequency', 0)
    first_person = features.get('first_person_ratio', 0)
    introvert = features.get('introvert_indicator', 0)
    
    # Extraversion formula
    extraversion = 30 + (social * 2.5) + (first_person * 0.3) - (introvert * 1.5)
    
    return min(100, max(0, extraversion))


def calculate_agreeableness(features: Dict[str, float]) -> float:
    """
    Agreeableness: Cooperative, trusting, and helpful
    
    Indicators:
    - Social words (high = cooperative)
    - Emotional words (high = empathetic)
    - Leadership (moderate - too high might indicate dominance)
    """
    social = features.get('social_frequency', 0)
    emotional = features.get('emotional_density', 0)
    leadership = features.get('leadership_frequency', 0)
    
    # Agreeableness formula
    # Too much leadership might reduce agreeableness
    agreeableness = 35 + (social * 1.8) + (emotional * 2) - (leadership * 0.3)
    
    return min(100, max(0, agreeableness))


def calculate_neuroticism(features: Dict[str, float]) -> float:
    """
    Neuroticism: Emotional instability and negative emotions
    
    Indicators:
    - Sentiment (negative = higher neuroticism)
    - Emotional words (can indicate emotional reactivity)
    """
    sentiment = features.get('sentiment_score', 0)
    emotional = features.get('emotional_density', 0)
    
    # Neuroticism formula (inverse - lower sentiment = higher neuroticism)
    # Also considers emotional word usage
    neuroticism = 30 + ((1 - sentiment) * 15) + (emotional * 0.3)
    
    return min(100, max(0, neuroticism))


def determine_communication_style(
    openness: float,
    conscientiousness: float,
    extraversion: float,
    agreeableness: float
) -> str:
    """
    Determine communication style based on trait scores
    
    Returns one of:
    - Analytical: High openness, high conscientiousness
    - Expressive: High extraversion, high openness
    - Amiable: High agreeableness, moderate extraversion
    - Driver: High conscientiousness, lower agreeableness
    - Balanced: Well-rounded scores
    """
    # Calculate dominant traits
    traits = {
        'openness': openness,
        'conscientiousness': conscientiousness,
        'extraversion': extraversion,
        'agreeableness': agreeableness
    }
    
    max_trait = max(traits, key=traits.get)
    max_value = traits[max_trait]
    
    # Determine style based on dominant traits
    if openness > 70 and conscientiousness > 65:
        return "Analytical"
    elif extraversion > 65 and openness > 60:
        return "Expressive"
    elif agreeableness > 70 and extraversion > 50:
        return "Amiable"
    elif conscientiousness > 65 and agreeableness < 55:
        return "Driver"
    else:
        return "Balanced"


def get_role_recommendations(
    openness: float,
    conscientiousness: float,
    extraversion: float,
    agreeableness: float,
    analytical: float,
    technical: float,
    leadership: float
) -> List[str]:
    """
    Get recommended job roles based on personality traits
    
    Returns list of recommended roles
    """
    roles = []
    
    # Analytical roles
    if analytical > 5 or technical > 3:
        if openness > 60:
            roles.extend(["Data Scientist", "Machine Learning Engineer", "Research Scientist"])
        if conscientiousness > 55:
            roles.extend(["Data Analyst", "Backend Developer", "System Analyst"])
    
    # Leadership roles
    if leadership > 4:
        if conscientiousness > 55 and agreeableness > 45:
            roles.extend(["Project Manager", "Team Lead", "Technical Manager"])
        if extraversion > 50:
            roles.extend(["Product Manager", "CTO", "Director"])
    
    # Creative roles
    if openness > 65:
        roles.extend(["UX Designer", "Product Designer", "Creative Director"])
        if technical > 2:
            roles.extend(["Frontend Developer", "Full Stack Developer"])
    
    # Social roles
    if extraversion > 55 and agreeableness > 60:
        roles.extend(["Sales Representative", "Customer Success Manager", "Account Manager"])
        if openness > 50:
            roles.extend(["Marketing Manager", "Business Development"])
    
    # Detail-oriented roles
    if conscientiousness > 65:
        roles.extend(["Quality Assurance", "Accountant", "Operations Manager"])
        if technical > 2:
            roles.extend(["DevOps Engineer", "Security Analyst"])
    
    # Default roles if no specific match
    if not roles:
        roles = ["Software Engineer", "Business Analyst", "Consultant"]
    
    # Remove duplicates and limit to 5
    unique_roles = list(dict.fromkeys(roles))
    return unique_roles[:5]


def calculate_personality_scores(text: str) -> Dict:
    """
    Main function to calculate personality scores
    
    Takes raw text input and returns:
    - Big Five trait scores (0-100)
    - Communication style
    - Recommended roles
    - Feature scores
    """
    # Extract features
    features = extract_features(text)
    
    # Calculate Big Five traits
    openness = calculate_openness(features)
    conscientiousness = calculate_conscientiousness(features)
    extraversion = calculate_extraversion(features)
    agreeableness = calculate_agreeableness(features)
    neuroticism = calculate_neuroticism(features)
    
    # Determine communication style
    communication_style = determine_communication_style(
        openness, conscientiousness, extraversion, agreeableness
    )
    
    # Get role recommendations
    recommended_roles = get_role_recommendations(
        openness=openness,
        conscientiousness=conscientiousness,
        extraversion=extraversion,
        agreeableness=agreeableness,
        analytical=features.get('analytical_frequency', 0),
        technical=features.get('technical_density', 0),
        leadership=features.get('leadership_frequency', 0)
    )
    
    # Prepare feature scores
    feature_scores = {
        'leadership_score': min(100, features.get('leadership_frequency', 0) * 10),
        'analytical_score': min(100, features.get('analytical_frequency', 0) * 10),
        'social_score': min(100, features.get('social_frequency', 0) * 10),
        'creativity_score': min(100, features.get('creativity_frequency', 0) * 10),
    }
    
    return {
        'openness': round(openness, 2),
        'conscientiousness': round(conscientiousness, 2),
        'extraversion': round(extraversion, 2),
        'agreeableness': round(agreeableness, 2),
        'neuroticism': round(neuroticism, 2),
        'communication_style': communication_style,
        'recommended_roles': recommended_roles,
        'feature_scores': feature_scores,
        'model_version': 'v1'
    }
