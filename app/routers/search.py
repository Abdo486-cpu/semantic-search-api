from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.schemas import SearchRequest, SearchResponse
from app.services import search_service

router = APIRouter(tags=["search"])


@router.post("/search", response_model=SearchResponse)
async def search_documents(
    request: SearchRequest, session: AsyncSession = Depends(get_session)
):
    results = await search_service.semantic_search(session, request)
    return SearchResponse(
        query=request.query,
        results=results,
        count=len(results),
    )
