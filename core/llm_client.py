from typing import Any, Dict, Optional
import os
import asyncio
from concurrent.futures import ThreadPoolExecutor

from pydantic import BaseModel

# TODO: support vLLM and more advanced local inference


class LLMResult(BaseModel):
    text: str
    meta: Dict[str, Any] = {}


class LLMClient:
    """Simple LLM client abstraction.

    By default this will call an external API (e.g., OpenAI) if `OPENAI_API_KEY` is set.
    Otherwise it can fallback to a local HuggingFace model (sync, executed in a threadpool).

    TODO: add vLLM async integration and model config options.
    """

    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or os.getenv("PISENSE_MODEL", "gpt-neo-125M")
        self.api_key = os.getenv("OPENAI_API_KEY")
        self._executor = ThreadPoolExecutor(max_workers=2)

    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """Generate text from prompt asynchronously.

        Returns a dict: {"text": str, "meta": {...}}
        """
        if self.api_key:
            return await self._call_openai(prompt, **kwargs)
        else:
            return await asyncio.get_event_loop().run_in_executor(self._executor, self._local_generate, prompt, kwargs)

    async def _call_openai(self, prompt: str, **kwargs) -> Dict[str, Any]:
        import httpx

        # Minimal OpenAI-compatible call; user must provide API key
        url = "https://api.openai.com/v1/completions"
        payload = {
            "model": os.getenv("OPENAI_MODEL", "text-davinci-003"),
            "prompt": prompt,
            "max_tokens": kwargs.get("max_tokens", 256),
            "temperature": kwargs.get("temperature", 0.2),
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.post(url, json=payload, headers=headers)
            r.raise_for_status()
            data = r.json()
        text = data.get("choices", [{}])[0].get("text", "")
        return {"text": text.strip(), "meta": {"provider": "openai", "raw": data}}

    def _local_generate(self, prompt: str, kwargs) -> Dict[str, Any]:
        # Simple HuggingFace fallback. This is sync and run in a thread pool.
        try:
            from transformers import pipeline

            pipe = pipeline("text-generation", model=self.model_name)
            out = pipe(prompt, max_length=kwargs.get("max_tokens", 256), do_sample=False)
            text = out[0]["generated_text"]
            return {"text": text, "meta": {"provider": "local_hf"}}
        except Exception as e:
            return {"text": "", "meta": {"error": str(e)}}
