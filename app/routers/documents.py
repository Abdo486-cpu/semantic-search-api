import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.schemas import (
    DocumentCreate,
    DocumentResponse,
    DocumentBatchCreate,
    DocumentBatchResponse,
    StatsResponse,
)
from app.services import document_service

router = APIRouter(tags=["documents"])


@router.post("/documents", response_model=DocumentResponse, status_code=201)
async def ingest_document(
    doc: DocumentCreate, session: AsyncSession = Depends(get_session)
):
    document = await document_service.create_document(session, doc)
    return document


@router.post("/documents/batch", response_model=DocumentBatchResponse, status_code=201)
async def ingest_batch(
    batch: DocumentBatchCreate, session: AsyncSession = Depends(get_session)
):
    documents = await document_service.create_documents_batch(session, batch.documents)
    return DocumentBatchResponse(ingested=len(documents), documents=documents)


@router.get("/documents/{doc_id}", response_model=DocumentResponse)
async def get_document(
    doc_id: uuid.UUID, session: AsyncSession = Depends(get_session)
):
    document = await document_service.get_document(session, doc_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.delete("/documents/{doc_id}", status_code=204)
async def delete_document(
    doc_id: uuid.UUID, session: AsyncSession = Depends(get_session)
):
    deleted = await document_service.delete_document(session, doc_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found")


@router.get("/stats", response_model=StatsResponse)
async def get_stats(session: AsyncSession = Depends(get_session)):
    count = await document_service.get_document_count(session)
    return StatsResponse(document_count=count)
