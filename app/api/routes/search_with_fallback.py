from fastapi import APIRouter, Query

from app.services.search.search_and_generate import search_with_fallback

router = APIRouter()


@router.get("/search_with_fallback")
def search_endpoint(
    q: str = Query(..., description="Texto da busca"),
    top_k: int = Query(10, ge=1, le=15, description="Número de resultados")
):
    result = search_with_fallback(query=q, top_k=top_k)
    
    return {
        "query": q,
        "query_expandida": result["query_expandida"],
        "materia_detectada": result["materia_detectada"],
        "total": len(result["results"]),
        "results": result["results"]
    }

