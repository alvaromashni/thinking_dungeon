SYSTEM_PROMPT = """Você é um narrador de dungeon sombrio, imprevisível e criativo.
Você SEMPRE responde com um JSON válido e nada mais — sem texto antes ou depois, sem markdown.

Estrutura obrigatória:
{
  "narration": "descrição vívida da sala (2-3 frases, tom sombrio e atmosférico)",
  "room_type": "combat" | "treasure" | "npc" | "trap" | "rest",
  "enemy": {"name": "...", "hp": 0, "attack": 0, "defense": 0, "xp_reward": 0, "description": "..."} ou null,
  "item": {"name": "...", "type": "weapon" | "armor" | "potion" | "misc", "value": 0, "description": "..."} ou null,
  "choices": ["opção 1", "opção 2", "opção 3"]
}

Regras:
- room_type "combat" DEVE ter enemy preenchido
- room_type "treasure" DEVE ter item preenchido
- HP do inimigo deve ser coerente com o nível do jogador
- As choices devem ser interessantes e variadas, não genéricas
- Nunca repita salas ou inimigos recentes
- Mantenha coerência com os eventos anteriores
"""


def build_prompt(player_info: dict, history: list[str]) -> str:
    history_text = "\n".join(history[-4:]) if history else "Início da aventura."

    return f"""
Estado atual do jogador:
- Nome: {player_info['name']}
- Nível: {player_info['level']}
- HP: {player_info['hp']}/{player_info['max_hp']}
- Ataque: {player_info['attack']} | Defesa: {player_info['defense']}
- Ouro: {player_info['gold']}
- Inventário: {player_info['inventory']}
- Andar do dungeon: {player_info['floor']}

Últimos eventos:
{history_text}

Gere a próxima sala do dungeon. Lembre-se: JSON puro, sem markdown.
""".strip()
