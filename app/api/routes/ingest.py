from fastapi import APIRouter

from app.services.ingest import ingest_question

router = APIRouter()


@router.post("/ingest/{year}/{index}")
def ingest_endpoint(year: int, index: int, language: str | None = None):
    return ingest_question(year, index, language)

