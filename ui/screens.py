import pygame
import math
from .theme import *
from .draw_utils import draw_panel, draw_text, draw_divider, draw_corner_ornaments


class MenuScreen:
    """Tela de menu principal com entrada do nome."""

    def __init__(self, fonts, screen_w, screen_h):
        self.fonts = fonts
        self.sw    = screen_w
        self.sh    = screen_h
        self.name  = ""
        self._tick = 0
        self._done = False

    @property
    def is_done(self):
        return self._done

    def update(self):
        self._tick += 1

    def handle_key(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN and self.name.strip():
                self._done = True
            elif event.key == pygame.K_BACKSPACE:
                self.name = self.name[:-1]
            elif len(self.name) < 20 and event.unicode.isprintable():
                self.name += event.unicode

    def draw(self, surface):
        W, H = self.sw, self.sh
        surface.fill(BLACK)

        # ── Grade de pedra de fundo ──────────────────────────────────
        for gx in range(0, W, 48):
            pygame.draw.line(surface, STONE_MID, (gx, 0), (gx, H), 1)
        for gy in range(0, H, 48):
            pygame.draw.line(surface, STONE_MID, (0, gy), (W, gy), 1)

        # ── Título pulsante ──────────────────────────────────────────
        pulse = 0.85 + 0.15 * abs(math.sin(self._tick * 0.03))
        title_color = tuple(int(c * pulse) for c in AMBER)

        draw_text(surface, "DUNGEON NARRATOR",
                  self.fonts["title"], title_color, W // 2, 88, align="center")
        draw_text(surface, "Uma aventura narrada por inteligência artificial",
                  self.fonts["small"], BONE_DIM, W // 2, 126, align="center")

        # ── Painel de entrada ────────────────────────────────────────
        pw, ph = 440, 164
        px = W // 2 - pw // 2
        py = H // 2 - ph // 2

        draw_panel(surface, (px, py, pw, ph), border_color=AMBER_DIM)
        draw_corner_ornaments(surface, (px, py, pw, ph), AMBER_DIM, 14)

        # Pergunta
        draw_text(surface, "COMO VOCÊ SE CHAMA, AVENTUREIRO?",
                  self.fonts["hud"], AMBER_DIM, W // 2, py + PAD_L, align="center")
        draw_divider(surface, px + PAD, py + 52, pw - PAD * 2, AMBER_DIM)

        # Campo de digitação
        cursor = "|" if (self._tick // 30) % 2 == 0 else " "
        draw_text(surface, self.name + cursor,
                  self.fonts["title"], BONE, W // 2, py + 68, align="center")

        draw_divider(surface, px + PAD, py + 116, pw - PAD * 2, STONE_LIGHT)
        draw_text(surface, "[ Enter ] para começar",
                  self.fonts["small"], GREY, W // 2, py + 130, align="center")

        # ── Rodapé ───────────────────────────────────────────────────
        draw_text(surface, "Cada sala é gerada por IA — nenhuma aventura é igual",
                  self.fonts["small"], GREY, W // 2, H - 36, align="center")


class ChoicesPanel:
    """Painel de escolhas de sala (fora de combate)."""

    _ITEM_H   = 40    # altura de cada opção
    _ITEM_GAP = 8     # espaço entre opções
    _HDR_H    = 48    # altura do cabeçalho do painel

    def __init__(self, fonts, screen_w, screen_h):
        self.fonts   = fonts
        self.sw      = screen_w
        self.sh      = screen_h
        self.choices = []
        self._sel    = 0
        self.visible = False

    def set_choices(self, choices):
        self.choices = choices
        self._sel    = 0
        self.visible = True

    def handle_key(self, key) -> int:
        """Retorna o índice escolhido ou -1."""
        if key in (pygame.K_UP, pygame.K_w):
            self._sel = (self._sel - 1) % max(1, len(self.choices))
        elif key in (pygame.K_DOWN, pygame.K_s):
            self._sel = (self._sel + 1) % max(1, len(self.choices))
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.visible = False
            return self._sel
        return -1

    def draw(self, surface):
        if not self.visible or not self.choices:
            return

        W, H = self.sw, self.sh
        n  = len(self.choices)
        mw = 540
        mh = self._HDR_H + n * (self._ITEM_H + self._ITEM_GAP) + PAD
        mx = W // 2 - mw // 2
        my = H - mh - PAD

        draw_panel(surface, (mx, my, mw, mh), border_color=AMBER_DIM)
        draw_corner_ornaments(surface, (mx, my, mw, mh), AMBER_DIM, 10)

        # ── Cabeçalho ────────────────────────────────────────────────
        draw_text(surface, "O QUE VOCÊ FAZ?",
                  self.fonts["hud"], AMBER_DIM, mx + mw // 2, my + PAD_S + 4, align="center")
        draw_divider(surface, mx + PAD, my + self._HDR_H - 8, mw - PAD * 2, AMBER_DIM)

        # ── Opções ───────────────────────────────────────────────────
        for i, choice in enumerate(self.choices):
            iy  = my + self._HDR_H + i * (self._ITEM_H + self._ITEM_GAP)
            sel = (i == self._sel)

            bg     = STONE_LIGHT if sel else STONE_MID
            border = AMBER       if sel else PANEL_EDGE
            pygame.draw.rect(surface, bg,     (mx + PAD_S, iy, mw - PAD_S * 2, self._ITEM_H), border_radius=4)
            pygame.draw.rect(surface, border, (mx + PAD_S, iy, mw - PAD_S * 2, self._ITEM_H), width=1, border_radius=4)

            prefix = "▶  " if sel else "    "
            color  = AMBER_GLOW if sel else BONE
            # Centraliza verticalmente o texto no item
            ty = iy + (self._ITEM_H - self.fonts["body"].get_height()) // 2
            draw_text(surface, prefix + choice, self.fonts["body"], color,
                      mx + PAD, ty)
