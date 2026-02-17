from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import engine, Base
from app.embeddings import embedding_service
from app.routers import documents, search


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables and load embedding model
    async with engine.begin() as conn:
        await conn.execute(
            __import__("sqlalchemy").text("CREATE EXTENSION IF NOT EXISTS vector")
        )
        await conn.run_sync(Base.metadata.create_all)
    embedding_service.load_model()
    yield
    # Shutdown
    await engine.dispose()


app = FastAPI(title="Semantic Document Search API", lifespan=lifespan)

app.include_router(documents.router, prefix="/api")
app.include_router(search.router, prefix="/api")


@app.get("/api/health")
async def health():
    return {"status": "healthy"}
