from fastapi import APIRouter, Query

from app.services.generate.generate import generate_question

router = APIRouter()


@router.post("/generate")
def generate_question_endpoint(
    q: str = Query(..., description="Query de busca para gerar questão similar")
):
    return generate_question(query=q)

