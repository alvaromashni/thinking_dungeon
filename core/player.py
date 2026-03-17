from dataclasses import dataclass, field
from typing import Optional
from .item import Item

@dataclass
class Player:
    name: str
    level: int = 1
    hp: int = 100
    max_hp: int = 100
    attack: int = 10
    defense: int = 5
    xp: int = 0
    xp_to_next: int = 100
    gold: int = 0
    floor: int = 1
    inventory: list[Item] = field(default_factory=list)
    equipped_weapon: Optional[Item] = None
    equipped_armor: Optional[Item] = None

    # --- XP e Level ---

    def gain_xp(self, amount: int) -> bool:
        """Retorna True se houve level up."""
        self.xp += amount
        if self.xp >= self.xp_to_next:
            self._level_up()
            return True
        return False

    def _level_up(self):
        self.level += 1
        self.xp -= self.xp_to_next
        self.xp_to_next = int(self.xp_to_next * 1.5)

        hp_gain = 15
        atk_gain = 3
        def_gain = 2

        self.max_hp += hp_gain
        self.hp = self.max_hp          # cura total ao subir de nível
        self.attack += atk_gain
        self.defense += def_gain

    # --- HP ---

    def take_damage(self, raw_damage: int) -> int:
        """Aplica defesa e retorna dano real sofrido."""
        damage = max(1, raw_damage - self.defense)
        self.hp = max(0, self.hp - damage)
        return damage

    def heal(self, amount: int) -> int:
        """Cura o player. Retorna quanto foi curado de fato."""
        old_hp = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old_hp

    @property
    def is_alive(self) -> bool:
        return self.hp > 0

    # --- Inventário ---

    def add_item(self, item: Item):
        self.inventory.append(item)

    def use_potion(self) -> Optional[int]:
        """Usa a primeira poção do inventário. Retorna HP curado ou None."""
        for item in self.inventory:
            if item.type == "potion":
                healed = self.heal(item.value)
                self.inventory.remove(item)
                return healed
        return None

    def equip(self, item: Item) -> Optional[Item]:
        """Equipa item. Retorna o item anterior (se havia) ou None."""
        if item.type == "weapon":
            old = self.equipped_weapon
            self.equipped_weapon = item
            bonus = item.value - (old.value if old else 0)
            self.attack += bonus
            return old
        elif item.type == "armor":
            old = self.equipped_armor
            self.equipped_armor = item
            bonus = item.value - (old.value if old else 0)
            self.defense += bonus
            return old
        return None

    def inventory_summary(self) -> str:
        if not self.inventory:
            return "vazio"
        return ", ".join(str(i) for i in self.inventory[:6])

    # --- Stats resumidos ---

    def stats_dict(self) -> dict:
        return {
            "name": self.name,
            "level": self.level,
            "hp": self.hp,
            "max_hp": self.max_hp,
            "attack": self.attack,
            "defense": self.defense,
            "xp": self.xp,
            "xp_to_next": self.xp_to_next,
            "gold": self.gold,
            "floor": self.floor
        }