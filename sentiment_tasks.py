from textwrap import dedent

class SentimentTasks:

    def create_ingest_task(self, agent, profile):
        return {
            "name": "ingest",
            "agent": agent,
            "description": dedent(f"""
                Carregar dataset CSV: {profile.get('file_path')}
                Filtrar por nome do produto: {profile.get('product_name')}
            """),
            "expected_output": "Dados carregados, validados e prontos para análise."
        }

    def create_analyze_task(self, context, agent, profile):
        return {
            "name": "analyze",
            "agent": agent,
            "description": "Analisar sentimentos das avaliações usando VADER.",
            "expected_output": "Dataset com score de sentimento e classificação (positivo, neutro, negativo)."
        }

    def create_aggregate_task(self, context, agent, profile):
        return {
            "name": "aggregate",
            "agent": agent,
            "description": "Gerar métricas agregadas de sentimento.",
            "expected_output": "Resumo estatístico: média, contagem por classe e tendências."
        }

    def create_report_task(self, context, agent, profile):
        return {
            "name": "report",
            "agent": agent,
            "description": "Gerar relatório de sentimento em formato markdown.",
            "expected_output": "Relatório final estruturado em Markdown pronto para conversão em PDF."
        }
