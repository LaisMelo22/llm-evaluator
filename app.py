import json
import os
import pandas as pd
import streamlit as st
from evaluator import call_gemini, call_groq

st.set_page_config(page_title="LLM Evaluator", page_icon="⚖️", layout="wide")

# CSS customizado para visual profissional + ajuste do selectbox
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    .app-header {
        background: linear-gradient(90deg, #1E293B 0%, #312E81 100%);
        border: 1px solid #4338CA;
        border-radius: 14px;
        padding: 20px 24px;
        margin-bottom: 20px;
    }
    .app-header h1 {
        color: #F8FAFC;
        font-size: 1.8rem;
        margin: 0;
    }
    .app-header p {
        color: #CBD5E1;
        margin: 6px 0 0 0;
        font-size: 0.95rem;
    }
    .model-card {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 12px;
    }
    .model-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #F8FAFC;
        margin-bottom: 8px;
    }
    .metric-row {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
    }
    .metric-badge {
        background-color: #0F172A;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 6px 12px;
        font-size: 0.85rem;
        color: #CBD5E1;
    }
    .metric-badge b {
        color: #818CF8;
    }
    /* Deixa o seletor de prompts com cara de dropdown clássico */
    div[data-baseweb="select"] > div {
        cursor: pointer;
        border-radius: 10px;
    }
    div[data-baseweb="select"] input {
        cursor: pointer;
        caret-color: transparent;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="app-header">
    <h1>⚖️ Avaliador de Respostas de LLMs</h1>
    <p>Benchmark lado a lado: <b>Gemini</b> vs. <b>Groq (OpenAI GPT-OSS)</b> — análise de latência, consumo de tokens, custo e qualidade.</p>
</div>
""", unsafe_allow_html=True)

RESULTS_FILE = "results.csv"

with open("prompts.json", "r", encoding="utf-8") as f:
    prompts = json.load(f)

selected_id = st.selectbox(
    "Escolha um prompt do benchmark:",
    options=[p["id"] for p in prompts],
    format_func=lambda x: f"{x} - {next(p['categoria'] for p in prompts if p['id'] == x)}",
)
prompt_obj = next(p for p in prompts if p["id"] == selected_id)

# Limpa as respostas antigas automaticamente ao trocar de prompt
if st.session_state.get("last_prompt_id") != selected_id:
    st.session_state.pop("res_gemini", None)
    st.session_state.pop("res_groq", None)
    st.session_state["last_prompt_id"] = selected_id

st.info(f"**Prompt:** {prompt_obj['prompt']}")

if st.button("🚀 Executar nos dois modelos", type="primary"):
    with st.spinner("Consultando APIs do Gemini e da Groq..."):
        st.session_state["res_gemini"] = call_gemini(prompt_obj["prompt"])
        st.session_state["res_groq"] = call_groq(prompt_obj["prompt"])

if "res_gemini" in st.session_state and "res_groq" in st.session_state:
    col1, col2 = st.columns(2)
    evaluations = []

    for col, key, label in [
        (col1, "res_gemini", "Gemini"),
        (col2, "res_groq", "Groq"),
    ]:
        data = st.session_state[key]
        with col:
            st.markdown(f"""
            <div class="model-card">
                <div class="model-title">{label} <span style="color:#94A3B8; font-weight:400; font-size:0.88rem;">({data['model']})</span></div>
                <div class="metric-row">
                    <div class="metric-badge">⏱️ Tempo: <b>{data['latency_sec']}s</b></div>
                    <div class="metric-badge">🔢 Tokens: <b>{data['input_tokens']}/{data['output_tokens']}</b></div>
                    <div class="metric-badge">💰 Custo: <b>${data['estimated_cost_usd']}</b></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.text_area(
                "Resposta",
                value=data["response"],
                height=240,
                key=f"txt_{key}_{selected_id}",
            )

            st.caption("Avalie manualmente a saída acima (1 = ruim, 5 = excelente):")
            precisao = st.slider("Precisão (1-5)", 1, 5, 4, key=f"prec_{key}_{selected_id}")
            clareza = st.slider("Clareza (1-5)", 1, 5, 4, key=f"clar_{key}_{selected_id}")
            alucinacao = st.selectbox(
                "Houve alucinação?",
                ["Não", "Parcial", "Sim"],
                key=f"aluc_{key}_{selected_id}",
            )

            evaluations.append({
                "prompt_id": prompt_obj["id"],
                "categoria": prompt_obj["categoria"],
                **data,
                "precisao": precisao,
                "clareza": clareza,
                "alucinacao": alucinacao,
            })

if st.button("Salvar Avaliação em CSV"):
        df_new = pd.DataFrame(evaluations)
        if os.path.exists(RESULTS_FILE) and os.path.getsize(RESULTS_FILE) > 0:
            df_new.to_csv(RESULTS_FILE, mode="a", header=False, index=False, encoding="utf-8")
        else:
            df_new.to_csv(RESULTS_FILE, index=False, encoding="utf-8")
        st.success("Avaliação salva em results.csv.")
        st.rerun()

st.divider()
st.subheader("Histórico de Avaliações e Comparativo")
if os.path.exists(RESULTS_FILE) and os.path.getsize(RESULTS_FILE) > 0:
    try:
        df = pd.read_csv(RESULTS_FILE, encoding="utf-8", on_bad_lines="skip")
        if not df.empty:
            st.dataframe(df, use_container_width=True)
            cols_num = [c for c in ["latency_sec", "estimated_cost_usd", "precisao", "clareza"] if c in df.columns]
            if "model" in df.columns and cols_num:
                summary = df.groupby("model")[cols_num].mean()
                st.write("**Média por modelo:**")
                st.dataframe(summary, use_container_width=True)
        else:
            st.caption("O arquivo results.csv ainda está vazio.")
    except Exception as e:
        st.error(f"Erro ao ler results.csv: {e}")
else:
    st.caption("Nenhuma avaliação salva ainda. Execute um prompt e clique em Salvar Avaliação em CSV.")