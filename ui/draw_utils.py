import pygame
import math
import random
from .theme import *


def draw_panel(surface, rect, border_color=PANEL_EDGE, bg_color=PANEL_BG, corner=6):
    """Painel com fundo escuro e borda gótica."""
    pygame.draw.rect(surface, bg_color, rect, border_radius=corner)
    pygame.draw.rect(surface, border_color, rect, width=1, border_radius=corner)


def draw_bar(surface, x, y, w, h, value, max_value, color_high, color_low=None, bg=STONE_MID):
    """Barra de progresso com gradiente de cor."""
    pygame.draw.rect(surface, bg, (x, y, w, h), border_radius=3)
    if max_value > 0:
        ratio = max(0, min(1, value / max_value))
        fill_w = int(w * ratio)
        if fill_w > 0:
            color = color_high
            if color_low:
                r = int(color_low[0] + (color_high[0] - color_low[0]) * ratio)
                g = int(color_low[1] + (color_high[1] - color_low[1]) * ratio)
                b = int(color_low[2] + (color_high[2] - color_low[2]) * ratio)
                color = (r, g, b)
            pygame.draw.rect(surface, color, (x, y, fill_w, h), border_radius=3)
    pygame.draw.rect(surface, STONE_LIGHT, (x, y, w, h), width=1, border_radius=3)


def draw_text(surface, text, font, color, x, y, max_width=None, align="left"):
    """Renderiza texto simples ou com wrap se max_width definido."""
    if max_width is None:
        surf = font.render(text, True, color)
        if align == "center":
            x -= surf.get_width() // 2
        elif align == "right":
            x -= surf.get_width()
        surface.blit(surf, (x, y))
        return y + surf.get_height()

    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = (current + " " + word).strip()
        if font.size(test)[0] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    cy = y
    for line in lines:
        surf = font.render(line, True, color)
        if align == "center":
            surface.blit(surf, (x - surf.get_width() // 2, cy))
        else:
            surface.blit(surf, (x, cy))
        cy += surf.get_height() + 2
    return cy


def draw_divider(surface, x, y, w, color=AMBER_DIM, style="line"):
    """Linha separadora decorativa."""
    if style == "line":
        pygame.draw.line(surface, color, (x, y), (x + w, y), 1)
        # pequenos ornamentos nas pontas
        pygame.draw.circle(surface, color, (x, y), 3)
        pygame.draw.circle(surface, color, (x + w, y), 3)
    elif style == "double":
        pygame.draw.line(surface, color, (x, y),     (x + w, y),     1)
        pygame.draw.line(surface, color, (x, y + 3), (x + w, y + 3), 1)


def draw_corner_ornaments(surface, rect, color=AMBER_DIM, size=10):
    """Ornamentos de canto góticos."""
    x, y, w, h = rect
    corners = [(x, y), (x + w, y), (x, y + h), (x + w, y + h)]
    dirs    = [(1, 1), (-1, 1),   (1, -1),    (-1, -1)]
    for (cx, cy), (dx, dy) in zip(corners, dirs):
        pygame.draw.line(surface, color, (cx, cy), (cx + dx * size, cy), 1)
        pygame.draw.line(surface, color, (cx, cy), (cx, cy + dy * size), 1)


# --- Partículas de poeira ---
class DustParticle:
    def __init__(self, w, h):
        self.reset(w, h)

    def reset(self, w, h):
        self.x = random.randint(0, w)
        self.y = random.randint(0, h)
        self.vx = random.uniform(-0.15, 0.15)
        self.vy = random.uniform(-0.3, -0.05)
        self.life = random.randint(120, 360)
        self.max_life = self.life
        self.size = random.uniform(0.5, 2.0)

    def update(self, w, h):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        if self.life <= 0 or self.y < 0:
            self.reset(w, h)
            self.y = h

    def draw(self, surface):
        alpha = int(80 * (self.life / self.max_life))
        color = (*AMBER_DIM, alpha)
        r = max(1, int(self.size))
        s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, color, (r, r), r)
        surface.blit(s, (int(self.x) - r, int(self.y) - r))


class ParticleSystem:
    def __init__(self, w, h, count=40):
        self.particles = [DustParticle(w, h) for _ in range(count)]
        self.w, self.h = w, h

    def update(self):
        for p in self.particles:
            p.update(self.w, self.h)

    def draw(self, surface):
        for p in self.particles:
            p.draw(surface)
