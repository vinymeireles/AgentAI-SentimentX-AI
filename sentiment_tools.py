# sentiment_tools.py
import os
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from sentiment_utils import save_markdown

analyzer = SentimentIntensityAnalyzer()

def compute_sentiment(text):
    if not isinstance(text, str) or text.strip() == "":
        return 0.0, "neutral"
    v = analyzer.polarity_scores(text)
    score = v["compound"]
    if score >= 0.05:
        label = "positive"
    elif score <= -0.05:
        label = "negative"
    else:
        label = "neutral"
    return score, label

def simple_pipeline(profile, output_dir):
    """
    Pipeline real usado pelo app:
    - Carrega o CSV
    - Filtra por NOME DO PRODUTO (texto)
    - Aplica VADER
    - Gera KPIs
    - Salva relatório em markdown
    """

    path = profile.get("file_path")
    produto = profile.get("product_name")

    if not path or not os.path.exists(path):
        md = "# Falha: arquivo CSV não encontrado"
        save_markdown(os.path.join(output_dir, "sentiment_report.md"), md)
        return md

    df = pd.read_csv(path, low_memory=False)

    # detectar coluna de texto automaticamente
    text_col = None
    for c in ["review_comment_message", "review_comment", "review_text", "review"]:
        if c in df.columns:
            text_col = c
            break

    if text_col is None:
        md = "# Falha: coluna de avaliações não encontrada"
        save_markdown(os.path.join(output_dir, "sentiment_report.md"), md)
        return md

    # Filtro por nome do produto (se existir)
    if produto and "product_name" in df.columns:
        df = df[df["product_name"].astype(str).str.lower().str.contains(produto.lower(), na=False)]

    # Aplicar VADER
    df["sentiment_score"] = df[text_col].fillna("").apply(lambda t: compute_sentiment(t)[0])
    df["sentiment_label"] = df[text_col].fillna("").apply(lambda t: compute_sentiment(t)[1])

    n = len(df)
    #mean_score = df["sentiment_score"].mean() if n > 0 else 0.0
    mean_score = df["sentiment_score"].replace(0, None).mean()

    counts = df["sentiment_label"].value_counts().to_dict()

    md_lines = []
    md_lines.append("### 📊 Relatório de Sentimento — SentimentX AI\n")
    md_lines.append(f"**Produto filtrado:** {produto if produto else 'Todos'}\n")
    md_lines.append(f"**Registros analisados:** {n}\n")
    md_lines.append(f"**Média geral:** {mean_score:.4f}\n")

    md_lines.append(f"- ✅ Positivos: {counts.get('positive',0)}")
    md_lines.append(f"- ⚖️ Neutros: {counts.get('neutral',0)}")
    md_lines.append(f"- ❌ Negativos: {counts.get('negative',0)}\n")

    md_lines.append("#### 🔴 Exemplos Negativos")
    top_neg = df[df["sentiment_label"]=="negative"].sort_values("sentiment_score").head(5)
    for _, row in top_neg.iterrows():
        md_lines.append(f"- {str(row[text_col])[:300]}")

    md_lines.append("#### 🟢 Exemplos Positivos")
    top_pos = df[df["sentiment_label"]=="positive"].sort_values("sentiment_score", ascending=False).head(5)
    for _, row in top_pos.iterrows():
        md_lines.append(f"- {str(row[text_col])[:300]}")

    md = "\n".join(md_lines)
    save_markdown(os.path.join(output_dir, "sentiment_report.md"), md)
    return md
