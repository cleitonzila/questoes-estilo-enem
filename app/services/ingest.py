import hashlib
import json
import requests
from openai import OpenAI

from app.utils.parsing import parse_enem_question
from app.services.embeddings import create_embedding
from app.services.qdrant_client import qdrant
from app.core.config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)

COLLECTION_NAME = "questoes_enem_descricao"

DISCIPLINE_TO_MATERIAS = {
    "linguagens": ["portugues", "ingles", "espanhol"],
    "matematica": ["matematica"],
    "ciencias-natureza": ["fisica", "quimica", "biologia"],
    "ciencias-humanas": ["historia", "geografia", "sociologia", "filosofia"]
}


def _make_id(year: int, index: int, language: str | None) -> str:
    base = f"{year}-{index}-{language}"
    return hashlib.md5(base.encode("utf-8")).hexdigest()


def _generate_description(texto: str, discipline: str | None) -> dict:
    materias_validas = DISCIPLINE_TO_MATERIAS.get(discipline, [
        "matematica", "fisica", "quimica", "biologia",
        "historia", "geografia", "sociologia", "filosofia",
        "portugues", "ingles", "espanhol"
    ])
    
    prompt = f"""Analise esta questão do ENEM e gere:

1. A MATÉRIA (escolha UMA entre: {", ".join(materias_validas)})
2. Uma DESCRIÇÃO detalhada (100-200 palavras) explicando:
   - Qual é o tema principal da questão
   - Quais conceitos e conhecimentos são necessários para resolvê-la
   - Quais habilidades estão sendo avaliadas
   - Palavras-chave e termos técnicos relacionados

Questão:
{texto[:2500]}

Responda em JSON: {{"materia": "...", "descricao": "..."}}"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        response_format={"type": "json_object"}
    )
    
    content = response.choices[0].message.content
    data = json.loads(content)
    
    materia = data.get("materia", "").lower()
    if materia not in materias_validas:
        materia = materias_validas[0]
    
    descricao = data.get("descricao", "")
    
    return {"materia": materia, "descricao": descricao}


def ingest_question(year: int, index: int, language: str | None = None):
    endpoint = f"https://api.enem.dev/v1/exams/{year}/questions/{index}"
    if language:
        querystring = {"language": language}
        raw = requests.get(endpoint, params=querystring).json()
    else:
        raw = requests.get(endpoint).json()

    question = parse_enem_question(raw)

    alternativas_texto = [alt["text"] for alt in question["alternativas"] if alt["text"]]
    texto_questao = (
        (question["enunciado"] or "") + "\n" +
        (question["chamada"] or "") + "\n" +
        " ".join(alternativas_texto)
    )
    
    generated = _generate_description(texto_questao, question["discipline"])
    question["materia"] = generated["materia"]
    question["descricao"] = generated["descricao"]
    
    vector = create_embedding(generated["descricao"])

    qid = _make_id(question["year"], question["index"], question["language"])

    point = {
        "id": qid,
        "vector": vector,
        "payload": question
    }

    qdrant.upsert(
        collection_name=COLLECTION_NAME,
        points=[point]
    )

    return {
        "message": "Questão ingerida com sucesso!",
        "id": qid,
        "payload": question
    }

