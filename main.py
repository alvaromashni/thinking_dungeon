"""
Sprint 2 — Game loop Pygame com UI gótica completa.
"""
import asyncio
import random
import sys
import pygame
from dotenv import load_dotenv

from core.player import Player
from core.item import Item
from core.combat import CombatSystem
from core.enemy import Enemy
from narrative.narrator import Narrator
from ui.renderer import Renderer
from ui.theme import FPS


load_dotenv()


class RoomHandler:
    """SRP: Handles room display and action logic.
    OCP: Room type dispatch uses a dict — add new room types without modifying existing code.
    """

    TITLE_MAP = {
        "combat":   "PERIGO",
        "treasure": "TESOURO",
        "npc":      "ENCONTRO",
        "trap":     "ARMADILHA",
        "rest":     "DESCANSO",
    }

    def show(self, room: dict, renderer: Renderer) -> None:
        narration = room.get("narration", "...")
        room_type = room.get("room_type", "rest")
        renderer.text_box.set_text(narration, title=self.TITLE_MAP.get(room_type, "SALA"))
        renderer.state = "narration"
        choices = room.get("choices", ["Continuar"])
        if room_type == "treasure" and room.get("item"):
            item_name = room["item"].get("name", "Item")
            choices = [f"Pegar {item_name}"] + [c for c in choices if "pegar" not in c.lower()]
        renderer.choices_panel.set_choices(choices)

    def handle_action(self, room: dict, player: Player, renderer: Renderer, narrator: Narrator) -> None:
        room_type = room.get("room_type", "rest")
        handler = {
            "combat":   self._handle_combat,
            "treasure": self._handle_treasure,
            "trap":     self._handle_trap,
            "rest":     self._handle_rest,
        }.get(room_type, self._handle_default)
        handler(room, player, renderer, narrator)

    def _handle_combat(self, room: dict, player: Player, renderer: Renderer, narrator: Narrator) -> None:
        if room.get("enemy"):
            enemy = Enemy.from_dict(room["enemy"], player.level)
            renderer.combat_screen.start(enemy)
            renderer.state = "combat"
        else:
            self._advance(player, renderer, narrator)

    def _handle_treasure(self, room: dict, player: Player, renderer: Renderer, narrator: Narrator) -> None:
        if room.get("item"):
            i = room["item"]
            item = Item(i.get("name", "Item"), i.get("type", "misc"),
                        i.get("value", 5), i.get("description", ""))
            if item.type in ("weapon", "armor"):
                old = player.equip(item)
                if old:
                    player.add_item(old)
            else:
                player.add_item(item)
            narrator.record_player_action(f"Pegou {item.name}")
        self._advance(player, renderer, narrator)

    def _handle_trap(self, _room: dict, player: Player, renderer: Renderer, narrator: Narrator) -> None:
        dmg = random.randint(5, 12) * player.floor
        player.take_damage(dmg)
        narrator.record_player_action("Caiu em uma armadilha")
        self._advance(player, renderer, narrator)

    def _handle_rest(self, _room: dict, player: Player, renderer: Renderer, narrator: Narrator) -> None:
        player.heal(int(player.max_hp * 0.3))
        narrator.record_player_action("Descansou")
        self._advance(player, renderer, narrator)

    def _handle_default(self, _room: dict, player: Player, renderer: Renderer, narrator: Narrator) -> None:
        self._advance(player, renderer, narrator)

    @staticmethod
    def _advance(player: Player, renderer: Renderer, narrator: Narrator) -> None:
        if len(narrator.history) % 5 == 0 and len(narrator.history) > 0:
            player.floor += 1
        renderer.state = "loading"


class CombatHandler:
    """SRP: Handles all in-combat player actions."""

    def do_attack(self, player: Player, renderer: Renderer, narrator: Narrator) -> None:
        cs = renderer.combat_screen
        enemy = cs.enemy
        if not enemy or not enemy.is_alive:
            return
        p_res, e_res = CombatSystem.full_turn(player, enemy)
        log = []
        if p_res.is_critical:
            log.append(f"GOLPE CRITICO! Voce causou {p_res.player_damage_dealt} de dano em {enemy.name}!")
        else:
            log.append(f"Voce ataca {enemy.name} causando {p_res.player_damage_dealt} de dano.")
        if not enemy.is_alive:
            log.append(f"{enemy.name} foi derrotado!")
            cs.show_log(log, shake_target="enemy")
            cs.state = "victory"
            return
        if e_res.is_dodge:
            log.append("Voce esquivou do ataque!")
        elif e_res.enemy_damage_dealt > 0:
            log.append(f"{enemy.name} contra-ataca! Voce sofre {e_res.enemy_damage_dealt} de dano.")
        if not player.is_alive:
            log.append("Voce foi derrotado...")
            cs.show_log(log, shake_target="player", flash_color=(160, 28, 28))
            cs.state = "defeat"
            return
        cs.show_log(log, shake_target="enemy")

    def do_use_potion(self, player: Player, renderer: Renderer) -> None:
        cs = renderer.combat_screen
        healed = player.use_potion()
        if healed:
            cs.show_log([f"Voce usou uma pocao e recuperou {healed} HP!"],
                        shake_target="none", flash_color=(80, 160, 80))
        else:
            cs.show_log(["Voce nao tem pocoes no inventario."],
                        shake_target="none", flash_color=(60, 52, 70))

    def do_flee(self, player: Player, renderer: Renderer, narrator: Narrator) -> None:
        cs = renderer.combat_screen
        if random.random() < 0.4:
            narrator.record_player_action(f"Fugiu de {cs.enemy.name}")
            cs.show_log(["Voce conseguiu fugir!"], shake_target="none")
            cs.state = "victory"
        else:
            e_res = CombatSystem.enemy_attack(player, cs.enemy)
            if e_res.is_dodge:
                cs.show_log(["Fuga falhou! Mas voce esquivou do ataque."], shake_target="player")
            else:
                cs.show_log(
                    [f"Fuga falhou! {cs.enemy.name} te ataca causando {e_res.enemy_damage_dealt} de dano."],
                    shake_target="player"
                )

    def finish_victory(self, player: Player, renderer: Renderer) -> None:
        enemy = renderer.combat_screen.enemy
        rewards = CombatSystem.resolve_victory(player, enemy)
        msg = f"+{rewards['xp_gained']} XP  +{rewards['gold_gained']} ouro"
        if rewards["leveled_up"]:
            msg += f"  NIVEL {rewards['new_level']}!"
        renderer.text_box.set_text(msg, title="RECOMPENSAS")
        renderer.state = "narration"
        renderer.choices_panel.set_choices(["Avancar"])


