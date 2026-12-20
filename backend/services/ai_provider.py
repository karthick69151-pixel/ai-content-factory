"""AI Provider service - wraps Google Gemini via REST API with hard timeouts and resilience."""

import os
import logging
import json
import hashlib
import threading
import urllib.request
import urllib.error
import time
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv
from pathlib import Path

logger = logging.getLogger("content_factory")

# Load environment variables from .env file (project root)
_ENV_PATH = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(_ENV_PATH, override=False)

# Timeout for AI generation calls (seconds) - prevents hanging the server
AI_GENERATION_TIMEOUT = int(os.getenv("AI_GENERATION_TIMEOUT", "8"))

# Retry settings
MAX_RETRIES = int(os.getenv("AI_MAX_RETRIES", "2"))
RETRY_DELAY = float(os.getenv("AI_RETRY_DELAY", "1.0"))

# Circuit breaker settings
CIRCUIT_BREAKER_THRESHOLD = int(os.getenv("AI_CIRCUIT_BREAKER_THRESHOLD", "3"))
CIRCUIT_BREAKER_TIMEOUT = float(os.getenv("AI_CIRCUIT_BREAKER_TIMEOUT", "30.0"))

# Simple TTL response cache settings
AI_CACHE_TTL = float(os.getenv("AI_CACHE_TTL", "300"))
AI_CACHE_MAX_SIZE = int(os.getenv("AI_CACHE_MAX_SIZE", "128"))

# API bases
GEMINI_API_BASE = os.getenv(
    "GEMINI_API_BASE",
    "https://generativelanguage.googleapis.com/v1beta",
)
OPENROUTER_API_BASE = os.getenv(
    "OPENROUTER_API_BASE",
    "https://openrouter.ai/api/v1",
)
OPENAI_API_BASE = os.getenv(
    "OPENAI_API_BASE",
    "https://api.openai.com/v1",
)


def _is_real_key(key: Optional[str]) -> bool:
    """Return True if an API key looks genuinely configured."""
    if not key:
        return False
    lower = key.lower()
    if key.startswith("your_") or "your_google_api_key" in lower or "your_api_key" in lower:
        return False
    return True


class _ResponseCache:
    """Thread-safe in-memory TTL cache for AI responses."""

    def __init__(self, ttl: float = 300.0, max_size: int = 128):
        self.ttl = ttl
        self.max_size = max_size
        self._lock = threading.Lock()
        self._store: Dict[str, tuple[float, Dict[str, Any]]] = {}

    def make_key(self, provider: str, model: str, prompt: str, temperature: float, max_tokens: Optional[int]) -> str:
        raw = f"{provider}|{model}|{temperature}|{max_tokens}|{prompt}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def get(self, key: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            entry = self._store.get(key)
            if not entry:
                return None
            expires_at, value = entry
            if time.time() > expires_at:
                del self._store[key]
                return None
            cached = dict(value)
            cached["cached"] = True
            return cached

    def set(self, key: str, value: Dict[str, Any]) -> None:
        with self._lock:
            if len(self._store) >= self.max_size:
                oldest_key = min(self._store, key=lambda k: self._store[k][0])
                del self._store[oldest_key]
            self._store[key] = (time.time() + self.ttl, dict(value))

    def clear(self) -> None:
        with self._lock:
            self._store.clear()


_response_cache = _ResponseCache(ttl=AI_CACHE_TTL, max_size=AI_CACHE_MAX_SIZE)


class CircuitBreaker:
    """Simple circuit breaker to prevent hammering a failing AI API."""

    def __init__(self, failure_threshold: int = 3, timeout: float = 30.0):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failures = 0
        self.last_failure_time: Optional[float] = None
        self.state = "closed"  # closed, open, half-open

    def record_success(self):
        self.failures = 0
        self.state = "closed"

    def record_failure(self):
        self.failures += 1
        self.last_failure_time = time.time()
        if self.failures >= self.failure_threshold:
            self.state = "open"

    def can_attempt(self) -> bool:
        if self.state == "closed":
            return True
        if self.state == "open":
            if self.last_failure_time and (time.time() - self.last_failure_time) > self.timeout:
                self.state = "half-open"
                return True
            return False
        if self.state == "half-open":
            return True
        return False


