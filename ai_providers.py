"""Provider-neutral AI interfaces. No provider is called unless explicitly configured."""
from __future__ import annotations
import os
from typing import Any

class ProviderNotConfigured(RuntimeError):
    pass

class BaseAIProvider:
    name = "base"
    def configured(self) -> bool:
        return False
    async def analyse(self, system_prompt: str, payload: dict[str, Any]) -> dict[str, Any]:
        raise ProviderNotConfigured(f"{self.name} provider is not configured")

class OpenAIProvider(BaseAIProvider):
    name = "openai"
    def configured(self): return bool(os.getenv("OPENAI_API_KEY"))
    async def analyse(self, system_prompt, payload):
        if not self.configured(): raise ProviderNotConfigured("OPENAI_API_KEY is missing")
        import httpx
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post("https://api.openai.com/v1/chat/completions", headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"}, json={"model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), "temperature": 0.1, "response_format": {"type":"json_object"}, "messages":[{"role":"system","content":system_prompt},{"role":"user","content":str(payload)}]})
            r.raise_for_status(); return _json_content(r.json()["choices"][0]["message"]["content"])

class GeminiProvider(BaseAIProvider):
    name = "gemini"
    def configured(self): return bool(os.getenv("GEMINI_API_KEY"))
    async def analyse(self, system_prompt, payload):
        if not self.configured(): raise ProviderNotConfigured("GEMINI_API_KEY is missing")
        import httpx, json
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={os.environ['GEMINI_API_KEY']}"
        async with httpx.AsyncClient(timeout=30) as client:
            r=await client.post(url,json={"system_instruction":{"parts":[{"text":system_prompt}]},"contents":[{"parts":[{"text":json.dumps(payload)}]}],"generationConfig":{"responseMimeType":"application/json"}})
            r.raise_for_status(); return _json_content(r.json()["candidates"][0]["content"]["parts"][0]["text"])

class AnthropicProvider(BaseAIProvider):
    name = "anthropic"
    def configured(self): return bool(os.getenv("ANTHROPIC_API_KEY"))
    async def analyse(self, system_prompt, payload):
        if not self.configured(): raise ProviderNotConfigured("ANTHROPIC_API_KEY is missing")
        import httpx, json
        async with httpx.AsyncClient(timeout=30) as client:
            r=await client.post("https://api.anthropic.com/v1/messages",headers={"x-api-key":os.environ["ANTHROPIC_API_KEY"],"anthropic-version":"2023-06-01"},json={"model":os.getenv("ANTHROPIC_MODEL","claude-3-7-sonnet-latest"),"max_tokens":700,"system":system_prompt+" Return only valid JSON.","messages":[{"role":"user","content":json.dumps(payload)}]})
            r.raise_for_status(); return _json_content(r.json()["content"][0]["text"])

def _json_content(value: str) -> dict[str, Any]:
    import json
    value=value.strip()
    if value.startswith("```"): value=value.split("\n",1)[1].rsplit("```",1)[0]
    data=json.loads(value)
    if not isinstance(data,dict): raise ValueError("AI provider response must be a JSON object")
    return data

PROVIDERS = {p.name:p for p in (OpenAIProvider(), GeminiProvider(), AnthropicProvider())}

def provider_status():
    return [{"provider":name,"configured":provider.configured()} for name,provider in PROVIDERS.items()]
