def parse_enem_question(raw: str) -> dict:
    index = raw.get("index")
    year = raw.get("year")
    language = raw.get("language")
    discipline = raw.get("discipline")
    enunciado = raw.get("context", "")

    chamada = raw.get("alternativesIntroduction", "")

    alternativas_raw = raw.get("alternatives", [])
    alternativas = []

    for alt in alternativas_raw:
        alternativas.append({
            "text": alt.get("text"),
            "file": alt.get("file")
        })

    resposta = raw.get("correctAlternative")

    return {
        "index": index,
        "year": year,
        "language": language,
        "discipline": discipline,
        "enunciado": enunciado,
        "chamada": chamada,
        "alternativas": alternativas,
        "resposta": resposta
    }