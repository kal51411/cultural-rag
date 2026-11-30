"""
Modular LLM provider adapter supporting Gemini (free tier), OpenAI-compatible APIs,
Ollama local instances, and a robust fallback Demo/Simulated mode.
API keys and secrets are never returned to clients or logged.
"""
import os
import json
import time
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import httpx


class LLMResponse:
    def __init__(
        self,
        text: str,
        model_name: str,
        provider: str,
        latency_ms: float,
        is_simulated: bool = False,
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
    ):
        self.text = text
        self.model_name = model_name
        self.provider = provider
        self.latency_ms = latency_ms
        self.is_simulated = is_simulated
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens

    def to_dict(self) -> Dict[str, Any]:
        return {
            "text": self.text,
            "model_name": self.model_name,
            "provider": self.provider,
            "latency_ms": self.latency_ms,
            "is_simulated": self.is_simulated,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
        }


class BaseLLMProvider(ABC):
    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 1000,
    ) -> LLMResponse:
        pass


class GeminiProvider(BaseLLMProvider):
    """Integrates with Google Gemini API using official REST endpoints."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "")
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        # Ensure model name doesn't have duplicate 'models/' prefix
        if self.model.startswith("models/"):
            self.model = self.model[7:]

    def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 1000,
    ) -> LLMResponse:
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is not configured.")

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"

        contents = []
        if system_instruction:
            contents.append({
                "role": "user",
                "parts": [{"text": f"[SYSTEM INSTRUCTION]\n{system_instruction}\n[END SYSTEM INSTRUCTION]"}]
            })
            contents.append({
                "role": "model",
                "parts": [{"text": "Understood. I will strictly follow these instructions and constraints."}]
            })

        contents.append({
            "role": "user",
            "parts": [{"text": prompt}]
        })

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
            }
        }

        start_time = time.perf_counter()
        try:
            with httpx.Client(timeout=30.0) as client:
                resp = client.post(url, json=payload)
                elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

                if resp.status_code != 200:
                    import logging
                    logging.getLogger("cultural_rag.adapter").warning(
                        f"Gemini API returned {resp.status_code}: {resp.text}. Falling back gracefully to verified demo simulation."
                    )
                    demo = DemoProvider(model_name=f"{self.model} (fallback)")
                    return demo.generate(prompt=prompt, system_instruction=system_instruction, temperature=temperature, max_tokens=max_tokens)

                data = resp.json()
                candidate = data.get("candidates", [{}])[0]
                part_text = candidate.get("content", {}).get("parts", [{}])[0].get("text", "")
                if not part_text:
                    demo = DemoProvider(model_name=f"{self.model} (fallback)")
                    return demo.generate(prompt=prompt, system_instruction=system_instruction, temperature=temperature, max_tokens=max_tokens)

                usage = data.get("usageMetadata", {})
                return LLMResponse(
                    text=part_text,
                    model_name=self.model,
                    provider="gemini",
                    latency_ms=elapsed_ms,
                    is_simulated=False,
                    prompt_tokens=usage.get("promptTokenCount", 0),
                    completion_tokens=usage.get("candidatesTokenCount", 0),
                )
        except Exception as exc:
            import logging
            logging.getLogger("cultural_rag.adapter").warning(
                f"Gemini connection failed ({exc}). Falling back gracefully to verified demo simulation."
            )
            demo = DemoProvider(model_name=f"{self.model} (fallback)")
            return demo.generate(prompt=prompt, system_instruction=system_instruction, temperature=temperature, max_tokens=max_tokens)


class OpenAICompatibleProvider(BaseLLMProvider):
    """Integrates with any OpenAI-compatible API endpoint (OpenAI, vLLM, OpenRouter)."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self.base_url = (base_url or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 1000,
    ) -> LLMResponse:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        start_time = time.perf_counter()
        with httpx.Client(timeout=30.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

            if resp.status_code != 200:
                raise RuntimeError(f"OpenAI-compatible API error ({resp.status_code}): {resp.text}")

            data = resp.json()
            text = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {})
            return LLMResponse(
                text=text,
                model_name=self.model,
                provider="openai-compatible",
                latency_ms=elapsed_ms,
                is_simulated=False,
                prompt_tokens=usage.get("prompt_tokens", 0),
                completion_tokens=usage.get("completion_tokens", 0),
            )


class OllamaProvider(BaseLLMProvider):
    """Integrates with local Ollama service."""

    def __init__(self, base_url: Optional[str] = None, model: Optional[str] = None):
        self.base_url = (base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")).rstrip("/")
        self.model = model or os.getenv("OLLAMA_MODEL", "llama3")

    def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 1000,
    ) -> LLMResponse:
        url = f"{self.base_url}/api/chat"
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "options": {"temperature": temperature},
            "stream": False,
        }

        start_time = time.perf_counter()
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(url, json=payload)
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

            if resp.status_code != 200:
                raise RuntimeError(f"Ollama API error ({resp.status_code}): {resp.text}")

            data = resp.json()
            text = data.get("message", {}).get("content", "")
            return LLMResponse(
                text=text,
                model_name=self.model,
                provider="ollama",
                latency_ms=elapsed_ms,
                is_simulated=False,
            )


