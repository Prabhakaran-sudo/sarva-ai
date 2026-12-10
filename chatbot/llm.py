import requests
from config.settings import S


class LLMNotConfigured(Exception):
    pass


def generate(system, messages, max_tokens=700):
    if not S.LLM_API_KEY:
        raise LLMNotConfigured("LLM_API_KEY is not set")
    p, m = S.LLM_PROVIDER, S.LLM_MODEL
    if p == "anthropic":
        r = requests.post("https://api.anthropic.com/v1/messages", timeout=60,
                          headers={"x-api-key": S.LLM_API_KEY, "anthropic-version": "2023-06-01"},
                          json={"model": m, "max_tokens": max_tokens, "system": system, "messages": messages})
        r.raise_for_status()
        return r.json()["content"][0]["text"]
    if p == "openai":
        r = requests.post("https://api.openai.com/v1/chat/completions", timeout=60,
                          headers={"Authorization": f"Bearer {S.LLM_API_KEY}"},
                          json={"model": m, "max_tokens": max_tokens,
                                "messages": [{"role": "system", "content": system}] + messages})
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    if p == "gemini":
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                          timeout=60, headers={"x-goog-api-key": S.LLM_API_KEY},
                          json={"system_instruction": {"parts": [{"text": system}]},
                                "contents": [{"role": "user" if x["role"] == "user" else "model",
                                              "parts": [{"text": x["content"]}]} for x in messages]})
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    raise LLMNotConfigured(f"Unknown LLM_PROVIDER '{p}'")