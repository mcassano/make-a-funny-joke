"""Thin OpenRouter client. Text in, text (or parsed JSON) out."""

import json
import os
import re
from pathlib import Path

import requests
from dotenv import load_dotenv

API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "anthropic/claude-opus-5-5"

load_dotenv(Path(__file__).parent / ".env")


class LLMError(RuntimeError):
    pass


class OpenRouter:
    def __init__(self, model=None, temperature=1.0, timeout=120):
        self.key = os.environ.get("OPENROUTER_API_KEY")
        if not self.key:
            raise LLMError("OPENROUTER_API_KEY not set (put it in .env)")
        self.model = model or os.environ.get("OPENROUTER_MODEL") or DEFAULT_MODEL
        self.temperature = temperature
        self.timeout = timeout

    def chat(self, system, user, temperature=None):
        resp = requests.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {self.key}",
                "Content-Type": "application/json",
                "X-Title": "make-a-funny-joke",
            },
            json={
                "model": self.model,
                "temperature": self.temperature if temperature is None else temperature,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            },
            timeout=self.timeout,
        )
        if resp.status_code != 200:
            raise LLMError(f"OpenRouter {resp.status_code}: {resp.text[:300]}")
        try:
            return resp.json()["choices"][0]["message"]["content"]
        except (KeyError, IndexError, ValueError) as e:
            raise LLMError(f"Unexpected response shape: {resp.text[:300]}") from e

    def chat_json(self, system, user, temperature=None):
        """Ask for JSON; retry once with a nudge if parsing fails."""
        system = system + "\n\nRespond with ONLY valid JSON. No prose, no code fences."
        text = self.chat(system, user, temperature)
        try:
            return extract_json(text)
        except ValueError:
            text = self.chat(
                system,
                user + "\n\nYour last reply was not valid JSON. Reply with JSON only.",
                temperature,
            )
            return extract_json(text)


def extract_json(text):
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fence:
        text = fence.group(1).strip()
    try:
        return json.loads(text)
    except ValueError:
        pass
    # fall back to the first {...} or [...] span
    for open_c, close_c in (("{", "}"), ("[", "]")):
        start, end = text.find(open_c), text.rfind(close_c)
        if start != -1 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except ValueError:
                continue
    raise ValueError("no JSON found in model output")
