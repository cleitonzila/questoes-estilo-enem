# TechCL - API de Questões do ENEM

API FastAPI para busca semântica e geração de questões do ENEM usando Qdrant como banco de dados vetorial e OpenAI para embeddings e geração de conteúdo.

## 📋 Índice

- [Setup](#setup)
- [Como Executar a API](#como-executar-a-api)
- [Inicialização do Banco de Dados](#inicialização-do-banco-de-dados)
- [Documentação da API](#documentação-da-api)
- [Exemplos de Requisições](#exemplos-de-requisições)

## 🚀 Setup

### Pré-requisitos

- Python 3.11 ou superior
- [uv](https://github.com/astral-sh/uv) (gerenciador de pacotes Python)
- Conta no [Qdrant Cloud](https://cloud.qdrant.io/) ou instância local do Qdrant
- Chave de API da OpenAI

### Instalação

1. Clone o repositório:
```bash
git clone <repository-url>
cd techCL
```

2. Instale as dependências usando `uv`:
```bash
uv sync
```

3. Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis:
```env
QDRANT_URL=https://seu-cluster.qdrant.io
QDRANT_API_KEY=sua-api-key-do-qdrant
OPENAI_API_KEY=sua-api-key-da-openai
```

## 🏃 Como Executar a API

Após configurar as variáveis de ambiente, execute:

```bash
uvicorn app.main:app --reload
```

A API estará disponível em `http://localhost:8000`

### Documentação Interativa

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`



### Inserir Questões

Você pode inserir questões de duas formas:

1. **Questões do ENEM via API externa**: Use o endpoint `/api/ingest/{year}/{index}`
2. **Questões manuais**: Use o endpoint `/api/ingest/manual`

Veja os exemplos na seção [Exemplos de Requisições](#exemplos-de-requisições).

## 📚 Documentação da API

### Endpoints Disponíveis

#### 1. `POST /api/ingest/{year}/{index}`

Ingere uma questão do ENEM a partir da API externa [enem.dev](https://api.enem.dev).

**Parâmetros de Path:**
- `year` (int): Ano da prova do ENEM
- `index` (int): Índice da questão na prova

**Parâmetros de Query (opcional):**
- `language` (str): Idioma da questão (ex: "pt", "en")

**Resposta:**
```json
{
  "message": "Questão ingerida com sucesso!",
  "id": "hash-md5-do-id",
  "payload": {
    "year": 2023,
    "index": 1,
    "language": "pt",
    "discipline": "matematica",
    "enunciado": "...",
    "chamada": "...",
    "alternativas": [...],
    "resposta": "A",
    "materia": "matematica",
    "descricao": "..."
  }
}
```

---

#### 2. `POST /api/ingest/manual`

Insere uma questão manual no banco de dados. A questão será enriquecida automaticamente com matéria e descrição usando IA.

**Body (JSON):**
```json
{
  "statement": "Texto completo da questão",
  "alternatives": ["Alternativa A", "Alternativa B", "Alternativa C", "Alternativa D", "Alternativa E"],
  "correct_answer": "A"
}
```

**Resposta:**
```json
{
  "id": "hash-md5-do-id",
  "status": "saved",
  "materia_detectada": "matematica",
  "payload": {
    "enunciado": "...",
    "chamada": "...",
    "alternativas": [...],
    "resposta": "A",
    "materia": "matematica",
    "discipline": "matematica",
    "descricao": "...",
    "generated": false,
    "manual_ingest": true,
    "year": 2024,
    "index": null,
    "language": "pt",
    "created_at": "2024-01-01T12:00:00"
  }
}
```

---

#### 3. `GET /api/search`

Busca questões similares usando busca vetorial semântica.

**Parâmetros de Query:**
- `q` (string, obrigatório): Texto da busca
- `top_k` (int, opcional): Número de resultados (padrão: 10, mínimo: 1, máximo: 15)

**Resposta:**
```json
{
  "query": "questão sobre equações de segundo grau",
  "query_expandida": "equações quadráticas, fórmula de Bhaskara, raízes",
  "materia_detectada": "matematica",
  "total": 5,
  "results": [
    {
      "id": "hash-md5",
      "score": 0.8542,
      "payload": {
        "year": 2023,
        "index": 1,
        "enunciado": "...",
        "chamada": "...",
        "alternativas": [...],
        "resposta": "A",
        "materia": "matematica",
        "descricao": "..."
      }
    }
  ]
}
```

---

#### 4. `GET /api/search_with_fallback`

Busca questões similares com fallback: se não encontrar resultados suficientes, expande a busca sem filtro de matéria.

**Parâmetros de Query:**
- `q` (string, obrigatório): Texto da busca
- `top_k` (int, opcional): Número de resultados (padrão: 10, mínimo: 1, máximo: 15)

**Resposta:** Mesmo formato do endpoint `/api/search`

---

#### 5. `POST /api/generate`

Gera uma questão similar baseada em uma query de busca.

**Parâmetros de Query:**
- `q` (string, obrigatório): Query de busca para gerar questão similar

**Resposta:**
```json
{
  "generated_question": {
    "enunciado": "...",
    "chamada": "...",
    "alternativas": [...],
    "resposta": "A",
    "materia": "matematica",
    "descricao": "..."
  }
}
```

## 💡 Exemplos de Requisições

### Inserir uma questão do ENEM 2023, questão 1

```bash
curl -X POST "http://localhost:8000/api/ingest/2023/1"
```

### Inserir uma questão do ENEM em inglês

```bash
curl -X POST "http://localhost:8000/api/ingest/2023/1?language=en"
```

### Inserir uma questão manual

```bash
curl -X POST "http://localhost:8000/api/ingest/manual" \
  -H "Content-Type: application/json" \
  -d '{
    "statement": "Qual é a solução da equação x² - 5x + 6 = 0?",
    "alternatives": [
      "x = 2 e x = 3",
      "x = -2 e x = -3",
      "x = 1 e x = 6",
      "x = -1 e x = -6",
      "Não possui solução real"
    ],
    "correct_answer": "A"
  }'
```

### Buscar questões similares

```bash
curl "http://localhost:8000/api/search?q=equações%20de%20segundo%20grau&top_k=5"
```

### Buscar com fallback

```bash
curl "http://localhost:8000/api/search_with_fallback?q=funções%20exponenciais&top_k=10"
```

### Gerar questão similar

```bash
curl -X POST "http://localhost:8000/api/generate?q=problemas%20de%20geometria%20plana"
```

## 📝 Notas

- A coleção `questoes_enem_descricao` é criada automaticamente na primeira inserção
- Os embeddings são gerados usando o modelo `text-embedding-3-small` da OpenAI (1536 dimensões)
- A busca vetorial utiliza distância cosseno
- As questões são enriquecidas automaticamente com matéria e descrição usando IA

