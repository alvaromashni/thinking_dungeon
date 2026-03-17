from dataclasses import dataclass
from random import randint

@dataclass
class Enemy:
    name: str
    hp: int
    max_hp: int
    attack: int
    defense: int
    xp_reward: int
    gold_reward: int = 0
    description: str = ""

    @property
    def is_alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, raw_damage: int) -> int:
        damage = max(1, raw_damage - self.defense)
        self.hp = max(0, self.hp - damage)
        return damage

    @classmethod
    def from_dict(cls, data: dict, player_level: int) -> "Enemy":
        """Cria inimigo a partir do JSON da IA, escalando pelo nível do jogador."""
        base_gold = randint(5, 15) * player_level
        return cls(
            name=data.get("name", "Criatura Desconhecida"),
            hp=data.get("hp", 30 + player_level * 10),
            max_hp=data.get("hp", 30 + player_level * 10),
            attack=data.get("attack", 8 + player_level * 2),
            defense=data.get("defense", 2 + player_level),
            xp_reward=data.get("xp_reward", 20 + player_level * 10),
            gold_reward=base_gold,
            description=data.get("description", "")
        )