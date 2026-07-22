# 🚀 LinkedIn Growth Engine

Aplicação local focada em automatizar a descoberta de conteúdos relevantes de Engenharia de Dados e Tecnologia, geração de ideias, escrita de posts e organização de um calendário de conteúdo para o LinkedIn.

## 🛠️ Stack Tecnológica

- **Python 3.13+**
- **FastAPI** (Backend REST API)
- **PostgreSQL 16 + pgvector** (Banco de dados relacional e busca de embeddings vetoriais unificados)
- **Streamlit** (Dashboard desacoplado)
- **Gemini API** (Agentes de Inteligência Artificial)
- **APScheduler** (Orquestração e Agendador nativo em Python)
- **Docker Compose** (Contêiner do PostgreSQL + pgvector)

## 📁 Estrutura de Pastas

```text
linkedin-growth-engine/
├── backend/
│   ├── app/
│   │   ├── api/             # Endpoints REST e Routers FastAPI
│   │   ├── core/            # Configurações (Pydantic Settings), Conexão DB, Structlog
│   │   ├── db/              # Models SQLAlchemy 2.0 e Migrations Alembic
│   │   ├── repositories/    # Data Access Layer (Queries Postgres + pgvector)
│   │   ├── services/        # Regras de Negócio e Orquestração
│   │   ├── agents/          # Agentes de IA isolados (Collector, Writer, Reviewer...)
│   │   └── prompts/         # Base YAML Prompt Templates
│   └── main.py              # Ponto de entrada FastAPI
├── dashboard/               # Interface Streamlit
│   └── app.py               # Ponto de entrada Streamlit
├── docs/                    # Documentação & ADRs
│   └── decisions.md         # Registro de Decisões Arquiteturais
├── docker/                  # Configurações de Contêineres
│   └── docker-compose.yml   # PostgreSQL + pgvector
├── AGENTS.md                # Diretrizes de desenvolvimento para os agentes
└── pyproject.toml           # Dependências do projeto
```

## 📜 Registro de Decisões Arquiteturais (ADRs)

Todas as decisões importantes de arquitetura, banco, orquestração e agentes estão mantidas em [docs/decisions.md](docs/decisions.md).
