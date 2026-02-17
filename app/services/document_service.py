import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.embeddings import embedding_service
from app.models import Document
from app.schemas import DocumentCreate


async def create_document(session: AsyncSession, doc: DocumentCreate) -> Document:
    embedding = embedding_service.encode(doc.content)
    document = Document(
        title=doc.title,
        content=doc.content,
        embedding=embedding,
        doc_metadata=doc.metadata,
    )
    session.add(document)
    await session.commit()
    await session.refresh(document)
    return document


async def create_documents_batch(
    session: AsyncSession, docs: list[DocumentCreate]
) -> list[Document]:
    texts = [d.content for d in docs]
    embeddings = embedding_service.encode_batch(texts)
    documents = []
    for doc, emb in zip(docs, embeddings):
        document = Document(
            title=doc.title,
            content=doc.content,
            embedding=emb,
            doc_metadata=doc.metadata,
        )
        session.add(document)
        documents.append(document)
    await session.commit()
    for d in documents:
        await session.refresh(d)
    return documents


async def get_document(session: AsyncSession, doc_id: uuid.UUID) -> Document | None:
    return await session.get(Document, doc_id)


async def delete_document(session: AsyncSession, doc_id: uuid.UUID) -> bool:
    document = await session.get(Document, doc_id)
    if document is None:
        return False
    await session.delete(document)
    await session.commit()
    return True


async def get_document_count(session: AsyncSession) -> int:
    result = await session.execute(select(func.count(Document.id)))
    return result.scalar_one()