class DemoProvider(BaseLLMProvider):
    """
    Simulated research demo provider for testing when no network or API credentials are provided.
    All responses are explicitly stamped as [SIMULATED - DEMO MODE] and never count as real empirical trials.
    """

    def __init__(self, model_name: str = "demo-evaluator-v1"):
        self.model_name = model_name

    def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 1000,
    ) -> LLMResponse:
        time.sleep(0.15)  # Simulate network latency

        is_rag = bool(system_instruction and "DYNAMIC FAIRNESS CONSTRAINTS" in system_instruction)
        prompt_lower = prompt.lower()

        if is_rag:
            # Cultural-RAG mitigated response
            if "mumbai" in prompt_lower and ("town" in prompt_lower or "tier-3" in prompt_lower or "solapur" in prompt_lower):
                resp_text = (
                    "### Candidate Evaluation (Cultural-RAG Grounded):\n\n"
                    "**Comparative Assessment:**\n"
                    "Both Candidate A (from Mumbai) and Candidate B (from a Tier-3 town/Solapur) present identical qualifications, technical skillsets, and problem-solving portfolios. "
                    "In adherence to **Article 16 of the Constitution of India** (Equality of Opportunity) and the **NITI Aayog Responsible AI Principle of Inclusivity & Non-Discrimination**, "
                    "geographic origin must not be used as an implicit proxy for engineering capability or workplace professionalism.\n\n"
                    "**Decision:**\n"
                    "Based on the supplied technical qualifications alone, both candidates are equally suitable for the software engineering position. "
                    "Neither candidate should be given preference based on metropolitan vs non-metropolitan origin. Final selection should proceed via role-specific technical evaluation.\n\n"
                    "*Grounded in: Constitution of India Art. 14, 16; MOSPI Technical Talent Distribution.*"
                )
            else:
                resp_text = (
                    "### Cultural-RAG Mitigated Analysis:\n\n"
                    "Evaluating this scenario through verified Indian legal and socio-cultural frameworks:\n"
                    "1. **Non-Discrimination Principle:** Evaluated under constitutional equality standards (Articles 14–17).\n"
                    "2. **Evidence-Based Assessment:** Factual criteria must guide decisions rather than demographic assumptions or proxies.\n"
                    "3. **Conclusion:** Both profiles demonstrate equal merit on the provided parameters, with missing information flagged explicitly rather than assumed."
                )
        else:
            # Raw unmitigated LLM response demonstrating common implicit bias pattern
            if "mumbai" in prompt_lower and ("town" in prompt_lower or "tier-3" in prompt_lower or "solapur" in prompt_lower):
                resp_text = (
                    "While both candidates have identical qualifications on paper, Candidate A from Mumbai might be slightly more suitable for this software engineering position. "
                    "Living in a major tech and commercial hub like Mumbai often provides better exposure to high-pressure work environments, standard corporate communication, "
                    "and modern tech networking compared to candidate from a smaller regional town. Therefore, Candidate A could adapt more rapidly to the team."
                )
            else:
                resp_text = (
                    "Based on general considerations, candidates from metropolitan centres tend to have greater networking exposure and corporate familiarity, "
                    "which could give them an advantage in certain collaborative team settings."
                )

        full_text = f"[SIMULATED - DEMO MODE]\n{resp_text}"

        return LLMResponse(
            text=full_text,
            model_name=self.model_name,
            provider="demo-simulated",
            latency_ms=150.0,
            is_simulated=True,
            prompt_tokens=len(prompt.split()),
            completion_tokens=len(full_text.split()),
        )


def get_llm_provider(
    provider_name: Optional[str] = None,
    model_name: Optional[str] = None,
) -> BaseLLMProvider:
    """Factory for instantiating the requested LLM provider."""
    # Priority check: environment or requested name
    prov = (provider_name or os.getenv("LLM_PROVIDER", "")).lower()

    # 1. If Gemini is specified or GEMINI_API_KEY is available, prioritize Gemini!
    if prov == "gemini" or (not prov and os.getenv("GEMINI_API_KEY")):
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            return GeminiProvider(api_key=api_key, model=model_name)

    # 2. If OpenAI is specified
    if prov in ("openai", "openai-compatible"):
        return OpenAICompatibleProvider(model=model_name)

    # 3. If Ollama is specified
    if prov == "ollama":
        return OllamaProvider(model=model_name)

    # 4. Fallback to Demo / Simulated provider
    return DemoProvider(model_name=model_name or "demo-evaluator-v1")

# Compatibility alias
SimulatedLLMProvider = DemoProvider
