from dataclasses import dataclass


@dataclass
class Item:
    name: str
    type: str   # "weapon" | "armor" | "potion" | "misc"
    value: int = 0
    description: str = ""

    def __str__(self):
        return self.name
