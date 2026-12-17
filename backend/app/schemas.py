from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=120)
    password: str = Field(..., min_length=8, max_length=72)
    role: Literal["student", "mentor", "judge"] = "student"


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UserResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class ProposalCreateRequest(BaseModel):
    title: str = Field(..., min_length=5, max_length=200)
    problem_statement: str = Field(..., min_length=20, max_length=4000)
    proposed_solution: str = Field(..., min_length=20, max_length=4000)
    core_features: List[str] = Field(..., min_length=1, max_length=25)
    technology_stack: List[str] = Field(..., min_length=1, max_length=25)
    target_users: str = Field(..., min_length=5, max_length=1000)
    implementation_approach: str = Field(default="Standard modular full-stack architecture", max_length=3000)


class ProposalResponse(ProposalCreateRequest):
    id: str
    owner_id: Optional[str] = None
    status: str = "indexed"
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedProposalsResponse(BaseModel):
    items: List[ProposalResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class CompareRequest(BaseModel):
    proposal_id: Optional[str] = None
    draft_proposal: Optional[ProposalCreateRequest] = None
    top_k: int = Field(default=5, ge=1, le=10)


class DimensionScores(BaseModel):
    problem_similarity: float = Field(..., ge=0.0, le=1.0)
    users_similarity: float = Field(..., ge=0.0, le=1.0)
    features_similarity: float = Field(..., ge=0.0, le=1.0)
    method_similarity: float = Field(..., ge=0.0, le=1.0)
    differentiation_gap: float = Field(..., ge=0.0, le=1.0)


class FeatureComparisonItem(BaseModel):
    matched_proposal_id: str
    matched_title: str
    matched_problem_statement: str = ""
    matched_proposed_solution: str = ""
    matched_target_users: str = ""
    matched_technology_stack: List[str] = Field(default_factory=list)
    overall_similarity: float = Field(..., ge=0.0, le=1.0)
    dimension_scores: DimensionScores
    shared_features: List[str] = Field(default_factory=list)
    unique_to_source: List[str] = Field(default_factory=list)
    unique_to_matched: List[str] = Field(default_factory=list)
    missing_in_source: List[str] = Field(default_factory=list)


class LLMExplanationPayload(BaseModel):
    conceptual_overlap_summary: str
    overlapping_ideas_explained: List[str]
    why_not_plagiarism_notice: str = (
        "Conceptual similarity reflects shared domain challenges or overlapping functional goals, "
        "not plagiarism or intentional copying."
    )


class DifferentiationRecommendation(BaseModel):
    category: str
    title: str
    actionable_steps: List[str]
    impact_level: Literal["HIGH", "MEDIUM", "LOW"] = "HIGH"
    target_gap: str


class SimilarityReportResponse(BaseModel):
    id: str
    source_proposal: ProposalResponse
    overall_max_similarity: float
    matches: List[FeatureComparisonItem]
    llm_explanation: LLMExplanationPayload
    differentiation_recommendations: List[DifferentiationRecommendation]
    is_fallback_deterministic: bool = False
    processing_time_ms: int
    created_at: datetime


class EvaluationMetricsResponse(BaseModel):
    precision_at_3: float
    recall_at_3: float
    f1_score: float
    mrr: float
    ndcg_at_5: float
    test_cases_count: int


class StandardErrorResponse(BaseModel):
    detail: str
