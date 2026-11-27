from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


def to_camel(value: str) -> str:
    first, *rest = value.split("_")
    return first + "".join(part.capitalize() for part in rest)


class APIModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class HealthResponse(APIModel):
    status: Literal["ok"] = "ok"
    service: str = "HealthLens API"
    aiml_available: bool
    database_available: bool = False


class LocalSignupRequest(APIModel):
    full_name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=128)


class LocalLoginRequest(APIModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=128)


class LocalAccountResponse(APIModel):
    id: str
    email: str
    full_name: str


class LocalAuthResponse(APIModel):
    user: LocalAccountResponse


class UploadResponse(APIModel):
    report_id: str
    filename: str
    file_type: Literal["image/jpeg", "image/png", "application/pdf"]
    file_size: int
    uploaded_at: datetime
    status: Literal["Pending"]


class LabParameter(APIModel):
    name: str
    value: str | None
    numeric_value: float | None
    unit: str | None
    unit_source: Literal["report", "existing_configuration", "unavailable"]
    range: str | None
    status: Literal["Normal", "High", "Low", "Unavailable"]
    range_source: Literal["report", "unavailable"]
    classification_source: Literal["report_reference_interval", "unavailable"]
    source_page: int | None


class Observation(APIModel):
    parameter: str
    message: str
    source: Literal["population_anomaly_model"]


class TrendPoint(APIModel):
    date: str
    value: float


class ReportResponse(APIModel):
    id: str
    title: str
    category: str
    date: datetime
    status: Literal["Pending", "Processing", "Analysed", "Failed"]
    parameters: list[LabParameter]
    observations: list[Observation]
    warnings: list[str]
    review_flags: list[str] = Field(default_factory=list)
    history: dict[str, list[TrendPoint]]
    pages_processed: int


class ReportSummary(APIModel):
    id: str
    title: str
    category: str
    date: datetime
    status: Literal["Pending", "Processing", "Analysed", "Failed"]
    parameter_count: int
    attention: int
