import json
import re
from .llm.factory import create_llm_provider
from .prompts import SYSTEM_PROMPT, build_prompt


class Narrator:
    def __init__(self):
        self.llm = create_llm_provider()
        self.history: list[str] = []

    async def generate_room(self, player, on_token=None) -> dict:
        player_info = {
            "name": player.name,
            "level": player.level,
            "hp": player.hp,
            "max_hp": player.max_hp,
            "attack": player.attack,
            "defense": player.defense,
            "gold": player.gold,
            "floor": player.floor,
            "inventory": player.inventory_summary()
        }

        raw = await self.llm.generate(
            system=SYSTEM_PROMPT,
            prompt=build_prompt(player_info, self.history),
            on_token=on_token
        )

        room = self._parse_response(raw)
        self._record_event(room)
        return room

    def _parse_response(self, raw: str) -> dict:
        # Remove blocos markdown caso o modelo os inclua mesmo sendo instruído a não
        cleaned = re.sub(r"```(?:json)?|```", "", raw).strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            # Fallback: sala segura se o JSON vier quebrado
            return {
                "narration": "O corredor se dissolve em névoa densa. Algo está errado aqui...",
                "room_type": "rest",
                "enemy": None,
                "item": None,
                "choices": ["Avançar com cuidado", "Esperar e observar", "Voltar"]
            }

    def _record_event(self, room: dict):
        event = f"[{room['room_type'].upper()}] {room['narration'][:80]}..."
        self.history.append(event)
        if len(self.history) > 10:
            self.history.pop(0)

    def record_player_action(self, action: str):
        self.history.append(f"[JOGADOR] {action}")
