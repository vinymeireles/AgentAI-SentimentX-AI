# app_sentiments.py — SentimentX AI (FINAL ESTÁVEL)

import os
import time
import sqlite3
import hashlib
import binascii
import hmac
from datetime import datetime
import base64

import streamlit as st
from streamlit_option_menu import option_menu
import pandas as pd
import matplotlib.pyplot as plt

from sentiment_tools import simple_pipeline, compute_sentiment
from sentiment_utils import load_markdown, file_exists, convert_md_to_pdf


# ==========================
# CONFIG
# ==========================
DB_PATH = "users_sentiment.db"
DATASET_PATH = "B2W-Reviews01.csv"

RESULT_DIR = os.path.join(os.getcwd(), "sentiment_output")
REPORT_PATH = os.path.join(RESULT_DIR, "sentiment_report.md")
PDF_REPORT_PATH = os.path.join(RESULT_DIR, "sentiment_report.pdf")

os.makedirs(RESULT_DIR, exist_ok=True)

st.set_page_config(
    page_title="SentimentX AI",
    page_icon="📊",
    layout="wide"
)

# ==========================
# STYLE
# ==========================
if os.path.exists("style.css"):
    with open("style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ==========================
# DATABASE / AUTH
# ==========================
def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def hash_password(password: str, salt: bytes = None):
    if salt is None:
        salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200000)
    return binascii.hexlify(dk).decode(), binascii.hexlify(salt).decode()

def verify_password(stored_hash_hex, stored_salt_hex, password_attempt):
    salt = binascii.unhexlify(stored_salt_hex)
    attempt_hash_hex, _ = hash_password(password_attempt, salt)
    return hmac.compare_digest(attempt_hash_hex, stored_hash_hex)

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()

    cur.execute("SELECT id FROM users WHERE username='admin'")
    if not cur.fetchone():
        pwd_hash, salt = hash_password("admin123")
        cur.execute(
            "INSERT INTO users (username, password_hash, salt, role, created_at) VALUES (?, ?, ?, ?, ?)",
            ("admin", pwd_hash, salt, "admin", datetime.utcnow().isoformat())
        )
        conn.commit()
    conn.close()

def authenticate_user(username, password):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT password_hash, salt, role FROM users WHERE username=?", (username,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return False, "Usuário não encontrado", None

    stored_hash, stored_salt, role = row
    ok = verify_password(stored_hash, stored_salt, password)
    return (True, "Autenticado", role) if ok else (False, "Senha incorreta", None)

init_db()

# ==========================
# SESSION STATE DEFAULTS
# ==========================
defaults = {
    "authenticated": False,
    "username": "",
    "role": "",
    "produto_digitado": "",
    "limpar_flag": False,
    "relatorio_gerado": False
}

for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ==========================
# HELPERS
# ==========================
def limpar_todos_resultados():
    for file in os.listdir(RESULT_DIR):
        file_path = os.path.join(RESULT_DIR, file)
        if os.path.isfile(file_path):
            os.remove(file_path)

@st.cache_data
def load_reviews_df():
    if not os.path.exists(DATASET_PATH):
        return pd.DataFrame()
    return pd.read_csv(DATASET_PATH, low_memory=False)

# Limpeza controlada
if st.session_state.get("limpar_flag", False):
    st.session_state["produto_digitado"] = ""
    st.session_state["relatorio_gerado"] = False
    limpar_todos_resultados()
    st.session_state["limpar_flag"] = False
    st.rerun()

# -------------------------
# CACHE DE SENTIMENTS (persistente)
# -------------------------
SENT_CACHE_CSV = os.path.join(RESULT_DIR, "sentiment_cache.csv")
SENT_META_JSON = os.path.join(RESULT_DIR, "sentiment_cache_meta.txt")

def _get_dataset_mtime(path):
    try:
        return os.path.getmtime(path)
    except Exception:
        return None

def save_sent_cache(df_with_sentiments, dataset_mtime):
    df_with_sentiments.to_csv(SENT_CACHE_CSV, index=False)
    # salvar mtime para sabermos se o cache ainda é válido
    try:
        with open(SENT_META_JSON, "w") as f:
            f.write(str(dataset_mtime))
    except Exception:
        pass

