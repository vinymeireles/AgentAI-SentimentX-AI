# sentiment_components.py
import os
from textwrap import dedent

# NOTE: crewai Agent class is used if available. keep loose coupling.
try:
    from crewai import Agent, LLM
except Exception:
    Agent = None
    LLM = None

class SentimentAgents:
    def __init__(self):
        # use environment OPENAI_API_KEY if you use crewai LLM
        api_key = os.getenv("OPENAI_API_KEY")
        if LLM:
            self.llm = LLM(model="gpt-4o-mini", api_key=api_key)
        else:
            self.llm = None

    def ingest_agent(self):
        if Agent:
            return Agent(
                role="IngestAgent",
                goal=dedent("""
                    Carregar e pré-processar os dados de reviews Olist,
                    validar colunas, filtrar por product_id/seller_id/periodo.
                """),
                backstory="Especialista em dados e ETL para e-commerce.",
                llm=self.llm,
                verbose=True,
                max_iter=3,
                allow_delegation=False
            )
        return None

    def analysis_agent(self):
        if Agent:
            return Agent(
                role="AnalysisAgent",
                goal=dedent("""
                    Analisar sentimento das reviews, detectar polaridade,
                    extrair tópicos e identificar menções a logística/qualidade/atendimento.
                """),
                backstory="Cientista de dados com foco em NLP e análise de sentimento.",
                llm=self.llm,
                verbose=True,
                max_iter=8,
                allow_delegation=False
            )
        return None

    def aggregation_agent(self):
        if Agent:
            return Agent(
                role="AggregationAgent",
                goal=dedent("""
                    Agregar as análises por produto, vendedor e período,
                    gerar métricas: média de sentimento, % positivos/neutros/negativos.
                """),
                backstory="Analista que transforma resultados em métricas úteis de negócio.",
                llm=self.llm,
                verbose=True,
                max_iter=5,
                allow_delegation=False
            )
        return None

    def report_agent(self):
        if Agent:
            return Agent(
                role="ReportAgent",
                goal=dedent("""
                    Gerar relatório em markdown com resumo executivo,
                    insights, recomendações e KPIs.
                """),
                backstory="Copywriter técnico para relatórios analíticos.",
                llm=self.llm,
                verbose=True,
                max_iter=4,
                allow_delegation=False
            )
        return None

    # fallback simple generator (local processing)
    def simple_generate(self, profile_data, output_dir):
        """
        Simple fallback: load CSV, compute sentiment with VADER, aggregate and save markdown.
        """
        from sentiment_tools import simple_pipeline
        md = simple_pipeline(profile_data, output_dir)
        return md
