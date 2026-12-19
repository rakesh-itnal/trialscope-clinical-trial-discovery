from enum import StrEnum
from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class RecruitmentStatus(StrEnum):
    NOT_YET_RECRUITING = "NOT_YET_RECRUITING"
    RECRUITING = "RECRUITING"
    ENROLLING_BY_INVITATION = "ENROLLING_BY_INVITATION"
    ACTIVE_NOT_RECRUITING = "ACTIVE_NOT_RECRUITING"
    SUSPENDED = "SUSPENDED"
    TERMINATED = "TERMINATED"
    COMPLETED = "COMPLETED"
    WITHDRAWN = "WITHDRAWN"
    UNKNOWN = "UNKNOWN"


class StudyLocation(BaseModel):
    facility: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    status: str | None = None


class Study(BaseModel):
    model_config = ConfigDict(extra="ignore")

    nct_id: str = Field(min_length=3)
    title: str
    brief_title: str | None = None
    status: RecruitmentStatus = RecruitmentStatus.UNKNOWN
    study_type: str | None = None
    phases: list[str] = Field(default_factory=list)
    conditions: list[str] = Field(default_factory=list)
    interventions: list[str] = Field(default_factory=list)
    sponsor: str | None = None
    brief_summary: str | None = None
    detailed_description: str | None = None
    eligibility_criteria: str | None = None
    minimum_age: str | None = None
    maximum_age: str | None = None
    sex: str | None = None
    enrollment: int | None = None
    start_date: str | None = None
    completion_date: str | None = None
    last_update_posted: str | None = None
    locations: list[StudyLocation] = Field(default_factory=list)
    source_url: HttpUrl
    relevance_score: float = 0.0
    matched_terms: list[str] = Field(default_factory=list)


class StudySearchResponse(BaseModel):
    query: str
    total_count: int | None = None
    returned_count: int
    next_page_token: str | None = None
    source_data_timestamp: str | None = None
    studies: list[Study]
    disclaimer: str = (
        "Discovery information only. TrialScope does not determine medical suitability or eligibility. "
        "Verify details with the study team and a qualified healthcare professional."
    )


class PubMedArticle(BaseModel):
    pmid: str
    title: str
    journal: str | None = None
    publication_date: str | None = None
    source_url: HttpUrl
