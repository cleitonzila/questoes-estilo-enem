from typing import Dict, Any

from app.services.search.vector_search import search
from app.services.generate.generate import generate_question

def search_with_fallback(query: str, top_k: int = 5) -> Dict[str, Any]:
    print(f"🔍 Buscando por '{query}'...")
    search_result = search(query=query, top_k=top_k)
    
    results = search_result["results"]
    total_encontrado = len(results)
    faltantes = top_k - total_encontrado
    
    generated_count = 0
    
    if faltantes > 0:
        print(f"⚠️ Faltam {faltantes} questões. Gerando...")
        
        for i in range(faltantes):
            try:
                print(f"   ↳ Gerando {i+1}...")
                generated_data = generate_question(query)
                
                new_payload = generated_data["questao_gerada"]
                new_id = generated_data["id"]
                
                results.append({
                    "id": new_id,
                    "payload": new_payload,
                    "score": 1.0,
                    "generated": True
                })
                generated_count += 1
                
            except Exception as e:
                print(f"❌ Erro na geração: {e}")

    return {
        "query": query,
        "query_expandida": search_result.get("query_expandida"),
        "materia_detectada": search_result.get("materia_detectada"),
        "total": len(results),
        "results": results
    }