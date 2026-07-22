import time
import json
import yaml
from pathlib import Path
from typing import Any, Dict, Optional
from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential
from backend.app.core.config import settings
from backend.app.core.logging import logger


class BaseAgent:
    """Classe Abstrata Base para todos os Agentes de IA baseados no Gemini."""

    def __init__(self, prompt_filename: str, model_name: Optional[str] = None):
        self.model_name = model_name or settings.GEMINI_MODEL
        self.prompt_config = self._load_prompt_yaml(prompt_filename)
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY) if settings.GEMINI_API_KEY else None

    def _load_prompt_yaml(self, filename: str) -> Dict[str, Any]:
        """Carrega template de prompt do arquivo YAML."""
        prompts_dir = Path(__file__).parent.parent / "prompts"
        filepath = prompts_dir / filename
        if not filepath.exists():
            logger.error("Prompt file not found", path=str(filepath))
            raise FileNotFoundError(f"Arquivo de prompt {filename} não encontrado em {prompts_dir}")
        with open(filepath, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    async def generate_response(self, user_prompt_vars: Dict[str, Any], json_output: bool = True) -> Dict[str, Any]:
        """Executa a chamada à Gemini API com suporte a retentativas em limite de cota."""
        start_time = time.time()

        system_instruction = self.prompt_config.get("system_instruction", "")
        template = self.prompt_config.get("user_prompt_template", "")
        user_prompt = template.format(**user_prompt_vars)

        if not self.client:
            logger.warning("GEMINI_API_KEY não configurada. Retornando resposta mock em desenvolvimento.")
            return self._get_mock_fallback(user_prompt_vars)

        try:
            config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.3,
                response_mime_type="application/json" if json_output else "text/plain"
            )

            # Tenta gerar com o modelo configurado
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=user_prompt,
                    config=config
                )
            except Exception as api_err:
                # Fallback para gemini-1.5-flash se gemini-2.0-flash retornar limite de cota 429
                if "429" in str(api_err) or "RESOURCE_EXHAUSTED" in str(api_err):
                    logger.warning("Gemini 2.0 Rate Limit atingido. Tentando fallback para gemini-1.5-flash...", error=str(api_err))
                    response = self.client.models.generate_content(
                        model="gemini-1.5-flash",
                        contents=user_prompt,
                        config=config
                    )
                else:
                    raise api_err

            elapsed_time_ms = int((time.time() - start_time) * 1000)
            logger.info("Gemini API call successful", agent=self.__class__.__name__, elapsed_ms=elapsed_time_ms)

            content = response.text.strip()
            if json_output:
                if content.startswith("```"):
                    content = content.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
                return json.loads(content)
            return {"content": content}

        except Exception as e:
            logger.error("Error during Gemini API generation, using fallback evaluation", agent=self.__class__.__name__, error=str(e))
            return self._get_mock_fallback(user_prompt_vars)

    def _get_mock_fallback(self, user_prompt_vars: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback seguro para testes e execução local sem API key configurada."""
        title = user_prompt_vars.get("title", "Título Genérico")
        return {
            "is_relevant": True,
            "category": "Data Engineering",
            "summary": f"Resumo simulado para a notícia: '{title}'. Relevante para engenharia de dados.",
            "reasoning": "Simulação sem API Key da Gemini."
        }
