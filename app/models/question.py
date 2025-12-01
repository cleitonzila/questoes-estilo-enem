from typing import Literal, List
from pydantic import BaseModel

class ManualQuestionInput(BaseModel):
    statement: str
    alternatives: List[str]
    correct_answer: str

class Alternative(BaseModel):
    text: str
    file: str | None = None


class GeneratedQuestion(BaseModel):
    index: int | None = None
    year: int | None = None
    language: str | None = None
    discipline: str
    enunciado: str
    chamada: str
    alternativas: list[Alternative]
    resposta: str 
    materia: str
    descricao: str

class EnrichedData(BaseModel):
    materia: str
    discipline: str
    descricao: str
    enunciado: str
    chamada: str

class QueryAnalysis(BaseModel):
    query_expandida: str
    materia: Literal[
        "matematica",
        "fisica",
        "quimica",
        "biologia",
        "historia",
        "geografia",
        "sociologia",
        "filosofia",
        "portugues",
        "ingles",
        "espanhol"
    ]

