import os
import time
from dotenv import load_dotenv
from google import genai
from groq import Groq

load_dotenv()

# Tabela de preços estimados por 1 milhão de tokens (USD) - ajuste conforme a tabela vigente
PRICING = {
    "gemini-3.5-flash-lite": {"input": 0.10, "output": 0.40},
    "openai/gpt-oss-120b": {"input": 0.59, "output": 0.79}, 
}

def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    prices = PRICING.get(model, {"input": 0.0, "output": 0.0})
    cost = (input_tokens / 1_000_000) * prices["input"] + (output_tokens / 1_000_000) * prices["output"]
    return round(cost, 6)

def call_gemini(prompt: str, model: str = "gemini-3.5-flash-lite") -> dict:
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    start = time.perf_counter()
    response = client.models.generate_content(model=model, contents=prompt)
    latency = round(time.perf_counter() - start, 3)

    in_tokens = response.usage_metadata.prompt_token_count or 0
    out_tokens = response.usage_metadata.candidates_token_count or 0

    return {
        "model": model,
        "response": response.text,
        "latency_sec": latency,
        "input_tokens": in_tokens,
        "output_tokens": out_tokens,
        "estimated_cost_usd": estimate_cost(model, in_tokens, out_tokens),
    }

def call_groq(prompt: str, model: str = "openai/gpt-oss-120b") -> dict:
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    start = time.perf_counter()
    completion = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
    )
    latency = round(time.perf_counter() - start, 3)

    in_tokens = completion.usage.prompt_tokens
    out_tokens = completion.usage.completion_tokens

    return {
        "model": model,
        "response": completion.choices[0].message.content,
        "latency_sec": latency,
        "input_tokens": in_tokens,
        "output_tokens": out_tokens,
        "estimated_cost_usd": estimate_cost(model, in_tokens, out_tokens),
    }