from dataclasses import dataclass

@dataclass
class CombatResult:
    player_damage_dealt: int
    enemy_damage_dealt: int
    player_alive: bool
    enemy_alive: bool
    is_critical: bool = False
    is_dodge: bool = False