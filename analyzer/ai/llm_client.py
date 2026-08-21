import os
import json
import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class BaseLLMClient(ABC):
    @abstractmethod
    def generate(self, prompt: str, system_prompt: str = "", temperature: float = 0.7) -> str:
        pass

    @abstractmethod
    def generate_json(self, prompt: str, system_prompt: str = "", temperature: float = 0.5) -> dict:
        pass


class GeminiClient(BaseLLMClient):
    def __init__(self):
        import google.generativeai as genai
        api_key = os.environ.get('GEMINI_API_KEY', '')
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(
            model_name='gemini-1.5-flash',
            generation_config=genai.GenerationConfig(
                temperature=0.7,
                top_p=0.9,
                top_k=40,
                max_output_tokens=4096,
            ),
        )

    def generate(self, prompt: str, system_prompt: str = "", temperature: float = 0.7) -> str:
        try:
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            response = self.model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            raise

    def generate_json(self, prompt: str, system_prompt: str = "", temperature: float = 0.5) -> dict:
        json_system = (
            "You must respond with valid JSON only. No markdown, no explanation, "
            "no code fences. Just the raw JSON object.\n\n"
        )
        json_system += system_prompt if system_prompt else ""
        response_text = self.generate(prompt, json_system, temperature)
        response_text = response_text.strip()
        if response_text.startswith('```'):
            lines = response_text.split('\n')
            response_text = '\n'.join(lines[1:-1])
        return json.loads(response_text)


class OpenAIClient(BaseLLMClient):
    def __init__(self):
        from openai import OpenAI
        api_key = os.environ.get('OPENAI_API_KEY', '')
        self.client = OpenAI(api_key=api_key)
        self.model = os.environ.get('OPENAI_MODEL', 'gpt-4o-mini')

    def generate(self, prompt: str, system_prompt: str = "", temperature: float = 0.7) -> str:
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=4096,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI generation failed: {e}")
            raise

    def generate_json(self, prompt: str, system_prompt: str = "", temperature: float = 0.5) -> dict:
        json_system = (
            "You must respond with valid JSON only. No markdown, no explanation, "
            "no code fences. Just the raw JSON object.\n\n"
        )
        json_system += system_prompt if system_prompt else ""
        response_text = self.generate(prompt, json_system, temperature)
        response_text = response_text.strip()
        if response_text.startswith('```'):
            lines = response_text.split('\n')
            response_text = '\n'.join(lines[1:-1])
        return json.loads(response_text)


class FallbackClient(BaseLLMClient):
    def __init__(self):
        self._available = False

    def generate(self, prompt: str, system_prompt: str = "", temperature: float = 0.7) -> str:
        raise ConnectionError("No LLM API key configured. Set GEMINI_API_KEY or OPENAI_API_KEY.")

    def generate_json(self, prompt: str, system_prompt: str = "", temperature: float = 0.5) -> dict:
        raise ConnectionError("No LLM API key configured. Set GEMINI_API_KEY or OPENAI_API_KEY.")


_llm_client = None


def get_llm_client() -> BaseLLMClient:
    global _llm_client
    if _llm_client is not None:
        return _llm_client

    gemini_key = os.environ.get('GEMINI_API_KEY', '')
    openai_key = os.environ.get('OPENAI_API_KEY', '')

    if gemini_key:
        try:
            _llm_client = GeminiClient()
            logger.info("Using Gemini as LLM provider")
            return _llm_client
        except Exception as e:
            logger.warning(f"Failed to initialize Gemini: {e}")

    if openai_key:
        try:
            _llm_client = OpenAIClient()
            logger.info("Using OpenAI as LLM provider")
            return _llm_client
        except Exception as e:
            logger.warning(f"Failed to initialize OpenAI: {e}")

    _llm_client = FallbackClient()
    logger.warning("No LLM API key found. AI recommendations will use rule-based fallback.")
    return _llm_client


def is_llm_available() -> bool:
    client = get_llm_client()
    return not isinstance(client, FallbackClient)
