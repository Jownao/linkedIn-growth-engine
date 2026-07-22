# LinkedIn Growth Engine

Aplicação local focada em automatizar a descoberta de conteúdos relevantes sobre Engenharia de Dados e Tecnologia, geração de ideias, escrita de posts e organização de um calendário de conteúdo para o LinkedIn.

## Stack

- **Linguagem & Runtime:** Python 3.13+
- **Backend Framework:** FastAPI (REST API assíncrona)
- **Banco de Dados & Vetores:** PostgreSQL 16+ com extensão `pgvector` (ORM SQLAlchemy 2.0 + Alembic)
- **Inteligência Artificial:** Gemini API (Google DeepMind)
- **Interface (Dashboard):** Streamlit (Consumindo 100% via HTTP REST API do FastAPI)
- **Orquestração & Agendamento:** APScheduler / Background Tasks nativos em Python
- **Infraestrutura:** Docker Compose
- **Qualidade & Logs:** Pydantic v2, `structlog` (JSON structured logging), `pytest`, `tenacity` (resiliência de IA)

## Como rodar

- **Rodar Tudo de uma vez via Docker (Recomendado):** `docker-compose up -d --build`
  - **Dashboard:** `http://localhost:8501`
  - **Backend API (Swagger Docs):** `http://localhost:8000/docs`
- **Rodar Localmente em Desenvolvimento:**
  - **Ambiente Virtual:** `python -m venv .venv` e `.venv\Scripts\activate`
  - **Instalar Dependências:** `pip install -r requirements.txt`
  - **Subir Banco de Dados:** `docker-compose up -d postgres`
  - **Backend:** `uvicorn backend.app.main:app --reload --port 8000`
  - **Dashboard:** `streamlit run dashboard/app.py`
  - **Testes:** `pytest`

## Estrutura

- `backend/app/api/` → Routers FastAPI e Schemas Pydantic (Endpoints REST)
- `backend/app/core/` → Configurações (`pydantic-settings`), conexão com Banco e Logging estruturado (`structlog`)
- `backend/app/db/` → Models SQLAlchemy 2.0 e Migrations (Alembic)
- `backend/app/repositories/` → Camada de Acesso a Dados (queries Postgres + `pgvector`)
- `backend/app/services/` → Regras de Negócio e Orquestração de pipelines
- `backend/app/agents/` → Implementação isolada dos Agentes de IA (Collector, Research, Trend, Writer, Reviewer, Planner, Memory, Analytics)
- `backend/app/prompts/` → Templates padrão de Prompts em arquivos YAML
- `dashboard/` → Aplicação Streamlit (Interface desacoplada consumindo a REST API)
- `docs/` → Documentação técnica e histórico de decisões arquiteturais (`decisions.md`)
- `docker/` → Dockerfiles e Compose

## Convenções

- Seguir estritamente **Clean Architecture**, **SOLID** e **Clean Code**.
- Usar **Type Hints** em todas as funções, métodos e parâmetros.
- Validação de entrada e saída via **Pydantic v2**.
- Docstrings descritivas em funções e classes de serviços/agentes.
- Commits descritivos no padrão Conventional Commits (`feat:`, `fix:`, `chore:`, `docs:`).
- Respostas da UI em português (PT-BR).
- Respeitar o desenvolvimento **incremental** em pequenas etapas testáveis.

## Nunca faça

- **Nunca** escreva regras de negócio ou chamadas diretas ao banco dentro do Streamlit (UI consome apenas a REST API do FastAPI).
- **Nunca** instale ou utilize o n8n ou ChromaDB (definido no `docs/decisions.md` que usamos Python nativo + `pgvector`).
- **Nunca** commite chaves de API (`GEMINI_API_KEY`) ou credenciais de banco (use sempre variáveis de ambiente via `.env`).
- **Nunca** implemente grandes volumes de código de uma só vez sem validação prévia.
- **Nunca** ignore o tratamento de erros e limites de cota (rate limits) na API do Gemini.
