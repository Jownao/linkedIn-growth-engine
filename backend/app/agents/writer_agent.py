from typing import Any, Dict
from backend.app.agents.base_agent import BaseAgent


class WriterAgent(BaseAgent):
    """Agente responsável por escrever rascunhos de posts para o LinkedIn."""

    def __init__(self):
        super().__init__(prompt_filename="writer.yaml")

    async def write_post(self, title: str, summary: str, angle: str = "Técnico Prático") -> Dict[str, Any]:
        """Gera um rascunho de post estruturado via Gemini API."""
        prompt_vars = {
            "title": title,
            "summary": summary,
            "angle": angle
        }
        res = await self.generate_response(user_prompt_vars=prompt_vars, json_output=True)
        if not isinstance(res, dict):
            res = self._get_mock_fallback(prompt_vars)

        if "body" not in res or not res.get("body"):
            res["body"] = self._build_default_body(title, summary)
        if "hook" not in res or not res.get("hook"):
            res["hook"] = f"🔥 {title}: O que você precisa saber hoje na prática"
        if "call_to_action" not in res or not res.get("call_to_action"):
            res["call_to_action"] = "Como você aplica esse conceito no seu dia a dia? Deixe sua visão nos comentários! 👇"
        if "tags" not in res or not res.get("tags"):
            res["tags"] = ["#EngenhariaDeDados", "#Python", "#DataEngineering", "#Tech"]

        return res

    def _build_default_body(self, title: str, summary: str) -> str:
        clean = summary
        for prefix in ["Resumo:", "Por que publicar:", "Resumo simulado para a notícia:", "Relevante para engenharia de dados."]:
            clean = clean.replace(prefix, "")
        clean = clean.replace(title, "").replace(f"'{title}'", "").replace(f'"{title}"', "").strip("'\" \n\r\t•")
        
        main_insight = clean if len(clean) > 15 else "Implementação técnica focada em alta performance, resiliência e baixa latência."

        return (
            f"O avanço contínuo nas arquiteturas de software e engenharia exige escolhas inteligentes de tecnologia.\n\n"
            f"📌 PONTOS-CHAVE SOBRE {title.upper()}:\n\n"
            f"• {main_insight}\n"
            f"• Boas práticas de design e modularidade para escala em produção.\n"
            f"• Integração simplificada com o ecossistema moderno de desenvolvimento e cloud.\n\n"
            f"Adotar essa abordagem permite otimizar a velocidade de desenvolvimento e garantir robustez no produto."
        )

    def _get_mock_fallback(self, user_prompt_vars: Dict[str, Any]) -> Dict[str, Any]:
        title = user_prompt_vars.get("title", "Engenharia de Dados")
        summary = user_prompt_vars.get("summary", "Visão geral sobre arquiteturas modernas e alta performance.")
        return {
            "title": title,
            "hook": f"🚀 {title}: Por que este tópico é fundamental para o seu desenvolvimento?",
            "body": self._build_default_body(title, summary),
            "call_to_action": "E no seu time, como vocês lidam com esse desafio? Comente abaixo! 👇",
            "tags": ["#EngenhariaDeDados", "#Python", "#DataArchitecture", "#SoftwareEngineering"]
        }