def load_sent_cache_if_valid():
    if not os.path.exists(SENT_CACHE_CSV) or not os.path.exists(SENT_META_JSON):
        return None
    try:
        with open(SENT_META_JSON, "r") as f:
            saved_mtime = float(f.read().strip())
    except Exception:
        return None
    current_mtime = _get_dataset_mtime(DATASET_PATH)
    if current_mtime is None or saved_mtime != current_mtime:
        return None
    try:
        return pd.read_csv(SENT_CACHE_CSV)
    except Exception:
        return None

# Cachê em memória curto para evitar re-chamadas repetidas dentro da mesma execução
@st.cache_data(show_spinner=False)
def compute_sentiment_cached(text):
    # compute_sentiment(t) deve retornar (score, label)
    return compute_sentiment(text)




# ==========================
# LOGIN
# ==========================
if not st.session_state["authenticated"]:

    st.markdown("<h2 style='text-align:center;'>🔐 Acesso - SentimentX AI</h2>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    col_logo, col_form = st.columns([1, 2])

    with col_logo:
        if os.path.exists("Img/logoAI.png"):
            b = base64.b64encode(open("Img/logoAI.png","rb").read()).decode()
            st.markdown(f"""
                <div style="display:flex;justify-content:center;">
                    <img src="data:image/png;base64,{b}" width="260"/>
                </div>
            """, unsafe_allow_html=True)

            st.markdown("""
                <div style="margin-top:20px; font-size:14px; color:gray; text-align:center;">
                Sistema Inteligente de<br>
                Análise de Sentimentos com IA
                </div>
            """, unsafe_allow_html=True)

    with col_form:
        st.subheader("Entrar na Plataforma")
        with st.form("login_form"):
            username_input = st.text_input("Usuário")
            password_input = st.text_input("Senha", type="password")
            login_btn = st.form_submit_button("🚀 Entrar")

            if login_btn:
                ok, msg, role = authenticate_user(username_input.strip(), password_input)
                time.sleep(0.3)
                if ok:
                    st.session_state["authenticated"] = True
                    st.session_state["username"] = username_input
                    st.session_state["role"] = role
                    st.rerun()
                else:
                    st.error(msg)

    st.stop()

# ==========================
# SIDEBAR
# ==========================
st.sidebar.image("Img/logoAI.png")
st.sidebar.markdown(f"👋 Olá, **{st.session_state['username']}**")

if st.sidebar.button("🚪 Sair"):
    st.session_state["authenticated"] = False
    st.session_state["relatorio_gerado"] = False
    st.rerun()

# ==========================
# MENU
# ==========================
selected = option_menu(
    None,
    ["Aplicativo", "Projeto", "Sobre"],
    icons=["bar-chart", "book", "info-circle"],
    orientation="horizontal",
     styles={
        "container": {"padding": "0!important", "background-color": "#007BFF", "border-radius": "8px", "margin-bottom": "18px"},
        "icon": {"color": "white", "font-size": "18px"},
        "nav-link": {"color": "white", "font-size": "15px", "padding": "8px 18px"},
        "nav-link-selected": {"background-color": "#0056b3", "font-weight": "bold", "color": "white"},
    },
)

# ==========================
# PAGE: APLICATIVO
# ==========================
if selected == "Aplicativo":

    st.title("📊 SentimentX AI — Análise de Produtos")

    df_all = load_reviews_df()

    # ---------- FORMULÁRIO ----------
    with st.form("sentiment_form"):
        produto = st.text_input(
            "Nome do produto",
            key="produto_digitado",
            placeholder="Smartphone, Notebook, Camera..."
        )

        col1, col2 = st.columns(2)
        gerar = col1.form_submit_button("🤖 Gerar Relatório")
        limpar = col2.form_submit_button("🧹 Limpar Tudo")

        if limpar:
            st.session_state["limpar_flag"] = True
            st.rerun()

    # ---------- PROCESSAMENTO ----------
    if gerar:
        profile = {
            "file_path": DATASET_PATH,
            "product_name": produto.strip()
        }

        with st.spinner("🔍 Processando e criando PDF automaticamente..."):
            simple_pipeline(profile, RESULT_DIR)
            convert_md_to_pdf(REPORT_PATH, PDF_REPORT_PATH)

             # ✅ Exibir nome do produto analisado
            st.info(f"📦 Produto analisado: **{produto.strip()}**")

            st.success("✅ Relatório e PDF gerados com sucesso.")
            st.session_state["relatorio_gerado"] = True

    # ==========================
    # DASHBOARD + RELATÓRIO (PERSISTENTE)
    # ==========================
    if st.session_state.get("relatorio_gerado", False):

        tab1, tab2 = st.tabs(["📈 Dashboard", "📄 Relatório"])

        # ---------- DASHBOARD ----------
        with tab1:
            if not file_exists(REPORT_PATH):
                st.info("⚠️ Gere um relatório para visualizar o dashboard.")
            else:
                df = df_all.copy()

                # --- detectar coluna de texto ---
                text_col = None
                for c in ["review_comment_message", "review_comment", "review_text", "review", "review_body", "comment"]:
                    if c in df.columns:
                        text_col = c
                        break
                if text_col is None:
                    # fallback: primeira coluna textual
                    text_col = df.columns[0] if len(df.columns) > 0 else None

                if text_col is None:
                    st.error("Não foi possível localizar coluna de texto no dataset.")
                else:
                    # preparar texto e sentimentos
                    df["text"] = df[text_col].fillna("").astype(str)

                    # tentar carregar cache persistente primeiro
                    cached = load_sent_cache_if_valid()
                    if cached is not None and "text" in cached.columns and "sentiment_score" in cached.columns and "sentiment_label" in cached.columns:
                        # mapa de texto -> (score,label) a partir do cache (rápido)
                        cache_map = {t: (s, l) for t, s, l in zip(cached["text"], cached["sentiment_score"], cached["sentiment_label"])}
                        # preenche colunas usando cache quando disponível; caso contrário, calcula
                        scores = []
                        labels = []
                        for t in df["text"].tolist():
                            if t in cache_map:
                                s, l = cache_map[t]
                            else:
                                s, l = compute_sentiment_cached(t)  # função cacheada em memória
                            scores.append(s)
                            labels.append(l)
                        df["sentiment_score"] = scores
                        df["sentiment_label"] = labels
                    else:
                        # não há cache válido: calcular e depois salvar cache para próximas execuções
                        results = [compute_sentiment_cached(t) for t in df["text"].tolist()]
                        df["sentiment_score"] = [r[0] for r in results]
                        df["sentiment_label"] = [r[1] for r in results]
                        # salvar cache persistente (com mtime do dataset para validade)
                        try:
                            save_sent_cache(df[["text", "sentiment_score", "sentiment_label"]], _get_dataset_mtime(DATASET_PATH))
                        except Exception:
                            # não abandonar se salvar falhar; apenas continuar
                            pass


                    # garantir somente as 3 categorias e ordem consistente
                    categories = ["positive", "neutral", "negative"]
                    counts = df["sentiment_label"].value_counts().reindex(categories, fill_value=0)

                    # proporções para pie
                    total = counts.sum()
                    if total > 0:
                        proportions = (counts / total).values
                    else:
                        proportions = [0, 0, 0]

                    # LAYOUT 2 colunas: left -> pie + evolução ; right -> barras + ranking
                    col_left, col_right = st.columns(2)

                    # ---------- LEFT: Pizza (proporção) ----------
                    with col_left:
                        fig1, ax1 = plt.subplots(figsize=(4, 3.5))

                        labels_pt = ["Positivo", "Neutro", "Negativo"]

                        wedges, texts, autotexts = ax1.pie(
                            proportions,
                            labels=labels_pt,
                            autopct=lambda pct: f"{pct:.1f}%" if total > 0 else "0.0%",
                            startangle=90
                        )

                        # ✅ Diminuindo fonte dos labels (Positivo, Neutro, Negativo)
                        for text in texts:
                            text.set_fontsize(8)

                        # ✅ Diminuindo fonte dos valores percentuais (ex: 45.2%)
                        for autotext in autotexts:
                            autotext.set_fontsize(8)

                        ax1.set_title("Distribuição por Sentimento", fontsize=10)
                        ax1.axis("equal")

                        st.pyplot(fig1)


                        st.markdown("")  # spacing

                        # ---------- lEFT: Ranking por produto mais negativo ----------
                        if "product_name" in df.columns:
                            # calcular proporção negativa por produto
                            grouped = df.groupby("product_name").agg(
                                n_reviews = ("sentiment_label", "size"),
                                n_negative = ("sentiment_label", lambda s: (s=="negative").sum())
                            ).reset_index()
                            grouped["neg_ratio"] = grouped["n_negative"] / grouped["n_reviews"]
                            # filtrar mínimo de reviews para evitar ruído
                            min_reviews = 5
                            grouped = grouped[grouped["n_reviews"] >= min_reviews]
                            if not grouped.empty:
                                top = grouped.sort_values("neg_ratio", ascending=False).head(10)
                                st.markdown("### Ranking — Produtos com maior proporção negativa (mín 5 reviews)")
                                # mostrar tabela e gráfico horizontal
                                st.table(top[["product_name","n_reviews","neg_ratio"]].rename(columns={
                                    "product_name":"Produto","n_reviews":"Avaliações","neg_ratio":"Proporção Negativa"
                                }))
                                # gráfico horizontal
                                fig4, ax4 = plt.subplots(figsize=(4, 3.5))
                                ax4.barh(top["product_name"].astype(str), top["neg_ratio"])
                                ax4.set_xlabel("Proporção Negativa")
                                ax4.invert_yaxis()
                                st.pyplot(fig4)
                            else:
                                st.info(f"Nenhum produto com ≥{min_reviews} avaliações para ranking.")
                        else:
                            st.info("Coluna 'product_name' não encontrada — ranking por produto indisponível.")
                        

                                 # ---------- RIGHT: Barras (contagem) ----------
                    with col_right:
                        fig2, ax2 = plt.subplots(figsize=(4, 3.5))
                        counts.index = ["Positivo", "Neutro", "Negativo"]
                        colors = ["#2ECC71", "#F1C40F", "#E74C3C"]  # Verde, Amarelo, Vermelho
                        
                        counts.plot.bar(
                            ax=ax2,
                            color=colors
                        )
                        ax2.set_ylabel("Quantidade")
                        ax2.set_title("Volume de Avaliações por Sentimento", fontsize=10)
                        ax2.set_ylim(0, counts.max() * 1.2 if counts.max() > 0 else 1)
                        st.pyplot(fig2)

                        st.markdown("")  # spacing

                        # ---------- GRÁFICO: Evolução de Sentimento por Estado (Linha) ----------

                        if "reviewer_state" not in df.columns:
                            st.info("Coluna 'reviewer_state' não encontrada — gráfico por estado indisponível.")
                        else:
                            df_state = df.copy()

                            # Garantir que não há valores nulos
                            df_state = df_state.dropna(subset=["reviewer_state", "sentiment_score"])

                            if df_state.empty:
                                st.warning("Sem dados suficientes para gerar gráfico por estado.")
                            else:
                                # Agrupar por estado com média de sentimento
                                state_sentiment = (
                                    df_state
                                    .groupby("reviewer_state")["sentiment_score"]
                                    .mean()
                                    .sort_index()
                                )

                                fig3, ax3 = plt.subplots(figsize=(4, 2.8))  # tamanho reduzido
                                ax3.plot(
                                    state_sentiment.index,
                                    state_sentiment.values,
                                    marker="o",
                                    linewidth=1
                                )

                                ax3.set_title("Evolução do Sentimento por Estado", fontsize=10)
                                ax3.set_xlabel("Estado", fontsize=8)
                                ax3.set_ylabel("Média do Sentimento", fontsize=8)
                                ax3.tick_params(axis="x", rotation=90, labelsize=7)

                                st.pyplot(fig3)
                       
        # ---------- RELATÓRIO ----------
        with tab2:
            md_text = load_markdown(REPORT_PATH)
            st.markdown(md_text)

            if file_exists(PDF_REPORT_PATH):
                with open(PDF_REPORT_PATH, "rb") as f:
                    pdf_bytes = f.read()

                st.download_button(
                    "📄 Baixar PDF",
                    data=pdf_bytes,
                    file_name="sentiment_report.pdf",
                    mime="application/pdf"
                )

# ==========================
# PAGE: PROJETO / SOBRE
# ==========================
elif selected == "Projeto":
    from page.projeto import render_projeto
    render_projeto()

elif selected == "Sobre":
    from page.sobre import render_sobre
    render_sobre()

# ==========================
# FOOTER
# ==========================
st.info("📊 Desenvolvido por Vinicius Meireles | SentimentX AI 2025")
