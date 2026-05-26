from pydantic import BaseModel, Field, field_validator
from typing import List, Dict, Optional, Any

# --- AnalyzeData Schemas ---

class TopicClassification(BaseModel):
    main_category: str
    subcategory: str
    confidence_score: float

class Summary(BaseModel):
    short_summary: str
    detailed_summary: str

class AudienceFit(BaseModel):
    target_demographic: str
    complexity_level: str
    fit_scores: Dict[str, int]

    @field_validator('complexity_level', mode='before')
    @classmethod
    def coerce_complexity(cls, v: Any) -> str:
        if isinstance(v, (int, float)):
            if v < 40: return "Easy"
            if v < 75: return "Moderate"
            return "Complex"
        return str(v)

class ToneAnalysis(BaseModel):
    primary_tone: str
    tone_scores: Dict[str, int]

class QualityMetrics(BaseModel):
    readability_score: int
    structure_score: int
    overall_quality_score: int

class AnalyzeDataSchema(BaseModel):
    topic_classification: TopicClassification
    summary: Summary
    audience_fit: AudienceFit
    tone_analysis: ToneAnalysis
    quality_metrics: QualityMetrics

# --- ExtractCore Schemas ---

class EntityData(BaseModel):
    people: List[str]
    organizations: List[str]
    locations: List[str]

class DataPoint(BaseModel):
    entity: str
    value: str
    context: str

class ExtractCoreSchema(BaseModel):
    key_points: List[str]
    entities: EntityData
    data_points: List[DataPoint]
    action_items: List[str]
    unanswered_questions: List[str]

# --- ValidateCorrectness Schemas ---

class FactualRisk(BaseModel):
    overall_risk_level: str
    supported_claims_count: int
    uncertain_claims_count: int
    likely_false_claims_count: int

class RiskDetail(BaseModel):
    claim: str
    risk_type: str
    severity: str
    explanation: str

class BiasDetection(BaseModel):
    overall_bias_level: str
    bias_types_present: List[str]
    explanation: str

class ValidateCorrectnessSchema(BaseModel):
    factual_risk: FactualRisk
    risk_breakdown: List[RiskDetail]
    bias_detection: BiasDetection
    internal_contradictions: List[str]
    sensitive_content_warnings: List[str]

# --- Enhance & Transform Schemas ---

class EnhancementDetail(BaseModel):
    original: str
    suggested: str
    reason: str

class EnhanceSchema(BaseModel):
    grammar_corrections: List[EnhancementDetail]
    clarity_improvements: List[EnhancementDetail]
    professional_rewrite: str
    tone_adjusted_rewrite: str

class TransformSchema(BaseModel):
    summary_short: str
    professional_email: str
    linkedin_post: str
    youtube_script: str
    whatsapp_message: str
    tabular_data: Optional[str] = None # Markdown table string
