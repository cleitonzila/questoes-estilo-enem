from fastapi import APIRouter
from app.models.question import ManualQuestionInput
from app.services.add.save_manual_question import save_manual_question

router = APIRouter()

@router.post("/ingest/manual")
def create_question(question: ManualQuestionInput):
    result = save_manual_question(question)
    return result