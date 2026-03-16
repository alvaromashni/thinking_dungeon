"""
Sprint 2 — Game loop Pygame com UI gótica completa.
"""
import asyncio
import sys
import pygame
from dotenv import load_dotenv

from core.player import Player, Item
from core.combat import CombatSystem, Enemy
from narrative.narrator import Narrator
from ui.renderer import Renderer
from ui.theme import FPS


load_dotenv()


async def generate_room_async(narrator, player):
    return await narrator.generate_room(player)


async def main():
    pygame.init()

    renderer = Renderer()
    narrator = Narrator()
    player   = None

    # ── MENU ────────────────────────────────────────────────────────────────
    while not renderer.menu_screen.is_done:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit()
            renderer.menu_screen.handle_key(event)
        renderer.draw_frame()

    player = Player(name=renderer.menu_screen.name.strip() or "Anônimo")
    renderer.state = "loading"

    room      = None
    room_task = asyncio.create_task(generate_room_async(narrator, player))

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()

                if renderer.state == "narration":
                    if event.key == pygame.K_SPACE:
                        if not renderer.text_box.is_done:
                            renderer.text_box.skip()
                    if renderer.text_box.is_done:
                        idx = renderer.choices_panel.handle_key(event.key)
                        if idx >= 0 and room:
                            choices = room.get("choices", [])
                            chosen  = choices[idx] if idx < len(choices) else "Continuar"
                            narrator.record_player_action(chosen)
                            _handle_room_action(room, player, renderer, narrator)
                            room = None

                elif renderer.state == "combat":
                    action = renderer.combat_screen.handle_key(event.key)
                    if action == "attack":
                        _do_combat_turn(player, renderer, narrator)
                    elif action == "potion":
                        _do_use_potion(player, renderer)
                    elif action == "flee":
                        _do_flee(player, renderer, narrator)
                    elif action == "continue":
                        if renderer.combat_screen.state == "victory":
                            _finish_victory(player, renderer)
                            room_task = asyncio.create_task(
                                generate_room_async(narrator, player))
                        elif renderer.combat_screen.state == "defeat":
                            renderer.state = "gameover"

                elif renderer.state == "gameover":
                    if event.key == pygame.K_SPACE:
                        pygame.quit(); sys.exit()

        if renderer.state == "loading" and room_task and room_task.done():
            try:
                room = room_task.result()
                room_task = None
                _show_room(room, player, renderer)
            except Exception as e:
                print(f"Erro ao gerar sala: {e}")
                room_task = asyncio.create_task(generate_room_async(narrator, player))

        if not player.is_alive:
            renderer.state = "gameover"

        renderer.draw_frame(player=player)
        await asyncio.sleep(0)


def _show_room(room, player, renderer):
    narration = room.get("narration", "...")
    room_type = room.get("room_type", "rest")
    title_map = {
        "combat":   "PERIGO",
        "treasure": "TESOURO",
        "npc":      "ENCONTRO",
        "trap":     "ARMADILHA",
        "rest":     "DESCANSO",
    }
    renderer.text_box.set_text(narration, title=title_map.get(room_type, "SALA"))
    renderer.state = "narration"
    choices = room.get("choices", ["Continuar"])
    if room_type == "treasure" and room.get("item"):
        item_name = room["item"].get("name", "Item")
        choices = [f"Pegar {item_name}"] + [c for c in choices if "pegar" not in c.lower()]
    renderer.choices_panel.set_choices(choices)


def _handle_room_action(room, player, renderer, narrator):
    room_type = room.get("room_type", "rest")
    if room_type == "combat" and room.get("enemy"):
        enemy = Enemy.from_dict(room["enemy"], player.level)
        renderer.combat_screen.start(enemy)
        renderer.state = "combat"
    elif room_type == "treasure" and room.get("item"):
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
        _next_room(player, renderer, narrator)
    elif room_type == "trap":
        import random
        dmg = random.randint(5, 12) * player.floor
        player.take_damage(dmg)
        narrator.record_player_action("Caiu em uma armadilha")
        _next_room(player, renderer, narrator)
    elif room_type == "rest":
        player.heal(int(player.max_hp * 0.3))
        narrator.record_player_action("Descansou")
        _next_room(player, renderer, narrator)
    else:
        _next_room(player, renderer, narrator)


def _next_room(player, renderer, narrator):
    if len(narrator.history) % 5 == 0 and len(narrator.history) > 0:
        player.floor += 1
    renderer.state = "loading"


def _do_combat_turn(player, renderer, narrator):
    cs    = renderer.combat_screen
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


def _do_use_potion(player, renderer):
    cs = renderer.combat_screen
    healed = player.use_potion()
    if healed:
        cs.show_log([f"Voce usou uma pocao e recuperou {healed} HP!"],
                    shake_target="none", flash_color=(80, 160, 80))
    else:
        cs.show_log(["Voce nao tem pocoes no inventario."],
                    shake_target="none", flash_color=(60, 52, 70))


def _do_flee(player, renderer, narrator):
    import random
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
            cs.show_log([f"Fuga falhou! {cs.enemy.name} te ataca causando {e_res.enemy_damage_dealt} de dano."],
                        shake_target="player")


def _finish_victory(player, renderer):
    enemy   = renderer.combat_screen.enemy
    rewards = CombatSystem.resolve_victory(player, enemy)
    msg = f"+{rewards['xp_gained']} XP  +{rewards['gold_gained']} ouro"
    if rewards["leveled_up"]:
        msg += f"  NIVEL {rewards['new_level']}!"
    renderer.text_box.set_text(msg, title="RECOMPENSAS")
    renderer.state = "narration"
    renderer.choices_panel.set_choices(["Avancar"])


if __name__ == "__main__":
    asyncio.run(main())
