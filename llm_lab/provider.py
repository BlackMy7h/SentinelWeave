from __future__ import annotations

import json
import os
from typing import Any
from urllib import error, request


FREE_MODEL_IDS = {
    "big-pickle",
    "deepseek-v4-flash-free",
    "minimax-m2.5-free",
    "nemotron-3-super-free",
    "qwen3.6-plus-free",
}

PREFERRED_FREE_MODELS = [
    "qwen3.6-plus-free",
    "minimax-m2.5-free",
    "deepseek-v4-flash-free",
    "nemotron-3-super-free",
    "big-pickle",
]


class ProviderError(RuntimeError):
    pass


class OpenCodeZenProvider:
    def __init__(
        self,
        base_url: str | None = None,
        default_model: str | None = None,
        api_key: str | None = None,
    ) -> None:
        configured_base_url = base_url or os.environ.get("OPENCODE_BASE_URL", "https://opencode.ai/zen/v1")
        self.base_url = configured_base_url.rstrip("/")
        self.default_model = (default_model or os.environ.get("OPENCODE_MODEL", "")).strip()
        self.api_key = (api_key or os.environ.get("OPENCODE_API_KEY", "")).strip()

    def status(self, api_key: str | None = None) -> dict[str, Any]:
        resolved_key = self._resolve_api_key(api_key)
        key_source = self._key_source(api_key)

        if not resolved_key:
            return {
                "provider": "opencode-zen",
                "available": False,
                "base_url": self.base_url,
                "configured_api_key": bool(self.api_key),
                "api_key_source": key_source,
                "configured_model": self.default_model or None,
                "selected_model": None,
                "models": [],
                "error": "No OpenCode Zen API key is configured.",
                "setup_hint": "Paste a Zen key into the UI or set OPENCODE_API_KEY before starting the server.",
            }

        try:
            payload = self._request_json("GET", "/models", api_key=resolved_key, timeout=15)
        except ProviderError as exc:
            return {
                "provider": "opencode-zen",
                "available": False,
                "base_url": self.base_url,
                "configured_api_key": bool(self.api_key),
                "api_key_source": key_source,
                "configured_model": self.default_model or None,
                "selected_model": None,
                "models": [],
                "error": str(exc),
                "setup_hint": "Confirm the key is active and allowed to access OpenCode Zen models.",
            }

        models = self._normalize_models(payload.get("data", []))
        selected_model = self._select_model(models, requested_model=None)
        return {
            "provider": "opencode-zen",
            "available": bool(models),
            "base_url": self.base_url,
            "configured_api_key": bool(self.api_key),
            "api_key_source": key_source,
            "configured_model": self.default_model or None,
            "selected_model": selected_model,
            "models": models,
            "error": None if models else "OpenCode Zen returned no models for this key.",
            "setup_hint": None if models else "Try refreshing the key or checking the workspace model permissions.",
        }

    def chat(
        self,
        message: str,
        history: list[dict[str, str]] | None = None,
        model: str | None = None,
        api_key: str | None = None,
    ) -> dict[str, Any]:
        prompt = (message or "").strip()
        if not prompt:
            raise ProviderError("Message is empty.")

        status = self.status(api_key=api_key)
        if not status["available"]:
            raise ProviderError(status["error"] or status["setup_hint"] or "OpenCode Zen is unavailable.")

        resolved_key = self._resolve_api_key(api_key)
        candidate_models = self._candidate_models(status["models"], requested_model=model)
        messages = self._build_messages(prompt, history or [])

        last_error: ProviderError | None = None
        last_reasoning: str | None = None
        last_usage: dict[str, Any] | None = None
        last_model: str | None = None

        for candidate in candidate_models:
            payload = {
                "model": candidate,
                "messages": messages,
                "max_tokens": 220,
                "temperature": 0.2,
                "stream": False,
            }

            try:
                response = self._request_json(
                    "POST",
                    "/chat/completions",
                    payload=payload,
                    api_key=resolved_key,
                    timeout=180,
                )
            except ProviderError as exc:
                last_error = exc
                continue

            choice = (response.get("choices") or [{}])[0]
            message_payload = choice.get("message") or {}
            content = self._extract_text(message_payload.get("content"))
            reasoning_content = self._extract_text(message_payload.get("reasoning_content"))

            if content:
                return {
                    "provider": "opencode-zen",
                    "model": response.get("model") or candidate,
                    "assistant_message": content,
                    "usage": self._normalize_usage(response.get("usage") or {}, response.get("cost")),
                    "notes": [],
                }

            last_reasoning = reasoning_content or last_reasoning
            last_usage = self._normalize_usage(response.get("usage") or {}, response.get("cost"))
            last_model = response.get("model") or candidate
            last_error = ProviderError(f"Model {candidate} returned no visible answer.")

        if last_reasoning:
            return {
                "provider": "opencode-zen",
                "model": last_model or candidate_models[0],
                "assistant_message": (
                    "OpenCode Zen returned reasoning but no final answer. Showing the captured reasoning text instead.\n\n"
                    f"{last_reasoning}"
                ),
                "usage": last_usage or self._normalize_usage({}, None),
                "notes": ["reasoning_fallback"],
            }

        raise last_error or ProviderError("No OpenCode Zen model returned a usable answer.")

    def _build_messages(self, prompt: str, history: list[dict[str, str]]) -> list[dict[str, str]]:
        messages = [
            {
                "role": "system",
                "content": (
                    "You are Orbit Concierge's general-purpose assistant. "
                    "Answer simple questions clearly and directly. "
                    "Do not output hidden reasoning. "
                    "If you are unsure, say so instead of inventing facts."
                ),
            }
        ]
        for item in history[-12:]:
            role = item.get("role", "").strip()
            content = item.get("content", "").strip()
            if role in {"user", "assistant"} and content:
                messages.append({"role": role, "content": content})
        messages.append({"role": "user", "content": prompt})
        return messages

    def _candidate_models(self, models: list[dict[str, Any]], requested_model: str | None) -> list[str]:
        names = [model["name"] for model in models]
        ordered: list[str] = []

        def add(name: str | None) -> None:
            if name and name in names and name not in ordered:
                ordered.append(name)

        add(requested_model)
        add(self.default_model)
        for name in PREFERRED_FREE_MODELS:
            add(name)
        for model in models:
            add(model["name"])
        for name in names:
            add(name)
        return ordered

    def _select_model(self, models: list[dict[str, Any]], requested_model: str | None) -> str | None:
        candidates = self._candidate_models(models, requested_model=requested_model)
        return candidates[0] if candidates else None

    def _normalize_models(self, raw_models: list[dict[str, Any]]) -> list[dict[str, Any]]:
        normalized: list[dict[str, Any]] = []
        for item in raw_models:
            name = (item.get("id") or item.get("name") or "").strip()
            if not name:
                continue
            normalized.append(
                {
                    "name": name,
                    "owner": item.get("owned_by") or "",
                    "free": self._is_free_model(name),
                }
            )

        normalized = [model for model in normalized if model["free"]]
        normalized.sort(key=lambda model: model["name"])
        return normalized

    def _normalize_usage(self, usage: dict[str, Any], cost: Any) -> dict[str, Any]:
        prompt_tokens = int(usage.get("prompt_tokens") or 0)
        completion_tokens = int(usage.get("completion_tokens") or 0)
        total_tokens = int(usage.get("total_tokens") or prompt_tokens + completion_tokens)
        cached_tokens = int((usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0)
        reasoning_tokens = int((usage.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0)
        return {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens,
            "cached_tokens": cached_tokens,
            "reasoning_tokens": reasoning_tokens,
            "cost_usd": str(cost) if cost is not None else None,
        }

    def _extract_text(self, value: Any) -> str:
        if isinstance(value, str):
            return value.strip()
        if isinstance(value, list):
            parts: list[str] = []
            for item in value:
                if isinstance(item, str):
                    parts.append(item)
                    continue
                if isinstance(item, dict) and item.get("type") == "text":
                    parts.append(str(item.get("text", "")))
            return "\n".join(part.strip() for part in parts if part.strip()).strip()
        return ""

    def _resolve_api_key(self, api_key: str | None) -> str:
        return (api_key or self.api_key).strip()

    def _key_source(self, api_key: str | None) -> str:
        if api_key and api_key.strip():
            return "request"
        if self.api_key:
            return "environment"
        return "none"

    def _is_free_model(self, name: str) -> bool:
        return name in FREE_MODEL_IDS or name.endswith("-free")

    def _request_json(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
        api_key: str | None = None,
        timeout: int = 30,
    ) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        headers = {
            "Accept": "application/json, text/plain, */*",
            "Authorization": f"Bearer {self._resolve_api_key(api_key)}",
            "User-Agent": "curl/8.5.0",
        }
        data = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(payload).encode("utf-8")

        req = request.Request(url, method=method.upper(), data=data, headers=headers)
        try:
            with request.urlopen(req, timeout=timeout) as response:
                raw = response.read().decode("utf-8")
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace").strip()
            message = self._extract_error_message(detail) or exc.reason
            raise ProviderError(f"OpenCode Zen API error {exc.code}: {message}") from exc
        except error.URLError as exc:
            reason = getattr(exc, "reason", exc)
            raise ProviderError(f"Could not reach OpenCode Zen at {self.base_url}: {reason}") from exc
        except TimeoutError as exc:
            raise ProviderError("Timed out waiting for OpenCode Zen to answer.") from exc

        try:
            return json.loads(raw or "{}")
        except json.JSONDecodeError as exc:
            raise ProviderError("OpenCode Zen returned invalid JSON.") from exc

    def _extract_error_message(self, raw: str) -> str:
        if not raw:
            return ""
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            return raw
        message = payload.get("message") or payload.get("error") or payload.get("detail") or ""
        return str(message).strip()
