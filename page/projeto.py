import streamlit as st
import os

# ======================================
# 🔧 Configurações iniciais
# ======================================
st.set_page_config(page_title="SentimentX AI", page_icon="⭐", layout="wide")

if os.path.exists("style.css"):
    with open("style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def render_projeto():

    st.title("📊 SentimentX AI — Inteligência Artificial para Análise de Sentimentos")
    st.markdown("##### Sistema avançado de análise automática de sentimentos baseado em mais de 130 mil avaliações reais da Lojas Americanas.")
    st.image("Img/lojas-americanas.png", width=200)
    st.markdown("""
    ### Projeto: **SentimentX AI — Sistema de Análise de Sentimentos Multiagente**

    O **SentimentX AI** é um sistema baseado em **IA Multiagente** desenvolvido para analisar automaticamente o sentimento de milhares de avaliações reais de produtos do e-commerce brasileiro, utilizando o dataset da **Lojas Americanas (B2W)** com mais de **130 mil reviews de clientes**.

    O sistema interpreta opiniões, identifica padrões de satisfação, detecta problemas recorrentes e gera relatórios profissionais em Markdown e PDF automaticamente.

    ---

    ## 🧭 Desafio Atual das Empresas e E-commerce

    As empresas precisam entender rapidamente:

    - A satisfação real do cliente  
    - Frustações por produto  
    - Comentários negativos que afetam vendas  
    - Pontos positivos que fortalecem a marca  
    - Regiões com melhor/ pior aceitação  
    - Evolução do sentimento ao longo do tempo  

    Porém:

    - São **milhares de avaliações por produto**  
    - Leitura manual é **impossível sem IA**  
    - Insights importantes passam despercebidos  
    - Decisões tornam-se lentas  

    O **SentimentX AI** resolve isso com **automação completa**, análise profunda e dashboards visuais.

    ---

    ## ⚙️ Desafios Encontrados no Dataset da Lojas Americanas

    O dataset oficial possui mais de **130 mil avaliações**, com:

    - Comentários muito curtos, longos ou ausentes  
    - Linguagem informal, gírias e ironias  
    - Repetição de produtos  
    - Registros incompletos  
    - Variações de sentimento dentro do mesmo produto  

    Esses desafios levaram à criação de um pipeline projetado para:

    - Limpeza automática do texto  
    - Análise de sentimento via VADER + Agent-LLM  
    - Integração com CrewAI para validação contextual  
    - Geração de relatórios e dashboards  
    - Filtros por **produto**, **estado**, **tempo** e **sentimento**  

    ---

    ## 🤖 Arquitetura Multiagente — O cérebro da plataforma

    O SentimentX AI utiliza agentes especializados que atuam em conjunto:

    ### **ReviewCleanerAgent**
    Limpa comentários, remove ruídos, normaliza textos e prepara os dados.

    ### **SentimentAnalyzerAgent**
    Aplica modelos de IA (VADER + LLM) para classificar emoções:  
    **Positivo — Neutro — Negativo**

    ### **InsightsAgent**
    Gera insights automáticos, detecta padrões, repetições e causas comuns.

    ### **ReportAgent**
    Constrói relatórios profissionais em **Markdown** e automaticamente converte em **PDF**.

    ### **DashboardAgent**
    Monta gráficos de:

    - Distribuição de sentimentos  
    - Ranking de produtos mais elogiados e mais criticados  
    - Sentimento por estado (UF)  
    - Evolução temporal das avaliações  

    ---

    ## 🎯 Objetivos Principais

    O SentimentX AI foi criado para:

    - 📈 Transformar avaliações em inteligência de negócio  
    - 🔍 Detectar rapidamente problemas em produtos  
    - ⭐ Acompanhar a reputação por estado  
    - 🧠 Encontrar padrões que humanos não conseguem ver  
    - 📝 Gerar relatórios automáticos em PDF  
    - 📊 Criar dashboards profissionais em segundos  
    - ⚡ Gerar insights acionáveis para empresas e vendedores  

    Ele reduz drasticamente o tempo de análise e aumenta a qualidade das decisões.

    ---

    ## 💡 Tecnologia e Metodologia

    O sistema utiliza:

    - 🧠 **CrewAI Framework** — orquestração das tarefas entre agentes  
    - 🔄 **Arquitetura Multiagente** — análise distribuída e colaborativa  
    - 📦 **Dataset Oficial B2W — 130 mil avaliações reais**  
    - 💾 **SQLite + Streamlit** — login, autenticação e interface  
    - 📊 **Matplotlib / Pandas** — gráficos e dashboards  
    - 📝 **Markdown2 + ReportLab** — relatórios profissionais PDF  
    - 🤖 **Fluxo ReAct** — análise contextual com agentes inteligentes  

    ### Fluxo ReAct aplicado à análise de sentimentos

    - **Thought:** entendimento dos comentários  
    - **Action:** cálculo dos sentimentos e geração dos dados  
    - **Observation:** validação com agentes  
    - 🔁 repetição até refinar o relatório final  

    ---

    ## 🚀 Resultados Esperados

    Com o SentimentX AI, é possível:

    - 📊 Analisar milhares de reviews em segundos  
    - 🚀 Tomar decisões baseadas em dados reais  
    - ⭐ Reduzir reclamações e aumentar satisfação  
    - 🔍 Encontrar produtos problemáticos e corrigi-los  
    - 💬 Obter feedback real dos consumidores  
    - 📄 Gerar relatórios prontos para diretoria  
    - 🌎 Ver sentimento por estado  
    - 🕒 Acompanhar a evolução do sentimento ao longo do tempo  

    ---

    ## 🗂️ Conclusão

    O **SentimentX AI** inaugura um novo padrão de inteligência para o varejo e e-commerce.

    Ao unir agentes especializados, dashboards, automação e IA generativa, o sistema entrega uma nova dimensão de:

    - velocidade  
    - precisão  
    - profundidade  
    - profissionalismo  

    É o novo modelo de análise de sentimentos para empresas que desejam crescer entendendo seu cliente.

    ---
    
    """)
