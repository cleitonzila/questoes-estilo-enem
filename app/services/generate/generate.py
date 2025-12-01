import hashlib
from datetime import datetime
from openai import OpenAI

from app.models.question import GeneratedQuestion
from app.services.embeddings import create_embedding
from app.services.qdrant_client import qdrant
from app.core.config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)

COLLECTION_NAME = "questoes_enem_descricao"

DISCIPLINE_MAP = {
    "matematica": "matematica",
    "fisica": "ciencias-natureza",
    "quimica": "ciencias-natureza",
    "biologia": "ciencias-natureza",
    "historia": "ciencias-humanas",
    "geografia": "ciencias-humanas",
    "sociologia": "ciencias-humanas",
    "filosofia": "ciencias-humanas",
    "portugues": "linguagens",
    "ingles": "linguagens",
    "espanhol": "linguagens"
}


def generate_question(query: str) -> dict:
    from app.services.search.vector_search import search
    search_result = search(query=query, top_k=5)
    
    materia = search_result["materia_detectada"]
    discipline = DISCIPLINE_MAP.get(materia)
    
    exemplos = []
    for r in search_result["results"]:
        payload = r["payload"]
        exemplo = {
            "enunciado": payload.get("enunciado", ""),
            "chamada": payload.get("chamada", ""),
            "descricao": payload.get("descricao", "")
        }
        exemplos.append(exemplo)
    
    exemplos_texto = "\n\n".join([
        f"EXEMPLO {i+1}:\nEnunciado: {e['enunciado'][:500]}\nChamada: {e['chamada']}\nDescrição: {e['descricao']}"
        for i, e in enumerate(exemplos)
    ])
    
    response = client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": f"""Você é um especialista em elaborar questões no estilo ENEM.

Com base nos exemplos de questões reais do ENEM fornecidos, crie uma NOVA questão original de {materia} sobre o mesmo tema.

DIRETRIZES:
1. ENUNCIADO: Texto contextualizador (150-300 palavras) com citações, dados ou situações-problema
2. CHAMADA: Pergunta clara que direciona para as alternativas
3. ALTERNATIVAS: 5 opções onde apenas UMA está correta. (NÃO inclua "A)", "B)" etc no texto da alternativa, apenas o conteúdo).
4. RESPOSTA: Letra correta (A, B, C, D ou E)
5. DESCRIÇÃO: Explicação pedagógica sobre tema, conceitos e habilidades avaliadas

IMPORTANTE: Crie uma questão ORIGINAL, não copie os exemplos. Use-os apenas como referência de estilo e tema."""
            },
            {
                "role": "user",
                "content": f"Query do usuário: {query}\n\nEXEMPLOS DE REFERÊNCIA:\n{exemplos_texto}"
            }
        ],
        response_format=GeneratedQuestion
    )
    
    question = response.choices[0].message.parsed
    question.discipline = discipline
    question.materia = materia
    
    timestamp = datetime.now().isoformat()
    base_id = f"generated-{query}-{timestamp}"
    qid = hashlib.md5(base_id.encode("utf-8")).hexdigest()
    
    vector = create_embedding(question.descricao)
    
    question_dict = question.model_dump()
    question_dict["index"] = None
    question_dict["year"] = None
    question_dict["language"] = None
    
    point = {
        "id": qid,
        "vector": vector,
        "payload": question_dict
    }
    
    qdrant.upsert(
        collection_name=COLLECTION_NAME,
        points=[point]
    )
    
    return {
        "query": query,
        "materia_detectada": materia,
        "questoes_referencia": len(search_result["results"]),
        "questao_gerada": question_dict,
        "id": qid,
        "message": "Questão gerada e salva com sucesso!"
    }

