from openai import OpenAI
from qdrant_client.models import Filter, FieldCondition, MatchValue

from app.models import QueryAnalysis
from app.services.qdrant_client import qdrant
from app.services.embeddings import create_embedding
from app.core.config import settings

COLLECTION_NAME = "questoes_enem_descricao"
MIN_SCORE = 0.4

client = OpenAI(api_key=settings.OPENAI_API_KEY)


def analyze_query(query: str) -> QueryAnalysis:
    response = client.beta.chat.completions.parse(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": """Você analisa queries de busca para questões do ENEM.
                
Para cada query:
1. Expanda a query adicionando termos relacionados, sinônimos e conceitos associados
2. Identifique a matéria mais provável (matematica, fisica, quimica, biologia, historia, geografia, sociologia, filosofia, portugues, ingles, espanhol)"""
            },
            {
                "role": "user",
                "content": f"Query: {query}"
            }
        ],
        response_format=QueryAnalysis
    )
    
    return response.choices[0].message.parsed


def search(query: str, top_k: int = 10) -> dict:
    analysis = analyze_query(query)
    
    query_vector = create_embedding(analysis.query_expandida)
    
    query_filter = Filter(
        must=[
            FieldCondition(
                key="materia",
                match=MatchValue(value=analysis.materia)
            )
        ]
    )
    
    results = qdrant.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        query_filter=query_filter,
        limit=top_k,
        with_payload=True
    )
    
    filtered_results = [
        {
            "id": point.id,
            "payload": point.payload,
            "score": round(float(point.score), 4)
        }
        for point in results.points
        if point.score >= MIN_SCORE
    ]
    
    return {
        "query_expandida": analysis.query_expandida,
        "materia_detectada": analysis.materia,
        "results": filtered_results
    }