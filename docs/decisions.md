# Architecture Decision Record (ADR) - LinkedIn Growth Engine

## ADR 001: Orquestração e Agendamento via Python Nativo (APScheduler / FastAPI Background Tasks)
- **Data:** 2026-07-22
- **Status:** Aprovado
- **Contexto:** Necessidade de agendar e executar tarefas periódicas de coleta e processamento de agentes localmente.
- **Decisão:** Substituir o n8n por **APScheduler + FastAPI Background Tasks** em Python nativo.
- **Justificativa:** Elimina a sobrecarga de um contêiner n8n extra, dispensa banco de dados interno de workflows e sincronização de webhooks, garantindo que 100% da lógica de orquestração permaneça versionada e testável em Python no Git.

---

## ADR 002: Banco de Dados Relacional e Vetorial Unificado (PostgreSQL + pgvector)
- **Data:** 2026-07-22
- **Status:** Aprovado
- **Contexto:** Necessidade de armazenar metadados relacionais (fontes, posts, ideias, tags) e memória vetorial de embeddings.
- **Decisão:** Utilizar **PostgreSQL com a extensão `pgvector`**.
- **Justificativa:** Elimina a necessidade de manter o ChromaDB em um serviço isolado. Garante integridade transacional ACID (evitando desincronização entre tabelas e vetores), otimiza o uso de memória RAM local e simplifica a infraestrutura Docker para um único contêiner de banco de dados.

---

## ADR 003: Agentes de IA Híbridos com Coletor Inteligente
- **Data:** 2026-07-22
- **Status:** Aprovado
- **Contexto:** Otimização de consumo da Gemini API, redução de latência e garantia de relevância dos dados coletados.
- **Decisão:** Estruturar agentes de forma híbrida:
  - **Collector Agent:** Busca estruturada via RSS/APIs + avaliação/limpeza de relevância via Gemini API.
  - **Analytics Agent:** Execução determinística em Python (cálculo estatístico e agregação de métricas).
  - **Research, Trend, Writer, Reviewer, Planner, Memory Agents:** Agentes alimentados por LLM (Gemini API) com papéis bem delimitados.
- **Justificativa:** Equilibra custos de API e latência, garantindo que apenas tarefas que demandam inteligência consumam tokens, enquanto métricas brutas permanecem determinísticas.

---

## ADR 004: Desduplicação de Conteúdo em Duas Camadas
- **Data:** 2026-07-22
- **Status:** Aprovado
- **Contexto:** Prevenção de conteúdos repetidos vindo de múltiplas fontes de dados (RSS, GitHub, HN, Reddit).
- **Decisão:** Aplicar desduplicação em duas etapas:
  1. **Camada 1 (Exata):** Hashing MD5/SHA256 de URL canônica e título normalizado no PostgreSQL (filtro O(1)).
  2. **Camada 2 (Semântica):** Busca por similaridade de cosseno via `pgvector` para detectar matérias semanticamente equivalentes.
- **Justificativa:** Otimiza performance descartando duplicatas idênticas imediatamente e usando busca vetorial apenas para candidatos únicos.

---

## ADR 005: Armazenamento e Overrides de Prompts (YAML + PostgreSQL)
- **Data:** 2026-07-22
- **Status:** Aprovado
- **Contexto:** Versionamento de prompts no Git e possibilidade de ajustes dinâmicos via Dashboard.
- **Decisão:** Prompts padrão armazenados em arquivos `.yaml` no código (versionados pelo Git), populando a tabela `prompts` no PostgreSQL. Alterações via Dashboard salvam overrides e histórico de versões no banco.
- **Justificativa:** Permite evolução e refinamento de prompts pela UI sem perder o baseline nem o controle de versão do repositório.

---

## ADR 006: Gestão de Rascunhos e Cópia em 1-Clique para LinkedIn
- **Data:** 2026-07-22
- **Status:** Aprovado
- **Contexto:** Publicação de posts no perfil pessoal do LinkedIn.
- **Decisão:** O sistema gerenciará rascunhos, agendamentos no calendário interno e disponibilizará cópia formatada (texto e sugestões de mídia) em 1 clique.
- **Justificativa:** Evita a burocracia de OAuth2 do LinkedIn Developer Portal e a expiração frequente de tokens de acesso em uso pessoal.

---

## ADR 007: Desacoplamento Total Frontend-Backend (FastAPI REST API + Streamlit)
- **Data:** 2026-07-22
- **Status:** Aprovado
- **Contexto:** Comunicação entre a interface do usuário (Streamlit) e a lógica de negócio (FastAPI).
- **Decisão:** O Dashboard Streamlit consumirá a lógica de negócio exclusivamente via requisições HTTP REST para a API FastAPI.
- **Justificativa:** Segue rigorosamente a Clean Architecture, tornando o backend a única fonte de verdade (SSOT) e permitindo trocar a UI por Next.js/React no futuro sem alterar o backend.
