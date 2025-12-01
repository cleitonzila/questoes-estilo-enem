import hashlib
from datetime import datetime
from openai import OpenAI

from app.models.question import ManualQuestionInput
from app.models.question import EnrichedData
from app.services.embeddings import create_embedding
from app.services.qdrant_client import qdrant
from app.core.config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)
COLLECTION_NAME = "questoes_enem_descricao"

def save_manual_question(data: ManualQuestionInput) -> dict:
    """
    Recebe uma questão manual simples, enriquece com IA (matéria, descrição)
    e salva no formato padrão do banco.
    """
    
    enrich_response = client.beta.chat.completions.parse(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": """Você é um classificador de questões do ENEM.
                1. Identifique a Matéria e Disciplina.
                2. Escreva uma Descrição técnica (metadados) sobre os conceitos abordados.
                3. Se possível, separe o texto em Enunciado (contexto) e Chamada (pergunta). Se não der, repita o texto no Enunciado."""
            },
            {
                "role": "user",
                "content": f"Texto da Questão: {data.statement}"
            }
        ],
        response_format=EnrichedData
    )
    
    enriched = enrich_response.choices[0].message.parsed
    
    formatted_alternatives = [
        {"text": alt, "file": None} 
        for alt in data.alternatives
    ]
    
    timestamp = datetime.now().isoformat()
    unique_str = f"manual-{data.statement[:20]}-{timestamp}"
    qid = hashlib.md5(unique_str.encode()).hexdigest()
    
    payload = {
        "enunciado": enriched.enunciado,
        "chamada": enriched.chamada,
        "alternativas": formatted_alternatives,
        "resposta": data.correct_answer.upper(),
        "descricao": enriched.descricao,
        "materia": enriched.materia,
        "discipline": enriched.discipline,
        
        "generated": False,
        "manual_ingest": True,
        "year": datetime.now().year,
        "index": None,
        "language": "pt",
        "created_at": timestamp
    }
    
    vector = create_embedding(enriched.descricao)
    
    qdrant.upsert(
        collection_name=COLLECTION_NAME,
        points=[{
            "id": qid,
            "vector": vector,
            "payload": payload
        }]
    )
    
    return {
        "id": qid,
        "status": "saved",
        "materia_detectada": enriched.materia,
        "payload": payload
    }