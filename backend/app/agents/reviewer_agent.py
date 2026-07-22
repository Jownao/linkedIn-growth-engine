from typing import Any, Dict
from backend.app.agents.base_agent import BaseAgent


class ReviewerAgent(BaseAgent):
    """Agente responsável por revisar e polir rascunhos de posts."""

    def __init__(self):
        super().__init__(prompt_filename="reviewer.yaml")

    async def review_post(self, hook: str, body: str, call_to_action: str) -> Dict[str, Any]:
        """Revisa e melhora a clareza e ritmo do post."""
        prompt_vars = {
            "hook": hook,
            "body": body,
            "call_to_action": call_to_action or ""
        }
        res = await self.generate_response(user_prompt_vars=prompt_vars, json_output=True)
        if not isinstance(res, dict) or "hook" not in res or not res.get("hook"):
            return self._get_mock_fallback(prompt_vars)
        return res

    def _get_mock_fallback(self, user_prompt_vars: Dict[str, Any]) -> Dict[str, Any]:
        hook = user_prompt_vars.get("hook", "")
        body = user_prompt_vars.get("body", "")
        cta = user_prompt_vars.get("call_to_action", "")
        return {
            "hook": hook,
            "body": body,
            "call_to_action": cta,
            "tags": ["#EngenhariaDeDados", "#Python", "#Tech", "#DataArchitecture"]
        }
