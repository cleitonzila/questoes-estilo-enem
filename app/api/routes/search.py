from fastapi import APIRouter, Query

from app.services.search.vector_search import search

router = APIRouter()


@router.get("/search")
def search_endpoint(
    q: str = Query(..., description="Texto da busca"),
    top_k: int = Query(10, ge=1, le=15, description="Número de resultados")
):
    result = search(query=q, top_k=top_k)
    
    return {
        "query": q,
        "query_expandida": result["query_expandida"],
        "materia_detectada": result["materia_detectada"],
        "total": len(result["results"]),
        "results": result["results"]
    }

