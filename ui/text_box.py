import pygame
from .theme import *
from .draw_utils import draw_panel, draw_text, draw_divider, draw_corner_ornaments

_LINE_GAP = 4   # espaço extra entre linhas de narração


class TextBox:
    """
    Caixa de narração com efeito máquina de escrever.
    Chame set_text() para novo conteúdo e update() a cada frame.
    """
    CHARS_PER_FRAME = 3   # velocidade normal
    FAST_CHARS      = 8   # velocidade ao segurar Espaço

    def __init__(self, x, y, w, h, fonts):
        self.rect   = pygame.Rect(x, y, w, h)
        self.fonts  = fonts
        self._full  = ""
        self._shown = ""
        self._idx   = 0
        self._done  = True
        self._fast  = False
        self.title  = ""

    def set_text(self, text, title=""):
        self._full  = text
        self._shown = ""
        self._idx   = 0
        self._done  = False
        self.title  = title

    def skip(self):
        """Exibe todo o texto imediatamente."""
        if not self._done:
            self._shown = self._full
            self._idx   = len(self._full)
            self._done  = True

    def set_fast(self, fast: bool):
        self._fast = fast

    @property
    def is_done(self):
        return self._done

    def update(self):
        if self._done:
            return
        speed = self.FAST_CHARS if self._fast else self.CHARS_PER_FRAME
        for _ in range(speed):
            if self._idx < len(self._full):
                self._shown += self._full[self._idx]
                self._idx   += 1
            else:
                self._done = True
                break

    def draw(self, surface):
        x, y, w, h = self.rect

        draw_panel(surface, self.rect, border_color=PANEL_EDGE, bg_color=PANEL_BG)
        draw_corner_ornaments(surface, (x, y, w, h), color=AMBER_DIM, size=12)

        cy = y + PAD

        # ── Título da sala ───────────────────────────────────────────
        if self.title:
            draw_text(surface, self.title.upper(), self.fonts["hud"], AMBER,
                      x + PAD, cy)
            cy += 24
            draw_divider(surface, x + PAD, cy, w - PAD * 2, AMBER_DIM)
            cy += PAD_S + 2

        # ── Texto com quebra de linha automática ────────────────────
        inner_w = w - PAD * 2
        words = self._shown.split()
        line  = ""
        for word in words:
            test = (line + " " + word).strip()
            if self.fonts["body"].size(test)[0] <= inner_w:
                line = test
            else:
                if line:
                    surf = self.fonts["body"].render(line, True, BONE)
                    surface.blit(surf, (x + PAD, cy))
                    cy += surf.get_height() + _LINE_GAP
                    if cy > y + h - PAD:
                        break
                line = word
        if line and cy <= y + h - PAD:
            surf = self.fonts["body"].render(line, True, BONE)
            surface.blit(surf, (x + PAD, cy))
            cy += surf.get_height() + _LINE_GAP

        # ── Cursor piscante (digitando) ──────────────────────────────
        if not self._done:
            if (pygame.time.get_ticks() // 400) % 2 == 0:
                cur = self.fonts["body"].render("▌", True, AMBER)
                surface.blit(cur, (x + PAD + self.fonts["body"].size(line)[0],
                                   cy - cur.get_height() - _LINE_GAP))
        else:
            # ── Dica "continuar" (texto pronto) ─────────────────────
            if (pygame.time.get_ticks() // 600) % 2 == 0:
                hint = self.fonts["small"].render("[ Espaço ] para continuar", True, AMBER_DIM)
                surface.blit(hint, (x + w - hint.get_width() - PAD,
                                    y + h - hint.get_height() - PAD_S))
