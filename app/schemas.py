from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.config import settings


# --- Document schemas ---

class DocumentCreate(BaseModel):
    title: str
    content: str
    metadata: dict | None = None


class DocumentResponse(BaseModel):
    id: UUID
    title: str
    content: str
    metadata: dict | None = Field(None, validation_alias="doc_metadata")
    created_at: datetime

    model_config = {"from_attributes": True}


class DocumentBatchCreate(BaseModel):
    documents: list[DocumentCreate]


class DocumentBatchResponse(BaseModel):
    ingested: int
    documents: list[DocumentResponse]


# --- Search schemas ---

class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=settings.top_k_default, ge=1, le=100)
    metadata_filter: dict | None = None


class SearchResult(BaseModel):
    id: UUID
    title: str
    content: str
    metadata: dict | None = None
    score: float
    created_at: datetime

    model_config = {"from_attributes": True}


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult]
    count: int


# --- Stats ---

class StatsResponse(BaseModel):
    document_count: int