class AIProvider:
    """Provider-independent AI text generation with Gemini, OpenRouter, and OpenAI.

    Uses REST APIs directly via stdlib urllib (no external AI SDK required)
    for strict timeout control, TTL response caching, automatic fallback,
    retries, and circuit breaker protection.
    """

    def __init__(self, provider: str = None, model: str = None, use_cache: bool = True):
        self.provider = provider or os.getenv("DEFAULT_AI_PROVIDER", "gemini")
        self.model = model or self._default_model(self.provider)
        self.use_cache = use_cache
        self._api_key = self._get_api_key(self.provider)
        self._available = self._check_available()
        self._circuit_breaker = CircuitBreaker(
            failure_threshold=CIRCUIT_BREAKER_THRESHOLD,
            timeout=CIRCUIT_BREAKER_TIMEOUT,
        )

    @staticmethod
    def _get_api_key(provider: str) -> Optional[str]:
        key_map = {
            "gemini": "GOOGLE_API_KEY",
            "openrouter": "OPENROUTER_API_KEY",
            "openai": "OPENAI_API_KEY",
        }
        env_name = key_map.get(provider)
        return os.getenv(env_name) if env_name else None

    @staticmethod
    def configured_providers() -> Dict[str, bool]:
        """Return availability flags for all supported providers (never exposes keys)."""
        return {
            "gemini": _is_real_key(os.getenv("GOOGLE_API_KEY")),
            "openrouter": _is_real_key(os.getenv("OPENROUTER_API_KEY")),
            "openai": _is_real_key(os.getenv("OPENAI_API_KEY")),
        }

    def _default_model(self, provider: str = None) -> str:
        prov = provider or self.provider
        defaults = {
            "gemini": os.getenv("GEMINI_MODEL", "gemini-flash-latest"),
            "openrouter": os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet"),
            "openai": os.getenv("OPENAI_MODEL", "gpt-4o"),
        }
        return defaults.get(prov, "gemini-flash-latest")

    def _check_available(self) -> bool:
        """Check if a real AI API is configured for the selected provider."""
        if self.provider not in ("gemini", "openrouter", "openai"):
            logger.info(
                f"Provider '{self.provider}' not supported - using placeholder"
            )
            return False

        if not _is_real_key(self._api_key):
            logger.warning(f"API key for '{self.provider}' not configured - using placeholder AI")
            return False

        return True

    def is_available(self) -> bool:
        return self._available

    def _build_request(
        self,
        provider: str,
        model: str,
        api_key: str,
        prompt: str,
        temperature: float,
        max_output_tokens: Optional[int],
    ) -> tuple[str, bytes, Dict[str, str]]:
        """Build URL, JSON body, and headers for the target provider."""
        if provider == "gemini":
            url = f"{GEMINI_API_BASE}/models/{model}:generateContent?key={api_key}"
            body: Dict[str, Any] = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": temperature},
            }
            if max_output_tokens:
                body["generationConfig"]["maxOutputTokens"] = max_output_tokens
            headers = {"Content-Type": "application/json"}
            return url, json.dumps(body).encode("utf-8"), headers

        if provider == "openrouter":
            url = f"{OPENROUTER_API_BASE}/chat/completions"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            }
        else:  # openai
            url = f"{OPENAI_API_BASE}/chat/completions"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            }

        body = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
        }
        if max_output_tokens:
            body["max_tokens"] = max_output_tokens
        return url, json.dumps(body).encode("utf-8"), headers

    @staticmethod
    def _extract_text(provider: str, parsed: Dict[str, Any]) -> str:
        """Extract generated text from a provider's JSON response."""
        if provider == "gemini":
            candidates = parsed.get("candidates", [])
            text = ""
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                for part in parts:
                    if "text" in part:
                        text += part["text"]
            return text

        choices = parsed.get("choices", [])
        if choices:
            message = choices[0].get("message", {})
            return message.get("content", "") or ""
        return ""

    def _call_provider(
        self,
        provider: str,
        model: str,
        api_key: str,
        prompt: str,
        temperature: float,
        max_output_tokens: Optional[int],
    ) -> Dict[str, Any]:
        """Call a single provider with retry logic."""
        url, data, headers = self._build_request(
            provider, model, api_key, prompt, temperature, max_output_tokens
        )
        last_error = None
        for attempt in range(MAX_RETRIES + 1):
            req = urllib.request.Request(url, data=data, headers=headers, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=AI_GENERATION_TIMEOUT) as resp:
                    raw = resp.read().decode("utf-8")

                self._circuit_breaker.record_success()
                try:
                    parsed = json.loads(raw)
                except json.JSONDecodeError as e:
                    logger.error(f"Could not parse AI response from {provider}: {e}")
                    return {
                        "text": "",
                        "provider": provider,
                        "model": model,
                        "via": "placeholder",
                        "error": f"Invalid JSON response: {e}",
                    }

                return {
                    "text": self._extract_text(provider, parsed),
                    "provider": provider,
                    "model": model,
                    "via": "real",
                }

            except urllib.error.HTTPError as e:
                self._circuit_breaker.record_failure()
                last_error = f"HTTP {e.code}: {e.reason}"
                logger.error(f"AI generation HTTP error ({provider}, attempt {attempt + 1}): {last_error}")
                try:
                    body_text = e.read().decode("utf-8", errors="replace")[:500]
                except Exception:
                    body_text = ""
                if e.code in (429, 503) and attempt < MAX_RETRIES:
                    time.sleep(RETRY_DELAY * (attempt + 1))
                    continue
                return {
                    "text": "",
                    "provider": provider,
                    "model": model,
                    "via": "placeholder",
                    "error": f"{last_error} {body_text}".strip(),
                }
            except Exception as e:
                self._circuit_breaker.record_failure()
                last_error = str(e)
                logger.error(f"AI generation error ({provider}, attempt {attempt + 1}): {e}")
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_DELAY * (attempt + 1))
                    continue
                return {
                    "text": "",
                    "provider": provider,
                    "model": model,
                    "via": "placeholder",
                    "error": last_error,
                }

        return {
            "text": "",
            "provider": provider,
            "model": model,
            "via": "placeholder",
            "error": last_error or "Unknown error",
        }

    def generate_text(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_output_tokens: Optional[int] = None,
        fallback_providers: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Generate text with caching, retries, circuit breaker, and optional fallback."""
        if not self.is_available():
            return {
                "text": "",
                "provider": self.provider,
                "model": self.model,
                "via": "placeholder",
                "error": "AI provider not available",
            }

        if not self._circuit_breaker.can_attempt():
            logger.warning("Circuit breaker open - skipping AI call, using placeholder")
            return {
                "text": "",
                "provider": self.provider,
                "model": self.model,
                "via": "placeholder",
                "error": "Circuit breaker open",
            }

        if self.use_cache:
            cache_key = _response_cache.make_key(
                self.provider, self.model, prompt, temperature, max_output_tokens
            )
            cached = _response_cache.get(cache_key)
            if cached is not None:
                return cached
        else:
            cache_key = None

        result = self._call_provider(
            self.provider, self.model, self._api_key, prompt, temperature, max_output_tokens
        )

        if result.get("via") == "real" and cache_key:
            _response_cache.set(cache_key, result)
            return result

        # Try configured fallback providers if primary failed
        if fallback_providers:
            for fb_provider in fallback_providers:
                if fb_provider == self.provider:
                    continue
                fb_key = self._get_api_key(fb_provider)
                if not _is_real_key(fb_key):
                    continue
                fb_model = self._default_model(fb_provider)
                logger.info(f"Falling back from {self.provider} to {fb_provider}/{fb_model}")
                fb_result = self._call_provider(
                    fb_provider, fb_model, fb_key, prompt, temperature, max_output_tokens
                )
                if fb_result.get("via") == "real":
                    fb_result["fallback_from"] = self.provider
                    if cache_key:
                        _response_cache.set(cache_key, fb_result)
                    return fb_result

        return result