class GameLoop:
    """SRP: Orchestrates the game loop, delegating to RoomHandler and CombatHandler.
    DIP: Depends on handler abstractions, not inline logic.
    """

    def __init__(self):
        self.renderer       = Renderer()
        self.narrator       = Narrator()
        self.player: Player | None = None
        self.room: dict | None     = None
        self.room_task             = None
        self.room_handler   = RoomHandler()
        self.combat_handler = CombatHandler()

    async def run(self) -> None:
        await self._run_menu()
        self._init_player()
        await self._run_game()

    async def _run_menu(self) -> None:
        while not self.renderer.menu_screen.is_done:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self._quit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self._quit()
                self.renderer.menu_screen.handle_key(event)
            self.renderer.draw_frame()
            await asyncio.sleep(0)

    def _init_player(self) -> None:
        self.player = Player(name=self.renderer.menu_screen.name.strip() or "Anônimo")
        self.renderer.state = "loading"
        self.room_task = asyncio.create_task(self._fetch_room())

    async def _fetch_room(self) -> dict:
        self.renderer.load_tokens = 0
        self.renderer.load_preview = ""
        self.renderer.load_error = ""

        def on_token(token: str):
            self.renderer.load_tokens += 1
            preview = (self.renderer.load_preview + token)
            self.renderer.load_preview = preview[-120:]

        return await self.narrator.generate_room(self.player, on_token=on_token)

    async def _run_game(self) -> None:
        while True:
            self._handle_events()
            self._check_room_loaded()
            if not self.player.is_alive:
                self.renderer.state = "gameover"
            self.renderer.draw_frame(player=self.player)
            await asyncio.sleep(0)

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()
            if event.type == pygame.KEYDOWN:
                self._handle_key(event)

    def _handle_key(self, event: pygame.event.Event) -> None:
        if event.key == pygame.K_ESCAPE:
            self._quit()
        dispatch = {
            "narration": self._handle_narration_key,
            "combat":    self._handle_combat_key,
            "gameover":  self._handle_gameover_key,
        }
        handler = dispatch.get(self.renderer.state)
        if handler:
            handler(event)

    def _handle_narration_key(self, event: pygame.event.Event) -> None:
        if event.key == pygame.K_SPACE and not self.renderer.text_box.is_done:
            self.renderer.text_box.skip()
        if self.renderer.text_box.is_done:
            idx = self.renderer.choices_panel.handle_key(event.key)
            if idx >= 0:
                if self.room:
                    choices = self.room.get("choices", [])
                    chosen = choices[idx] if idx < len(choices) else "Continuar"
                    self.narrator.record_player_action(chosen)
                    self.room_handler.handle_action(self.room, self.player, self.renderer, self.narrator)
                    self.room = None
                else:
                    # tela de recompensas pós-combate: fetch já está em andamento
                    self.renderer.state = "loading"

    def _handle_combat_key(self, event: pygame.event.Event) -> None:
        action = self.renderer.combat_screen.handle_key(event.key)
        combat_actions = {
            "attack": lambda: self.combat_handler.do_attack(self.player, self.renderer, self.narrator),
            "potion": lambda: self.combat_handler.do_use_potion(self.player, self.renderer),
            "flee":   lambda: self.combat_handler.do_flee(self.player, self.renderer, self.narrator),
        }
        if action in combat_actions:
            combat_actions[action]()
        elif action == "continue":
            self._handle_combat_continue()

    def _handle_combat_continue(self) -> None:
        cs_state = self.renderer.combat_screen.state
        if cs_state == "victory":
            self.combat_handler.finish_victory(self.player, self.renderer)
            self.room_task = asyncio.create_task(self._fetch_room())
        elif cs_state == "defeat":
            self.renderer.state = "gameover"

    def _handle_gameover_key(self, event: pygame.event.Event) -> None:
        if event.key == pygame.K_SPACE:
            self._quit()

    def _check_room_loaded(self) -> None:
        if self.renderer.state == "loading" and self.room_task and self.room_task.done():
            try:
                self.room = self.room_task.result()
                self.room_task = None
                self.renderer.load_error = ""
                self.room_handler.show(self.room, self.renderer)
            except Exception as e:
                print(f"Erro ao gerar sala: {e}")
                self.renderer.load_error = str(e)
                self.room_task = asyncio.create_task(self._fetch_room())

    @staticmethod
    def _quit() -> None:
        pygame.quit()
        sys.exit()


async def main():
    pygame.init()
    game = GameLoop()
    await game.run()


if __name__ == "__main__":
    asyncio.run(main())
