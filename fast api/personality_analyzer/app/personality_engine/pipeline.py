import logging
from typing import Dict, Any
from app.utils.pdf_parser import extract_text_from_pdf
from app.utils.text_cleaner import clean_text
from app.personality_engine.feature_extractor import extract_features, get_nlp_analysis
from app.personality_engine.scoring import calculate_personality_scores

logger = logging.getLogger(__name__)

def run_personality_pipeline(pdf_path: str) -> Dict[str, Any]:
    """
    The complete journey from PDF to Personality Insights.
    """
    try:
        # Step 1: Extract
        raw_text = extract_text_from_pdf(pdf_path)
        if not raw_text:
            raise ValueError("Could not extract text from PDF")

        # Step 2: Clean
        cleaned_text = clean_text(raw_text)

        # Step 3: Analyze (NLP & Features)
        nlp_stats = get_nlp_analysis(cleaned_text)
        
        # Step 4: Score (Big Five & Recommendations)
        # This calls your extract_features internally
        results = calculate_personality_scores(cleaned_text)

        # Step 5: Consolidate
        report = {
            **results,
            "metadata": {
                "word_count": nlp_stats['word_count'],
                "sentence_count": nlp_stats['sentence_count'],
                "entities_found": len(nlp_stats['entities'])
            }
        }
        
        return report

    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}")
        raise e