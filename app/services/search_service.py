from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.embeddings import embedding_service
from app.models import Document
from app.schemas import SearchRequest, SearchResult


async def semantic_search(
    session: AsyncSession, request: SearchRequest
) -> list[SearchResult]:
    query_embedding = embedding_service.encode(request.query)

    # Build query using pgvector cosine distance operator <=>
    # cosine_distance = 1 - cosine_similarity, so score = 1 - distance
    distance_expr = Document.embedding.cosine_distance(query_embedding)

    stmt = (
        select(Document, distance_expr.label("distance"))
        .order_by(distance_expr)
        .limit(request.top_k)
    )

    # Optional metadata filter
    if request.metadata_filter:
        for key, value in request.metadata_filter.items():
            stmt = stmt.where(
                Document.doc_metadata[key].astext == str(value)
            )

    result = await session.execute(stmt)
    rows = result.all()

    return [
        SearchResult(
            id=doc.id,
            title=doc.title,
            content=doc.content,
            metadata=doc.doc_metadata,
            score=round(1.0 - distance, 4),
            created_at=doc.created_at,
        )
        for doc, distance in rows
    ]
