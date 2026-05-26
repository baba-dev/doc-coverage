import groq
from groq import Groq
import json
from schemas import AnalyzeDataSchema, ExtractCoreSchema, ValidateCorrectnessSchema, EnhanceSchema, TransformSchema

def connect_groq(api_key: str):
    """Establishes a connection to the Groq API."""
    try:
        client = Groq(api_key=api_key)
        return client
    except Exception:
        return None

def extract_text(uploaded_file):
    """Extracts text from a .txt file."""
    return uploaded_file.getvalue().decode("utf-8")

def _get_groq_completion(client, system_prompt, user_text, model="llama-3.3-70b-versatile"):
    """Internal helper for Groq JSON mode completions."""
    chat_completion = client.chat.completions.create(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_text}
        ],
        model=model,
        response_format={"type": "json_object"}
    )
    return json.loads(chat_completion.choices[0].message.content)

def analyze_data(client, text_content):
    """Performs document profiling and tone analysis."""
    system_prompt = (
        "Analyze the following text and return a JSON object adhering to this structure: "
        "topic_classification {main_category, subcategory, confidence_score (float 0-1)}, "
        "summary {short_summary, detailed_summary}, "
        "audience_fit {target_demographic, complexity_level (String: 'Easy', 'Moderate', or 'Complex'), fit_scores (dict of demographic: integer 0-100)}, "
        "tone_analysis {primary_tone, tone_scores (dict of tone: integer 0-100)}, "
        "quality_metrics {readability_score (int), structure_score (int), overall_quality_score (int)}. "
        "Ensure complexity_level is a STRING, not a number."
    )
    data = _get_groq_completion(client, system_prompt, text_content)
    return AnalyzeDataSchema(**data)

def extract_core(client, text_content):
    """Extracts key points, entities, and data points."""
    system_prompt = (
        "Extract core information from the text and return a JSON object with: "
        "key_points (list), entities {people, organizations, locations}, "
        "data_points (list of {entity, value, context}), action_items (list), "
        "unanswered_questions (list)."
    )
    data = _get_groq_completion(client, system_prompt, text_content)
    return ExtractCoreSchema(**data)

def validate_correctness(client, text_content):
    """Performs factual risk and bias analysis."""
    system_prompt = (
        "Validate the following text for factual risk and bias. Return a JSON object with: "
        "factual_risk {overall_risk_level, supported_claims_count, uncertain_claims_count, likely_false_claims_count}, "
        "risk_breakdown (list of {claim, risk_type, severity, explanation}), "
        "bias_detection {overall_bias_level, bias_types_present, explanation}, "
        "internal_contradictions (list), sensitive_content_warnings (list)."
    )
    data = _get_groq_completion(client, system_prompt, text_content)
    return ValidateCorrectnessSchema(**data)

def enhance_text(client, text_content):
    """Provides grammar fixes, clarity rewrites, and tone adjustments."""
    system_prompt = (
        "Enhance the following text. Return a JSON object with: "
        "grammar_corrections (list of {original, suggested, reason}), "
        "clarity_improvements (list of {original, suggested, reason}), "
        "professional_rewrite (string), "
        "tone_adjusted_rewrite (string - make it more engaging and clear)."
    )
    data = _get_groq_completion(client, system_prompt, text_content)
    return EnhanceSchema(**data)

def transform_text(client, text_content):
    """Converts the document into various formats."""
    system_prompt = (
        "Transform the following text into multiple formats. Return a JSON object with: "
        "summary_short (string), professional_email (string), linkedin_post (string), "
        "youtube_script (string), whatsapp_message (string), "
        "tabular_data (string - a markdown table summarizing key data if applicable, else empty)."
    )
    data = _get_groq_completion(client, system_prompt, text_content)
    return TransformSchema(**data)
