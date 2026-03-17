import pygame
import math
from .theme import *
from .draw_utils import draw_panel, draw_bar, draw_text, draw_divider, draw_corner_ornaments


class CombatScreen:
    """
    Tela de combate por turnos.
    Estados: 'menu' | 'log' | 'victory' | 'defeat'
    """
    SHAKE_FRAMES = 12

    # ── Ações disponíveis ────────────────────────────────────────────
    _ACTIONS = ["Atacar", "Usar Poção", "Fugir"]

    # ── Geometria dos painéis ────────────────────────────────────────
    _ENEMY_W, _ENEMY_H = 420, 108
    _PLAYER_W, _PLAYER_H = 270, 108
    _MENU_W, _MENU_H    = 340, 200
    _LOG_W,  _LOG_H     = 580, 148

    def __init__(self, fonts, screen_w, screen_h):
        self.fonts     = fonts
        self.sw        = screen_w
        self.sh        = screen_h
        self.state     = "menu"
        self.enemy     = None
        self.log       = []
        self._log_idx  = 0
        self._shake    = 0
        self._shake_target = "none"
        self._flash    = 0
        self._flash_color = BLOOD
        self._selected = 0
        self._anim_tick = 0

    def start(self, enemy):
        self.enemy     = enemy
        self.state     = "menu"
        self.log       = []
        self._shake    = 0
        self._selected = 0

    def show_log(self, entries: list[str], shake_target="enemy", flash_color=BLOOD):
        self.log           = entries
        self._log_idx      = 0
        self.state         = "log"
        self._shake        = self.SHAKE_FRAMES if shake_target != "none" else 0
        self._shake_target = shake_target
        self._flash        = 8
        self._flash_color  = flash_color

    def next_log(self) -> bool:
        """Avança no log de combate. Retorna True ao terminar."""
        self._log_idx += 1
        if self._log_idx >= len(self.log):
            self.state = "menu" if (self.enemy and self.enemy.is_alive) else "victory"
            return True
        return False

    def update(self):
        self._anim_tick += 1
        if self._shake > 0:
            self._shake -= 1
        if self._flash > 0:
            self._flash -= 1

    # ── Shake ────────────────────────────────────────────────────────
    def _shake_offset(self):
        if self._shake <= 0:
            return 0, 0
        amp = self._shake * 0.5
        return int(math.sin(self._shake * 1.7) * amp), int(math.cos(self._shake * 2.1) * amp)

    # ── Draw principal ───────────────────────────────────────────────
    def draw(self, surface, player):
        W, H = self.sw, self.sh
        ox, oy = self._shake_offset()

        # Fundo de combate
        bg = pygame.Surface((W, H))
        bg.fill(STONE_DARK)
        for gx in range(0, W, 40):
            pygame.draw.line(bg, STONE_MID, (gx, HUD_H), (gx, H), 1)
        for gy in range(HUD_H, H, 40):
            pygame.draw.line(bg, STONE_MID, (0, gy), (W, gy), 1)
        surface.blit(bg, (ox, oy))

        if self.enemy:
            self._draw_enemy_panel(surface, ox, oy)
        self._draw_player_panel(surface, player, ox, oy)

        # Flash de dano
        if self._flash > 0:
            fs = pygame.Surface((W, H), pygame.SRCALPHA)
            fs.fill((*self._flash_color, int(60 * self._flash / 8)))
            surface.blit(fs, (0, 0))

        # Conteúdo por estado
        if self.state == "menu":
            self._draw_menu(surface)
        elif self.state == "log":
            self._draw_log(surface)
        elif self.state == "victory":
            self._draw_overlay(surface, "VITÓRIA", AMBER_GLOW,
                               "[ Espaço ] para continuar", overlay_color=(0, 0, 0, 140))
        elif self.state == "defeat":
            self._draw_overlay(surface, "VOCÊ FOI DERROTADO", BLOOD,
                               "[ Espaço ] para continuar", overlay_color=(60, 0, 0, 160))

    # ── Painel do inimigo ────────────────────────────────────────────
    def _draw_enemy_panel(self, surface, ox, oy):
        W = self.sw
        ew, eh = self._ENEMY_W, self._ENEMY_H
        ex = W // 2 - ew // 2
        ey = HUD_H + PAD

        rx, ry = ex + ox, ey + oy
        draw_panel(surface, (rx, ry, ew, eh), border_color=BLOOD, bg_color=PANEL_BG)
        draw_corner_ornaments(surface, (rx, ry, ew, eh), color=BLOOD, size=10)

        cx = rx + ew // 2

        # Caveira animada
        pulse = abs(math.sin(self._anim_tick * 0.05))
        skull_color = tuple(int(c * (0.55 + 0.45 * pulse)) for c in BLOOD)
        draw_text(surface, "☠", self.fonts["hud"], skull_color, rx + PAD_S + 2, ry + PAD_S + 4)

        # Nome e HP do inimigo
        draw_text(surface, self.enemy.name.upper(),
                  self.fonts["title"], BLOOD, cx, ry + PAD_S + 2, align="center")

        bx = rx + PAD_L
        bw = ew - PAD_L * 2
        by = ry + 50
        draw_bar(surface, bx, by, bw, 14, self.enemy.hp, self.enemy.max_hp, BLOOD, BLOOD_DIM)
        draw_text(surface, f"{self.enemy.hp} / {self.enemy.max_hp}",
                  self.fonts["small"], BONE_DIM, cx, by + 18, align="center")

        # Descrição (se houver)
        if self.enemy.description:
            draw_text(surface, self.enemy.description,
                      self.fonts["small"], GREY, cx, ry + eh - 18, align="center")

    # ── Painel do jogador ────────────────────────────────────────────
    def _draw_player_panel(self, surface, player, ox, oy):
        pw, ph = self._PLAYER_W, self._PLAYER_H
        px = PAD
        py = HUD_H + PAD

        rx, ry = px + ox, py + oy
        draw_panel(surface, (rx, ry, pw, ph), border_color=AMBER_DIM, bg_color=PANEL_BG)

        draw_text(surface, player.name.upper(),
                  self.fonts["hud"], AMBER, rx + PAD, ry + PAD_S + 2)
        draw_text(surface, f"HP: {player.hp}/{player.max_hp}",
                  self.fonts["small"], BONE_DIM, rx + PAD, ry + 34)

        hp_ratio = player.hp / max(1, player.max_hp)
        hp_color = HP_HIGH if hp_ratio > 0.5 else (HP_MID if hp_ratio > 0.25 else HP_LOW)
        draw_bar(surface, rx + PAD, ry + 52, pw - PAD * 2, 12,
                 player.hp, player.max_hp, hp_color, HP_LOW)

        draw_text(surface, f"ATQ: {player.attack}   DEF: {player.defense}",
                  self.fonts["small"], GREY, rx + PAD, ry + 74)

    # ── Menu de ações ────────────────────────────────────────────────
    def _draw_menu(self, surface):
        W, H = self.sw, self.sh
        mw, mh = self._MENU_W, self._MENU_H
        mx = W // 2 - mw // 2
        my = H - mh - PAD

        draw_panel(surface, (mx, my, mw, mh), border_color=AMBER_DIM, bg_color=PANEL_BG)
        draw_corner_ornaments(surface, (mx, my, mw, mh), AMBER_DIM, 10)

        draw_text(surface, "AÇÃO",
                  self.fonts["hud"], AMBER_DIM, mx + mw // 2, my + PAD_S + 4, align="center")
        draw_divider(surface, mx + PAD, my + 34, mw - PAD * 2, AMBER_DIM)

        item_h   = 40
        item_gap = 6
        for i, action in enumerate(self._ACTIONS):
            iy  = my + 46 + i * (item_h + item_gap)
            sel = (i == self._selected)

            bg     = STONE_LIGHT if sel else STONE_MID
            border = AMBER       if sel else PANEL_EDGE
            pygame.draw.rect(surface, bg,     (mx + PAD_S, iy, mw - PAD_S * 2, item_h), border_radius=4)
            pygame.draw.rect(surface, border, (mx + PAD_S, iy, mw - PAD_S * 2, item_h), width=1, border_radius=4)

            prefix = "▶  " if sel else "    "
            color  = AMBER_GLOW if sel else BONE
            ty = iy + (item_h - self.fonts["body"].get_height()) // 2
            draw_text(surface, prefix + action, self.fonts["body"], color, mx + PAD, ty)

        draw_text(surface, "↑↓ navegar   Enter confirmar",
                  self.fonts["small"], GREY, mx + mw // 2, my + mh - PAD_S - 4, align="center")

    # ── Log de combate ───────────────────────────────────────────────
    def _draw_log(self, surface):
        W, H = self.sw, self.sh
        lw, lh = self._LOG_W, self._LOG_H
        lx = W // 2 - lw // 2
        ly = H - lh - PAD

        draw_panel(surface, (lx, ly, lw, lh), border_color=PANEL_EDGE, bg_color=PANEL_BG)
        draw_corner_ornaments(surface, (lx, ly, lw, lh), PANEL_EDGE, 8)

        if self._log_idx < len(self.log):
            draw_text(surface, self.log[self._log_idx],
                      self.fonts["body"], BONE, lx + PAD, ly + PAD,
                      max_width=lw - PAD * 2)

        draw_text(surface, "[ Espaço ] para avançar",
                  self.fonts["small"], AMBER_DIM,
                  lx + lw // 2, ly + lh - PAD_S - self.fonts["small"].get_height(), align="center")

    # ── Overlay de vitória / derrota ─────────────────────────────────
    def _draw_overlay(self, surface, title, title_color, hint, overlay_color):
        W, H = self.sw, self.sh
        ov = pygame.Surface((W, H), pygame.SRCALPHA)
        ov.fill(overlay_color)
        surface.blit(ov, (0, 0))
        draw_text(surface, title,
                  self.fonts["title"], title_color,
                  W // 2, H // 2 - 28, align="center")
        draw_text(surface, hint,
                  self.fonts["small"], BONE_DIM,
                  W // 2, H // 2 + 20, align="center")

    # ── Tratamento de teclas ─────────────────────────────────────────
    def handle_key(self, key) -> str:
        """Retorna: 'attack' | 'potion' | 'flee' | 'next_log' | 'continue' | None"""
        if self.state == "menu":
            if key in (pygame.K_UP, pygame.K_w):
                self._selected = (self._selected - 1) % len(self._ACTIONS)
            elif key in (pygame.K_DOWN, pygame.K_s):
                self._selected = (self._selected + 1) % len(self._ACTIONS)
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return ["attack", "potion", "flee"][self._selected]
        elif self.state == "log":
            if key == pygame.K_SPACE:
                self.next_log()
                return "next_log"
        elif self.state in ("victory", "defeat"):
            if key == pygame.K_SPACE:
                return "continue"
        return None
