import os
import httpx
import streamlit as st
from datetime import datetime

# --- Configuração da página Streamlit ---
st.set_page_config(
    page_title="LinkedIn Growth Engine",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# --- Design System & Estilos CSS Customizados (Unified Cyber Slate Theme) ---
st.markdown("""
    <style>
    /* 1. Complete Unified Theme Setup & Canvas Reset */
    .stApp {
        background-color: #0B0E17 !important;
        color: #E2E8F0 !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    
    /* 2. Streamlit Native Top Header Overrides (Elimina a barra preta desconectada topo) */
    header[data-testid="stHeader"] {
        background-color: #0B0E17 !important;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
    }

    /* 3. Streamlit Sidebar Overrides */
    section[data-testid="stSidebar"] {
        background-color: #0F172A !important;
        border-right: 1px solid #1E293B !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] {
        color: #E2E8F0;
    }

    /* 4. Streamlit Metric Cards Overrides */
    div[data-testid="stMetric"] {
        background: #131C2E !important;
        border: 1px solid #1E293B !important;
        border-radius: 12px !important;
        padding: 14px 18px !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25);
    }
    div[data-testid="stMetricValue"] > div {
        color: #38BDF8 !important;
        font-weight: 700 !important;
    }
    div[data-testid="stMetricLabel"] > div {
        color: #94A3B8 !important;
        font-weight: 500 !important;
    }

    /* 5. Hero Header Banner (Harmonizado com a paleta canvas) */
    .hero-header {
        background: linear-gradient(135deg, #131C2E 0%, #0F172A 100%);
        border: 1px solid rgba(56, 189, 248, 0.25);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.35);
        border-radius: 16px;
        padding: 24px 32px;
        margin-bottom: 24px;
    }
    .hero-title {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38BDF8 0%, #0A66C2 50%, #818CF8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .hero-subtitle {
        color: #94A3B8;
        font-size: 1.05rem;
        margin-top: 6px;
    }

    /* 6. Glassmorphism Cards & Containers */
    .glass-card {
        background: #131C2E;
        border: 1px solid #1E293B;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 20px;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .glass-card:hover {
        border-color: rgba(56, 189, 248, 0.4);
    }

    /* 7. Status & Category Badges */
    .badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .badge-draft { background: rgba(245, 158, 11, 0.2); color: #FBBF24; border: 1px solid rgba(245, 158, 11, 0.4); }
    .badge-scheduled { background: rgba(56, 189, 248, 0.2); color: #38BDF8; border: 1px solid rgba(56, 189, 248, 0.4); }
    .badge-published { background: rgba(16, 185, 129, 0.2); color: #34D399; border: 1px solid rgba(16, 185, 129, 0.4); }
    .badge-tag { background: rgba(139, 92, 246, 0.2); color: #C084FC; border: 1px solid rgba(139, 92, 246, 0.3); font-size: 0.82rem; font-weight: 500; text-transform: none; }
    .badge-active { background: rgba(16, 185, 129, 0.2); color: #34D399; }
    .badge-inactive { background: rgba(239, 68, 68, 0.2); color: #F87171; }

    /* 8. LinkedIn Feed Preview Box */
    .linkedin-preview {
        background: #131C2E;
        border: 1px solid #1E293B;
        border-radius: 14px;
        padding: 22px;
        margin-top: 15px;
        color: #E2E8F0;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
    }
    .linkedin-header {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 14px;
    }
    .linkedin-avatar {
        width: 48px;
        height: 48px;
        border-radius: 50%;
        background: linear-gradient(135deg, #0A66C2, #38BDF8);
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        font-size: 1.2rem;
        color: #FFF;
    }
    .linkedin-author-name {
        font-weight: 700;
        font-size: 1.05rem;
        color: #F8FAFC;
        margin: 0;
    }
    .linkedin-author-headline {
        font-size: 0.85rem;
        color: #94A3B8;
        margin: 0;
    }
    .linkedin-time {
        font-size: 0.78rem;
        color: #64748B;
    }
    .linkedin-hook {
        font-weight: 700;
        font-size: 1.05rem;
        line-height: 1.5;
        color: #FFFFFF;
        margin-bottom: 12px;
    }
    .linkedin-body {
        font-size: 0.95rem;
        line-height: 1.6;
        white-space: pre-wrap;
        color: #CBD5E1;
        margin-bottom: 12px;
    }
    .linkedin-cta {
        font-weight: 600;
        color: #38BDF8;
        margin-bottom: 10px;
    }
    .linkedin-tags {
        color: #0A66C2;
        font-weight: 600;
        font-size: 0.9rem;
    }

    /* 9. Form & Input Elements Override */
    .stTextInput > div > div, .stTextArea > div > div, .stSelectbox > div > div {
        background-color: #131C2E !important;
        border: 1px solid #1E293B !important;
        color: #F8FAFC !important;
        border-radius: 8px !important;
    }

    /* 10. Buttons Styling Override */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #0A66C2 0%, #0284C7 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #095196 0%, #0369A1 100%) !important;
        box-shadow: 0 4px 12px rgba(10, 102, 194, 0.4);
    }
    .stButton > button {
        background-color: #131C2E !important;
        color: #E2E8F0 !important;
        border: 1px solid #1E293B !important;
        border-radius: 8px !important;
    }

    /* 11. Code Blocks Override */
    div[data-testid="stCodeBlock"] {
        background-color: #0F172A !important;
        border: 1px solid #1E293B !important;
        border-radius: 10px !important;
    }

    /* 12. Custom Webkit Scrollbar Styling */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #0B0E17;
    }
    ::-webkit-scrollbar-thumb {
        background: #1E293B;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #38BDF8;
    }
    </style>
""", unsafe_allow_html=True)

# --- Funções de Integração HTTP com Backend FastAPI ---
def fetch_sources(all_sources: bool = False):
    try:
        endpoint = "/sources/all" if all_sources else "/sources/"
        res = httpx.get(f"{API_BASE_URL}{endpoint}", timeout=5.0)
        return res.json() if res.status_code == 200 else []
    except Exception:
        return []

def fetch_articles(category: str = None, search: str = None, days: int = None, start_date: str = None, end_date: str = None):
    try:
        params = {}
        if category and category != "Todas":
            params["category"] = category
        if search:
            params["search"] = search
        if days:
            params["days"] = days
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date
        res = httpx.get(f"{API_BASE_URL}/articles/", params=params, timeout=5.0)
        return res.json() if res.status_code == 200 else []
    except Exception:
        return []

def fetch_posts(status: str = None):
    try:
        params = {"status": status} if status and status != "Todos" else {}
        res = httpx.get(f"{API_BASE_URL}/posts/", params=params, timeout=5.0)
        return res.json() if res.status_code == 200 else []
    except Exception:
        return []

def fetch_logs():
    try:
        res = httpx.get(f"{API_BASE_URL}/logs/", timeout=5.0)
        return res.json() if res.status_code == 200 else []
    except Exception:
        return []

# --- Sidebar de Navegação ---
with st.sidebar:
    st.markdown("### 🚀 **LinkedIn Engine**")
    st.caption("Motor de IA local para Engenharia de Dados & Tech")
    
    menu = st.radio(
        "Navegação do Sistema",
        [
            "📊 Painel & Fontes",
            "📰 Feed de Notícias",
            "✍️ Gerador de Posts (IA)",
            "📋 Calendário & Conteúdo",
            "🤖 Agentes & Telemetria"
        ],
        index=0
    )
    
    st.divider()
    
    # Status da Conexão Backend
    try:
        health = httpx.get(f"{API_BASE_URL}/health", timeout=3.0)
        if health.status_code == 200:
            st.success("🟢 API FastAPI Online", icon="⚡")
        else:
            st.error("🔴 API Inacessível")
    except Exception:
        st.warning("⚠️ Backend Offline (HTTP Error)")

    st.caption("Versão v1.2.0 • Powered by Gemini API & pgvector")

# --- BANNER HERO TOPO ---
st.markdown("""
    <div class="hero-header">
        <h1 class="hero-title">LinkedIn Growth Engine</h1>
        <p class="hero-subtitle">Descubra tendências, gere conteúdo de autoridade sobre Engenharia de Dados e escale sua presença no LinkedIn com Inteligência Artificial.</p>
    </div>
""", unsafe_allow_html=True)


# --- TAB 1: PAINEL & FONTES ---
if menu == "📊 Painel & Fontes":
    st.subheader("📊 Visão Geral do Sistema & Gerenciador de Fontes")
    
    sources = fetch_sources(all_sources=True)
    articles = fetch_articles()
    posts = fetch_posts()
    logs = fetch_logs()

    # Cards de Métricas Estilizados
    mcol1, mcol2, mcol3, mcol4, mcol5 = st.columns(5)
    with mcol1:
        st.metric("Fontes Ativas", len([s for s in sources if s.get('is_active')]))
    with mcol2:
        st.metric("Artigos Coletados", len(articles))
    with mcol3:
        st.metric("Rascunhos Salvos", len([p for p in posts if p.get('status') == 'draft']))
    with mcol4:
        st.metric("Posts Agendados", len([p for p in posts if p.get('status') == 'scheduled']))
    with mcol5:
        st.metric("Execuções de IA", len(logs))

    st.divider()

    # Seção de Ação do Collector Agent
    scol1, scol2 = st.columns([2, 1])
    with scol1:
        st.markdown("#### ⚡ Pipeline de Coleta Automática")
        st.write("Acione o **Collector Agent** para buscar novos RSS/Feeds e avaliar relevância técnica via Gemini.")
    with scol2:
        if st.button("🔄 Executar Coleta Agora", use_container_width=True, type="primary"):
            with st.spinner("Collector Agent buscando todas as fontes ativas e analisando relevância com IA (pode levar 1 a 3 minutos)..."):
                try:
                    res = httpx.post(f"{API_BASE_URL}/collector/run-all", timeout=300.0)
                    if res.status_code == 200:
                        results = res.json()
                        total_saved = sum(r.get("saved_articles", 0) for r in results if isinstance(r, dict))
                        st.success(f"🎉 Coleta concluída! {total_saved} novos artigos foram salvos no banco de dados.")
                        st.rerun()
                    else:
                        st.error(f"Erro na API backend: {res.status_code}")
                except httpx.TimeoutException:
                    st.warning("⏱️ A coleta está demorando devido ao grande volume de fontes. O backend continua processando os feeds no banco. Recarregue a página em instantes para ver os novos artigos!")
                except Exception as e:
                    st.error(f"Falha de conexão com backend: {e}")

    st.divider()

    # Gerenciador Interativo de Fontes
    st.markdown("#### 🌐 Gerenciamento de Fontes de Coleta (RSS, Tech Blogs, GitHub)")
    
    # Formulário de Cadastro Individual ou em Massa
    col_add1, col_add2 = st.columns(2)

    with col_add1:
        with st.expander("➕ Cadastrar 1 Fonte Individual", expanded=False):
            with st.form("add_source_form"):
                s_name = st.text_input("Nome da Fonte", placeholder="ex: Blog do Apache Iceberg")
                s_type = st.selectbox("Tipo de Fonte", ["rss", "github", "reddit", "hackernews"])
                s_url = st.text_input("URL do Feed / API", placeholder="ex: https://iceberg.apache.org/feed.xml")
                
                submit_source = st.form_submit_button("💾 Salvar Fonte", use_container_width=True)
                if submit_source and s_name and s_url:
                    try:
                        res = httpx.post(
                            f"{API_BASE_URL}/sources/",
                            json={"name": s_name, "source_type": s_type, "url": s_url},
                            timeout=5.0
                        )
                        if res.status_code == 201:
                            st.success(f"Fonte '{s_name}' cadastrada com sucesso!")
                            st.rerun()
                        else:
                            st.error(f"Erro ao salvar fonte: {res.status_code}")
                    except Exception as e:
                        st.error(f"Falha de comunicação com API: {e}")

    with col_add2:
        with st.expander("📥 Cadastrar Fontes em Massa (Bulk Import)", expanded=False):
            with st.form("bulk_source_form"):
                st.caption("Cole 1 fonte por linha no formato: `Nome | URL` ou simplesmente a `URL`.")
                bulk_text = st.text_area(
                    "Lista de Feeds / Fontes",
                    placeholder="Blog do Iceberg | https://iceberg.apache.org/feed.xml\nPolars News | https://pola.rs/rss.xml\nhttps://duckdb.org/feed.xml",
                    height=130
                )
                bulk_type = st.selectbox("Tipo padrão para a lista", ["rss", "github", "reddit", "hackernews"], key="bulk_type")
                
                submit_bulk = st.form_submit_button("🚀 Processar e Cadastrar Todas", use_container_width=True, type="primary")
                if submit_bulk and bulk_text.strip():
                    lines = [line.strip() for line in bulk_text.strip().split("\n") if line.strip()]
                    parsed_sources = []
                    
                    for line in lines:
                        if "|" in line:
                            parts = line.split("|", 1)
                            name, url = parts[0].strip(), parts[1].strip()
                        elif "," in line and line.count(",") >= 1 and "http" in line:
                            parts = line.split(",", 1)
                            name, url = parts[0].strip(), parts[1].strip()
                        else:
                            url = line.strip()
                            domain = url.split("//")[-1].split("/")[0].replace("www.", "")
                            name = f"Feed ({domain})"
                        
                        if url.startswith("http://") or url.startswith("https://"):
                            parsed_sources.append({"name": name, "source_type": bulk_type, "url": url})
                    
                    if parsed_sources:
                        try:
                            res = httpx.post(
                                f"{API_BASE_URL}/sources/bulk",
                                json={"sources": parsed_sources},
                                timeout=10.0
                            )
                            if res.status_code == 201:
                                data = res.json()
                                c_ok = data.get("created_count", 0)
                                c_skip = data.get("skipped_count", 0)
                                st.success(f"🎉 {c_ok} fontes cadastradas com sucesso! ({c_skip} duplicadas ignoradas)")
                                st.rerun()
                            else:
                                st.error(f"Erro na API de cadastro em massa: {res.status_code}")
                        except Exception as e:
                            st.error(f"Falha ao enviar lote: {e}")
                    else:
                        st.warning("Nenhuma URL válida identificada. Verifique se começam com http:// ou https://")

    # Tabela/Lista de Fontes Existentes
    if not sources:
        st.info("Nenhuma fonte cadastrada ainda.")
    else:
        for src in sources:
            with st.container():
                c_info, c_status, c_act1, c_act2 = st.columns([4, 1.5, 1.5, 1])
                with c_info:
                    st.markdown(f"**{src.get('name')}** (`{src.get('source_type').upper()}`)")
                    st.caption(f"🔗 {src.get('url')}")
                with c_status:
                    if src.get("is_active"):
                        st.markdown('<span class="badge badge-active">🟢 ATIVA</span>', unsafe_allow_html=True)
                    else:
                        st.markdown('<span class="badge badge-inactive">🔴 INATIVA</span>', unsafe_allow_html=True)
                with c_act1:
                    lbl = "⏸️ Pausar" if src.get("is_active") else "▶️ Ativar"
                    if st.button(lbl, key=f"tgl_{src.get('id')}", use_container_width=True):
                        httpx.patch(f"{API_BASE_URL}/sources/{src.get('id')}/toggle")
                        st.rerun()
                with c_act2:
                    if st.button("🗑️", key=f"del_src_{src.get('id')}", help="Excluir Fonte"):
                        httpx.delete(f"{API_BASE_URL}/sources/{src.get('id')}")
                        st.rerun()
                st.divider()


# --- TAB 2: FEED DE NOTÍCIAS ---
elif menu == "📰 Feed de Notícias":
    st.subheader("📰 Notícias & Artigos Coletados (Base de Conhecimento)")
    st.write("Filtre por período/data, categoria e veja os artigos recomendados pela IA com maior potencial de engajamento no LinkedIn.")

    # Filtros de Período, Categoria e Busca
    col_f1, col_f2, col_f3 = st.columns([1.2, 1.2, 2.6])
    with col_f1:
        cat_filter = st.selectbox(
            "Filtrar Categoria",
            ["Todas", "Data Engineering", "AI & ML", "Cloud Architecture", "Database & Storage", "Python & Tools", "Tech"]
        )
    with col_f2:
        date_window = st.selectbox(
            "📅 Faixa de Data / Período",
            ["Todas as Datas", "Hoje (24h)", "Últimos 3 Dias", "Últimos 7 Dias (Semana)", "Últimos 30 Dias (Mês)", "Personalizado"]
        )
    with col_f3:
        search_query = st.text_input("🔍 Pesquisar por Palavra-Chave", placeholder="ex: Iceberg, Polars, Snowflake, Kafka...")

    days_param = None
    start_date_param = None
    end_date_param = None

    if date_window == "Hoje (24h)":
        days_param = 1
    elif date_window == "Últimos 3 Dias":
        days_param = 3
    elif date_window == "Últimos 7 Dias (Semana)":
        days_param = 7
    elif date_window == "Últimos 30 Dias (Mês)":
        days_param = 30
    elif date_window == "Personalizado":
        from datetime import timedelta
        col_d1, col_d2 = st.columns(2)
        with col_d1:
            d_start = st.date_input("Data Inicial", value=datetime.today().date() - timedelta(days=7))
            start_date_param = d_start.strftime("%Y-%m-%d")
        with col_d2:
            d_end = st.date_input("Data Final", value=datetime.today().date())
            end_date_param = d_end.strftime("%Y-%m-%d")

    # Seção do Agente Curador de Tendências (Trend Curator)
    with st.expander("🔥 Curadoria & Recomendação de Tendências com IA (Trend Curator)", expanded=True):
        st.markdown(f"Deixe o **Trend Curator Agent** analisar a base no período (**{date_window}**) e ranquear os tópicos de maior impacto:")
        if st.button("⚡ Gerar Recomendações de Tendências com IA", key="btn_trend_rec", type="primary"):
            with st.spinner("Trend Curator Agent analisando matérias no período selecionado..."):
                try:
                    rec_params = {}
                    if days_param:
                        rec_params["days"] = days_param
                    if start_date_param:
                        rec_params["start_date"] = start_date_param
                    if end_date_param:
                        rec_params["end_date"] = end_date_param

                    res_rec = httpx.post(f"{API_BASE_URL}/articles/recommend", params=rec_params, timeout=45.0)
                    if res_rec.status_code == 200:
                        st.session_state["top_recommendations"] = res_rec.json()
                        st.toast(f"🎉 Recomendações para '{date_window}' geradas com sucesso!")
                    else:
                        st.error(f"Erro na API de recomendação: {res_rec.status_code}")
                except Exception as e:
                    st.error(f"Falha ao conectar com API de recomendação: {e}")

        recs = st.session_state.get("top_recommendations", [])
        if recs:
            st.markdown("##### 🏆 Top Artigos Recomendados Pela IA no Período:")
            for idx, r in enumerate(recs[:3]):
                score = r.get("score", 85)
                st.markdown(f"""
                    <div style="background: rgba(13, 22, 38, 0.85); border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 12px; padding: 16px; margin-bottom: 14px;">
                        <div style="display: flex; gap: 8px; align-items: center; margin-bottom: 8px;">
                            <span class="badge badge-scheduled">🔥 SCORE {score}/100</span>
                            <span class="badge badge-tag">ÂNGULO SUGERIDO: {r.get('suggested_angle', 'Técnico Prático')}</span>
                        </div>
                        <h4 style="margin: 0 0 6px 0; color: #FFFFFF;">{r.get('title')}</h4>
                        <p style="color: #38BDF8; font-weight: 500; font-size: 0.9rem; margin-bottom: 6px;">💡 <b>Por que publicar:</b> {r.get('reasoning')}</p>
                        <p style="color: #94A3B8; font-size: 0.85rem; margin: 0;">{r.get('summary', '')[:220]}...</p>
                    </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"✍️ Gerar Post sobre esta Recomendação #{r.get('id')}", key=f"rec_btn_{r.get('id')}", type="primary"):
                    st.session_state["prefill_title"] = r.get("title")
                    st.session_state["prefill_summary"] = r.get("summary") or r.get("title")
                    st.success("Recomendação selecionada! Acesse a aba '✍️ Gerador de Posts (IA)'!")

    st.divider()

    articles = fetch_articles(
        category=cat_filter,
        search=search_query,
        days=days_param,
        start_date=start_date_param,
        end_date=end_date_param
    )

    if not articles:
        st.info(f"Nenhuma notícia encontrada no período '{date_window}' com os filtros selecionados.")
    else:
        st.write(f"Exibindo **{len(articles)} notícias** salvas no período ({date_window}):")
        for art in articles:
            with st.container():
                st.markdown(f"### 🔗 [{art.get('title')}]({art.get('url')})")
                
                c_meta, c_badge = st.columns([4, 1])
                with c_meta:
                    st.caption(f"Data: `{art.get('created_at')[:10]}` | Hash: `{art.get('content_hash')[:8]}`")
                with c_badge:
                    cat_name = art.get('category') or 'Tech'
                    st.markdown(f'<span class="badge badge-tag">{cat_name}</span>', unsafe_allow_html=True)
                
                if art.get("summary"):
                    st.markdown(f"**Resumo da IA:** {art.get('summary')}")
                
                if st.button(f"✨ Gerar Post no LinkedIn sobre este Artigo #{art.get('id')}", key=f"gen_art_{art.get('id')}", type="primary"):
                    st.session_state["prefill_title"] = art.get("title")
                    st.session_state["prefill_summary"] = art.get("summary") or art.get("title")
                    st.success("Tópico selecionado! Redirecionando para a aba '✍️ Gerador de Posts (IA)'...")

                st.divider()


# --- TAB 3: GERADOR DE POSTS (IA) & PREVIEW LINKEDIN ---
elif menu == "✍️ Gerador de Posts (IA)":
    st.subheader("✍️ Gerador de Posts de Alta Performance (Writer & Reviewer Agent)")
    st.write("Insira um tópico ou notícia para que os Agentes de IA estruturem um post engajador no LinkedIn.")

    default_title = st.session_state.get("prefill_title", "")
    default_summary = st.session_state.get("prefill_summary", "")

    col_form, col_preview = st.columns([1, 1])

    with col_form:
        st.markdown("#### 📝 Parâmetros do Post")
        with st.form("generate_post_form"):
            p_title = st.text_input("Título / Tópico Principal", value=default_title, placeholder="ex: Diferença entre Apache Iceberg e Delta Lake")
            p_summary = st.text_area(
                "Resumo / Contexto Técnico",
                value=default_summary,
                placeholder="ex: Explicação das diferenças de arquitetura, tabela aberta, time-travel e compatibilidade com motores como Spark e DuckDB.",
                height=150
            )
            p_angle = st.selectbox(
                "Ângulo de Abordagem",
                ["Técnico Prático", "Análise Crítica/Opinião", "Tutorial / Passo a Passo", "Storytelling de Carreira"]
            )
            
            submit_gen = st.form_submit_button("🚀 Gerar Rascunho com IA (Gemini)", use_container_width=True, type="primary")

        if submit_gen and p_title and p_summary:
            with st.spinner("Writer Agent criando o post e Reviewer Agent polindo estilo..."):
                try:
                    res = httpx.post(
                        f"{API_BASE_URL}/posts/generate",
                        json={"title": p_title, "summary": p_summary, "angle": p_angle},
                        timeout=50.0
                    )
                    if res.status_code == 201:
                        generated_post = res.json()
                        st.session_state["last_post"] = generated_post
                        st.success("🎉 Post gerado e salvo nos Rascunhos!")
                    else:
                        st.error(f"Erro na geração da API: {res.status_code}")
                except Exception as e:
                    st.error(f"Falha de conexão com backend: {e}")

    with col_preview:
        st.markdown("#### 📱 LinkedIn Live Preview (Visualização no Feed)")
        
        post_data = st.session_state.get("last_post", {})
        
        preview_hook = post_data.get("hook", p_title if p_title else "Insira um título ao lado para visualizar a prévia no feed do LinkedIn...")
        preview_body = post_data.get("body", p_summary if p_summary else "O conteúdo detalhado gerado pela IA aparecerá formatado nesta caixa.")
        preview_cta = post_data.get("call_to_action", "E você, já utiliza essa tecnologia no seu pipeline?")
        preview_tags = " ".join(post_data.get("tags", ["#EngenhariaDeDados", "#Python", "#DataArchitecture"]))

        full_preview_str = f"{preview_hook}\n\n{preview_body}\n\n{preview_cta}\n\n{preview_tags}"
        char_count = len(full_preview_str)
        word_count = len(full_preview_str.split())
        est_read_time = max(1, round(word_count / 180))
        hook_len = len(preview_hook)

        # Telemetria Visual de Qualidade do Post
        t1, t2, t3 = st.columns(3)
        with t1:
            st.metric("Tamanho Total", f"{char_count} chars", help="Ideal para o algoritmo do LinkedIn: 1.000 a 2.500 caracteres.")
        with t2:
            st.metric("Tempo de Leitura", f"~{est_read_time} min")
        with t3:
            hook_status = "🟢 Ideal" if hook_len <= 140 else "🟡 Longo"
            st.metric("Força do Hook", f"{hook_len} chars", delta=hook_status)

        st.markdown(f"""
            <div class="linkedin-preview">
                <div class="linkedin-header">
                    <div class="linkedin-avatar">DE</div>
                    <div>
                        <p class="linkedin-author-name">Engenheiro de Dados • Tech Lead</p>
                        <p class="linkedin-author-headline">Data Pipelines | Cloud | AI Systems</p>
                        <span class="linkedin-time">Agora • 🌐</span>
                    </div>
                </div>
                <div class="linkedin-hook">{preview_hook}</div>
                <div class="linkedin-body">{preview_body}</div>
                <div class="linkedin-cta">{preview_cta}</div>
                <div class="linkedin-tags">{preview_tags}</div>
            </div>
        """, unsafe_allow_html=True)


# --- TAB 4: CALENDÁRIO & CONTEÚDO ---
elif menu == "📋 Calendário & Conteúdo":
    st.subheader("📋 Gerenciador de Rascunhos & Calendário de Posts")
    st.write("Gerencie, edite no estúdio, agende com data/hora e copie posts com 1-Clique para o LinkedIn.")

    status_tab = st.selectbox("Filtrar por Status", ["Todos", "draft", "scheduled", "published"])
    posts = fetch_posts(status=status_tab)

    if not posts:
        st.info("Nenhum post encontrado nesta categoria.")
    else:
        st.write(f"Exibindo **{len(posts)} posts**:")

        for p in posts:
            p_id = p.get("id")
            p_status = p.get("status", "draft").lower()
            p_sched = p.get("scheduled_for")
            
            badge_class = "badge-draft" if p_status == "draft" else ("badge-scheduled" if p_status == "scheduled" else "badge-published")

            with st.container():
                c_title, c_badge_col = st.columns([3.5, 1.5])
                with c_title:
                    st.markdown(f"### 📝 {p.get('title')}")
                with c_badge_col:
                    sched_info = ""
                    if p_sched and p_status == "scheduled":
                        sched_info = f" • {p_sched[:10]} {p_sched[11:16]}"
                    st.markdown(f'<span class="badge {badge_class}">{p_status.upper()}{sched_info}</span>', unsafe_allow_html=True)

                full_text = f"{p.get('hook')}\n\n{p.get('body')}\n\n{p.get('call_to_action')}\n\n" + " ".join(p.get("tags") or [])
                st.code(full_text, language="markdown")

                # Linha de Ações Interativas (Agendar, Copiar, Editar, Excluir)
                col_b1, col_b2, col_b3, col_b4 = st.columns([1.5, 2, 1.5, 1.2])
                
                # 1. Popover de Agendamento Real com Data & Hora
                with col_b1:
                    with st.popover(f"📅 Agendar", use_container_width=True):
                        st.markdown("##### Selecione Data & Hora")
                        default_date = datetime.today().date()
                        p_date = st.date_input("Data de Publicação", value=default_date, key=f"dt_{p_id}")
                        p_time = st.time_input("Hora de Publicação", key=f"tm_{p_id}")
                        
                        if st.button("Confirmar Agendamento", key=f"btn_confirm_sch_{p_id}", type="primary", use_container_width=True):
                            iso_str = f"{p_date}T{p_time}:00"
                            httpx.put(
                                f"{API_BASE_URL}/posts/{p_id}",
                                json={"status": "scheduled", "scheduled_for": iso_str}
                            )
                            st.toast(f"🎉 Post agendado para {p_date.strftime('%d/%m/%Y')} às {p_time.strftime('%H:%M')}!")
                            st.rerun()

                # 2. Botão de Cópia Real via JavaScript Clipboard API
                with col_b2:
                    encoded_text = (
                        full_text.replace("\\", "\\\\")
                        .replace("'", "\\'")
                        .replace("\n", "\\n")
                        .replace('"', '&quot;')
                    )
                    st.components.v1.html(
                        f"""
                        <button onclick="navigator.clipboard.writeText('{encoded_text}'); this.innerText='✅ Copiado!'; setTimeout(() => this.innerText='📋 Copiar Post #{p_id}', 2000);" 
                                style="background-color: #131C2E; color: #38BDF8; border: 1px solid #1E293B; border-radius: 8px; padding: 8px 12px; font-weight: 600; font-family: sans-serif; cursor: pointer; width: 100%; height: 38px;">
                            📋 Copiar Post #{p_id}
                        </button>
                        """,
                        height=45
                    )

                # 3. Popover do Estúdio de Edição Fluido
                with col_b3:
                    with st.popover(f"✏️ Editar", use_container_width=True):
                        st.markdown("##### ✏️ Estúdio de Edição de Post")
                        e_title = st.text_input("Título", value=p.get("title"), key=f"et_{p_id}")
                        e_hook = st.text_input("Hook (Linha 1)", value=p.get("hook"), key=f"eh_{p_id}")
                        e_body = st.text_area("Corpo do Post", value=p.get("body"), height=180, key=f"eb_{p_id}")
                        e_cta = st.text_input("Call to Action (CTA)", value=p.get("call_to_action") or "", key=f"ec_{p_id}")
                        e_tags_str = st.text_input("Hashtags", value=", ".join(p.get("tags") or []), key=f"etag_{p_id}")
                        
                        status_opts = ["draft", "scheduled", "published"]
                        curr_idx = status_opts.index(p_status) if p_status in status_opts else 0
                        e_status = st.selectbox("Status do Post", status_opts, index=curr_idx, key=f"est_{p_id}")
                        
                        if st.button("💾 Salvar Alterações", key=f"sub_edit_{p_id}", type="primary", use_container_width=True):
                            tags_list = [t.strip() for t in e_tags_str.split(",") if t.strip()]
                            httpx.put(
                                f"{API_BASE_URL}/posts/{p_id}",
                                json={
                                    "title": e_title,
                                    "hook": e_hook,
                                    "body": e_body,
                                    "call_to_action": e_cta,
                                    "tags": tags_list,
                                    "status": e_status
                                }
                            )
                            st.toast("💾 Alterações salvas com sucesso!")
                            st.rerun()

                # 4. Popover de Exclusão Segura
                with col_b4:
                    with st.popover("🗑️ Excluir", use_container_width=True):
                        st.warning("Excluir este post permanentemente?")
                        if st.button("Confirmar Exclusão", key=f"del_confirm_{p_id}", type="primary", use_container_width=True):
                            httpx.delete(f"{API_BASE_URL}/posts/{p_id}")
                            st.toast("🗑️ Post excluído com sucesso.")
                            st.rerun()

                st.divider()


# --- TAB 5: AGENTES & TELEMETRIA ---
elif menu == "🤖 Agentes & Telemetria":
    st.subheader("🤖 Telemetria dos Agentes de IA & Monitoramento de Custos")
    st.write("Acompanhe o consumo de tokens, tempo de execução e logs das execuções dos Agentes de IA.")

    logs = fetch_logs()

    if not logs:
        st.info("Nenhum log de execução registrado ainda. Execute uma coleta ou gere um post para visualizar métricas!")
    else:
        total_tokens = sum(l.get("tokens_used", 0) for l in logs)
        total_cost = sum(l.get("cost_estimated", 0.0) for l in logs)
        avg_time = sum(l.get("execution_time_ms", 0) for l in logs) / len(logs) if logs else 0

        tcol1, tcol2, tcol3, tcol4 = st.columns(4)
        with tcol1:
            st.metric("Total de Chamadas IA", len(logs))
        with tcol2:
            st.metric("Tokens Consumidos", f"{total_tokens:,}")
        with tcol3:
            st.metric("Custo Estimado Gemini API", f"${total_cost:.4f}")
        with tcol4:
            st.metric("Tempo Médio de Resposta", f"{avg_time:.0f} ms")

        st.divider()
        st.markdown("#### 📜 Registro Recente de Execuções")

        for l in logs:
            with st.container():
                l_col1, l_col2, l_col3, l_col4 = st.columns([2, 1, 1, 2])
                with l_col1:
                    st.markdown(f"**Agente:** `{l.get('agent_name')}`")
                    st.caption(f"ID: `{l.get('execution_id')}`")
                with l_col2:
                    st.markdown(f"**Tokens:** {l.get('tokens_used')}")
                with l_col3:
                    st.markdown(f"**Tempo:** {l.get('execution_time_ms')} ms")
                with l_col4:
                    st.caption(f"Data: {l.get('created_at')[:19].replace('T', ' ')}")
                st.divider()
