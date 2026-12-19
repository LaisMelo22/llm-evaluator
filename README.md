# Avaliador de Respostas de LLMs (Gemini vs. Groq)

Aplicação web em **Python + Streamlit** para executar benchmarks lado a lado entre modelos de linguagem (**Gemini** e **Groq / OpenAI GPT-OSS**), registrando respostas em CSV e consolidando métricas de **latência, consumo de tokens, custo estimado e avaliação humana** (precisão, clareza e alucinação).

## Objetivo
Demonstrar na prática conceitos de **LLM Evaluation**, **observabilidade** e **otimização de custos de APIs de IA**, comparando diferentes provedores sobre um conjunto padronizado de prompts (`prompts.json`).

## Funcionalidades
- Execução simultânea de prompts categorizados (**Factualidade / Alucinação**, **Raciocínio / Código**, **Síntese e Clareza**) nas APIs do Google Gemini e da Groq.
- Medição automática de **tempo de resposta (s)**, **tokens de entrada/saída** e **custo estimado por requisição (USD)**.
- Interface para avaliação humana de **Precisão (1-5)**, **Clareza (1-5)** e detecção de **Alucinação** (`Não`, `Parcial`, `Sim`).
- Persistência dos resultados em `results.csv` e painel com **Média por modelo**.
  
## Demonstração da Interface

### Comparação lado a lado (métricas e respostas)
![Interface principal do avaliador](assets/interface.png)

### Histórico de avaliações e média por modelo
![Tabela de histórico e média comparativa](assets/resultados.png)

## Resultados do Benchmark Inicial

| Modelo | Latência média (s) | Custo médio est. (USD) | Precisão (média) | Clareza (média) |
| :--- | :---: | :---: | :---: | :---: |
| `gemini-3.5-flash-lite` | 3.03s | $0.0001 | 4.0 | 4.0 |
| `openai/gpt-oss-120b` (Groq) | 1.64s | $0.0006 | 4.0 | 4.0 |

**Principais insights:**
- **Custo:** o `gemini-3.5-flash-lite` apresentou custo médio ~6x menor nos testes iniciais.
- **Velocidade:** o `openai/gpt-oss-120b` via Groq foi quase 2x mais rápido em média (`1.636s` vs. `3.0255s`).
- **Segurança / Não alucinação:** no prompt `fact_01` (Nobel de Física 2024), o modelo via Groq informou corretamente seu corte de conhecimento em vez de inventar uma resposta.

## Tecnologias
- Python 3
- Streamlit
- Pandas
- Google GenAI SDK (`google-genai`)
- Groq SDK (`groq`)
- `python-dotenv`

## Como executar localmente

1. Clone o repositório:
   ```bash
   git clone [https://github.com/LaisMelo22/llm-evaluator.git](https://github.com/LaisMelo22/llm-evaluator.git)
   cd llm-evaluator
