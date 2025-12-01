from fastapi import FastAPI
from app.api.routes.ingest import router as ingest_router
from app.api.routes.search import router as search_router
from app.api.routes.generate import router as generate_router
from app.api.routes.search_with_fallback import router as search_with_fallback_router
from app.api.routes.save_manual_question import router as save_manual_question_router
app = FastAPI()


app.include_router(ingest_router, prefix="/api")
app.include_router(search_router, prefix="/api")
app.include_router(generate_router, prefix="/api")
app.include_router(search_with_fallback_router, prefix="/api")
app.include_router(save_manual_question_router, prefix="/api")