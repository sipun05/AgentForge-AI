import os
import requests
from backend.config import settings

class LLMRouter:
    """Multi-LLM Router supporting open-source models (Ollama, Groq) and commercial APIs.
    
    Priority order:
      1. Ollama (local, completely free — Llama 3.1, Mistral, Phi-3)
      2. Groq  (cloud, free tier — ultra-fast Llama 3.1 / Mixtral inference)
      3. Claude / GPT-4o / Gemini (commercial fallback if keys present)
    """

    OLLAMA_BASE = "http://localhost:11434"

    # Groq model map (free tier supports these)
    GROQ_MODELS = {
        "llama3":   "llama-3.1-8b-instant",
        "mixtral":  "mixtral-8x7b-32768",
        "gemma2":   "gemma2-9b-it",
    }

    # Ollama model map
    OLLAMA_MODELS = {
        "llama3":   "llama3.1:8b",
        "mistral":  "mistral:7b",
        "phi3":     "phi3:mini",
        "gemma2":   "gemma2:9b",
    }

    def _ollama_available(self) -> bool:
        """Ping local Ollama server."""
        try:
            r = requests.get(f"{self.OLLAMA_BASE}/api/tags", timeout=2)
            return r.status_code == 200
        except Exception:
            return False

    def _get_ollama_models(self) -> list:
        """Return list of locally installed Ollama model names."""
        try:
            r = requests.get(f"{self.OLLAMA_BASE}/api/tags", timeout=2)
            if r.status_code == 200:
                return [m["name"] for m in r.json().get("models", [])]
        except Exception:
            pass
        return []

    def get_llm(self, agent_name: str, llm_provider: str = None) -> str:
        """Resolve the best available LLM for an agent.

        Returns a litellm-compatible model string or None (triggers mock pipeline).
        """
        provider = (llm_provider or settings.DEFAULT_LLM or "ollama").lower()
        print(f"[LLM ROUTER] Resolving provider '{provider}' for agent '{agent_name}'")

        # ------------------------------------------------------------------
        # 1. Ollama (local, free)
        # ------------------------------------------------------------------
        if provider in ("ollama", "llama3", "mistral", "phi3", "gemma2"):
            if self._ollama_available():
                installed = self._get_ollama_models()
                # Try the requested model first
                desired = self.OLLAMA_MODELS.get(provider, "llama3.1:8b")
                for m in installed:
                    if desired.split(":")[0] in m:
                        model_str = f"ollama/{m}"
                        print(f"[LLM ROUTER] -> Ollama local model: {model_str}")
                        return model_str
                # Fall back to any installed model
                if installed:
                    model_str = f"ollama/{installed[0]}"
                    print(f"[LLM ROUTER] -> Ollama fallback model: {model_str}")
                    return model_str
                print("[LLM ROUTER] Ollama running but no models installed. Pull one with: ollama pull llama3.1:8b")
            else:
                print("[LLM ROUTER] Ollama server not detected at localhost:11434")

        # ------------------------------------------------------------------
        # 2. Groq (cloud, free tier — no credit card required)
        # ------------------------------------------------------------------
        if provider == "groq" or (provider in ("ollama",) and settings.GROQ_API_KEY):
            if settings.GROQ_API_KEY:
                os.environ["GROQ_API_KEY"] = settings.GROQ_API_KEY
                model = self.GROQ_MODELS.get("llama3", "llama-3.1-8b-instant")
                model_str = f"groq/{model}"
                print(f"[LLM ROUTER] -> Groq cloud model: {model_str}")
                return model_str
            else:
                print("[LLM ROUTER] Groq API key not set. Get a free key at console.groq.com")

        # ------------------------------------------------------------------
        # 3. Commercial fallbacks (if user has keys)
        # ------------------------------------------------------------------
        if provider == "claude" and settings.ANTHROPIC_API_KEY:
            os.environ["ANTHROPIC_API_KEY"] = settings.ANTHROPIC_API_KEY
            return "anthropic/claude-3-5-sonnet-20241022"

        if provider == "gpt4" and settings.OPENAI_API_KEY:
            os.environ["OPENAI_API_KEY"] = settings.OPENAI_API_KEY
            return "openai/gpt-4o"

        if provider == "gemini" and settings.GOOGLE_API_KEY:
            os.environ["GEMINI_API_KEY"] = settings.GOOGLE_API_KEY
            return "gemini/gemini-1.5-pro"

        # ------------------------------------------------------------------
        # 4. Auto-detect: try any available key
        # ------------------------------------------------------------------
        if settings.GROQ_API_KEY:
            os.environ["GROQ_API_KEY"] = settings.GROQ_API_KEY
            return "groq/llama-3.1-8b-instant"
        if self._ollama_available():
            installed = self._get_ollama_models()
            if installed:
                return f"ollama/{installed[0]}"
        if settings.ANTHROPIC_API_KEY:
            return "anthropic/claude-3-5-sonnet-20241022"
        if settings.OPENAI_API_KEY:
            return "openai/gpt-4o"
        if settings.GOOGLE_API_KEY:
            return "gemini/gemini-1.5-pro"

        # None -> mock pipeline mode
        print("[LLM ROUTER] No LLM available. Running in simulation mode.")
        return None
