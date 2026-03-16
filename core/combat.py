import random
from dataclasses import dataclass
from typing import Optional
from .player import Player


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
        base_gold = random.randint(5, 15) * player_level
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


@dataclass
class CombatResult:
    player_damage_dealt: int
    enemy_damage_dealt: int
    player_alive: bool
    enemy_alive: bool
    is_critical: bool = False
    is_dodge: bool = False


class CombatSystem:

    CRIT_CHANCE = 0.15
    DODGE_CHANCE = 0.10

    @staticmethod
    def player_attack(player: Player, enemy: Enemy) -> CombatResult:
        is_crit = random.random() < CombatSystem.CRIT_CHANCE
        raw_damage = player.attack * (2 if is_crit else 1)
        raw_damage += random.randint(-2, 4)           # variação leve

        player_dmg = enemy.take_damage(raw_damage)

        return CombatResult(
            player_damage_dealt=player_dmg,
            enemy_damage_dealt=0,
            player_alive=player.is_alive,
            enemy_alive=enemy.is_alive,
            is_critical=is_crit
        )

    @staticmethod
    def enemy_attack(player: Player, enemy: Enemy) -> CombatResult:
        is_dodge = random.random() < CombatSystem.DODGE_CHANCE
        if is_dodge:
            return CombatResult(
                player_damage_dealt=0,
                enemy_damage_dealt=0,
                player_alive=True,
                enemy_alive=True,
                is_dodge=True
            )

        raw_damage = enemy.attack + random.randint(-2, 3)
        enemy_dmg = player.take_damage(raw_damage)

        return CombatResult(
            player_damage_dealt=0,
            enemy_damage_dealt=enemy_dmg,
            player_alive=player.is_alive,
            enemy_alive=True
        )

    @staticmethod
    def full_turn(player: Player, enemy: Enemy) -> tuple[CombatResult, CombatResult]:
        """Executa um turno completo: jogador ataca, depois inimigo (se vivo)."""
        player_action = CombatSystem.player_attack(player, enemy)

        if enemy.is_alive:
            enemy_action = CombatSystem.enemy_attack(player, enemy)
        else:
            enemy_action = CombatResult(0, 0, player.is_alive, False)

        return player_action, enemy_action

    @staticmethod
    def resolve_victory(player: Player, enemy: Enemy) -> dict:
        """Processa recompensas após vitória. Retorna dict com resultados."""
        leveled_up = player.gain_xp(enemy.xp_reward)
        player.gold += enemy.gold_reward

        return {
            "xp_gained": enemy.xp_reward,
            "gold_gained": enemy.gold_reward,
            "leveled_up": leveled_up,
            "new_level": player.level if leveled_up else None
        }
