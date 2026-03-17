import pygame
from .theme import *
from .draw_utils import draw_panel, draw_bar, draw_text, draw_divider, draw_corner_ornaments

# ── Zonas horizontais do HUD ────────────────────────────────────────
_LEFT_X   = PAD                              # início da coluna esquerda
_BAR_W    = 300                              # largura das barras HP/XP
_STAT_X   = _LEFT_X + _BAR_W + PAD_L        # início dos stats (= 340)
_STAT_COL = 96                               # largura de cada coluna de stat
_INV_X    = _STAT_X + 3 * _STAT_COL + PAD   # início da seção inventário (= 644)

# ── Linhas verticais do HUD (y) ─────────────────────────────────────
_Y_NAME   = PAD_S          # nome do personagem
_Y_LEVEL  = 40             # nível e andar
_Y_HP_LBL = 66             # rótulo HP
_Y_HP_BAR = 80             # barra HP
_Y_XP_LBL = 98             # rótulo XP
_Y_XP_BAR = 111            # barra XP   (termina em 119 < HUD_H=128 ✓)

_Y_STAT_LBL = 12           # rótulo dos stats (lado direito)
_Y_STAT_VAL = 30           # valor dos stats
_Y_INV_LBL  = 12           # rótulo inventário
_Y_INV_VAL  = 30           # conteúdo inventário


class HUD:
    def __init__(self, fonts):
        self.fonts = fonts

    def draw(self, surface, player):
        W = surface.get_width()
        draw_panel(surface, (0, 0, W, HUD_H), border_color=AMBER_DIM, bg_color=PANEL_BG)
        draw_corner_ornaments(surface, (0, 0, W, HUD_H), color=AMBER_DIM, size=14)

        # ── Identidade (esquerda) ────────────────────────────────────
        draw_text(surface, player.name.upper(),
                  self.fonts["title"], AMBER, _LEFT_X, _Y_NAME)
        draw_text(surface, f"Nível {player.level}   •   Andar {player.floor}",
                  self.fonts["hud"], BONE_DIM, _LEFT_X, _Y_LEVEL)

        # ── Barra de HP ──────────────────────────────────────────────
        hp_ratio = player.hp / max(1, player.max_hp)
        hp_color = HP_HIGH if hp_ratio > 0.5 else (HP_MID if hp_ratio > 0.25 else HP_LOW)
        draw_text(surface, "HP", self.fonts["small"], BONE_DIM, _LEFT_X, _Y_HP_LBL)
        draw_text(surface, f"{player.hp}/{player.max_hp}",
                  self.fonts["small"], BONE_DIM, _LEFT_X + _BAR_W, _Y_HP_LBL, align="right")
        draw_bar(surface, _LEFT_X, _Y_HP_BAR, _BAR_W, 12,
                 player.hp, player.max_hp, hp_color, HP_LOW)

        # ── Barra de XP ──────────────────────────────────────────────
        draw_text(surface, "XP", self.fonts["small"], GREY, _LEFT_X, _Y_XP_LBL)
        draw_text(surface, f"{player.xp}/{player.xp_to_next}",
                  self.fonts["small"], GREY, _LEFT_X + _BAR_W, _Y_XP_LBL, align="right")
        draw_bar(surface, _LEFT_X, _Y_XP_BAR, _BAR_W, 8,
                 player.xp, player.xp_to_next, XP_COLOR, XP_COLOR)

        # ── Stats (direita, linha superior) ─────────────────────────
        stats = [
            ("ATQ",  player.attack,  BLOOD),
            ("DEF",  player.defense, (80, 120, 180)),
            ("Ouro", player.gold,    AMBER_DIM),
        ]
        for i, (label, val, color) in enumerate(stats):
            cx = _STAT_X + i * _STAT_COL
            draw_text(surface, label, self.fonts["small"], BONE_DIM, cx, _Y_STAT_LBL)
            draw_text(surface, str(val), self.fonts["title"], color,  cx, _Y_STAT_VAL)

        # ── Inventário (direita, mesma zona dos stats) ───────────────
        draw_text(surface, "Inventário",
                  self.fonts["small"], BONE_DIM, _INV_X, _Y_INV_LBL)
        draw_text(surface, player.inventory_summary(),
                  self.fonts["small"], BONE, _INV_X, _Y_INV_VAL,
                  max_width=W - _INV_X - PAD)

        # ── Divisória inferior ───────────────────────────────────────
        draw_divider(surface, PAD_S, HUD_H - 1, W - PAD_S * 2, AMBER_DIM)
