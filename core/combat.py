import random
from dataclasses import dataclass
from typing import Optional
from .player import Player
from .enemy import Enemy
from .combat_result import CombatResult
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
