import json
from typing import Any, Dict, List
from backend.app.agents.base_agent import BaseAgent
from backend.app.core.logging import logger


class TrendAgent(BaseAgent):
    """Agente Curador de Tendências responsável por ranquear e recomendar os melhores artigos."""

    def __init__(self):
        super().__init__(prompt_filename="trend.yaml")

    async def recommend_articles(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Recebe uma lista de artigos e retorna o ranking dos melhores com justificativa da IA."""
        if not articles:
            return []

        simplified_articles = [
            {
                "id": a.get("id"),
                "title": a.get("title"),
                "category": a.get("category", "Tech"),
                "summary": a.get("summary", "")[:300]
            }
            for a in articles[:15]
        ]

        prompt_vars = {
            "articles_json": json.dumps(simplified_articles, ensure_ascii=False)
        }

        try:
            res = await self.generate_response(user_prompt_vars=prompt_vars, json_output=True)
            recs = res.get("recommendations", [])
            
            # Garante formato consistente mesmo com fallback
            if not recs and articles:
                return self._get_mock_fallback_recommendations(articles)
            return recs
        except Exception as e:
            logger.warning("TrendAgent recommendation fallback triggered", error=str(e))
            return self._get_mock_fallback_recommendations(articles)

    def _get_mock_fallback_recommendations(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Fallback seguro com ranqueamento simulado."""
        recs = []
        for idx, art in enumerate(articles[:5]):
            score = 95 - (idx * 5)
            recs.append({
                "article_id": art.get("id"),
                "score": max(70, score),
                "reasoning": f"Artigo sobre '{art.get('title')}' possui alta relevância para discussões de Engenharia de Dados.",
                "suggested_angle": "Análise Crítica/Opinião" if idx % 2 == 0 else "Técnico Prático"
            })
        return recs

    def _get_mock_fallback(self, user_prompt_vars: Dict[str, Any]) -> Dict[str, Any]:
        return {"recommendations": []}
