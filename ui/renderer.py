import math
import pygame
from .theme import *
from .draw_utils import draw_panel, draw_text, draw_divider, draw_corner_ornaments, ParticleSystem
from .hud import HUD
from .text_box import TextBox
from .combat_screen import CombatScreen
from .screens import MenuScreen, ChoicesPanel


class Renderer:
    """
    Orquestra toda a renderização do jogo.
    Estados: 'menu' | 'loading' | 'narration' | 'combat' | 'gameover'
    """

    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Dungeon Narrator")

        self.fonts  = load_fonts()
        self.clock  = pygame.time.Clock()
        self.state  = "menu"
        self._tick  = 0

        # ── Componentes ──────────────────────────────────────────────
        self.particles     = ParticleSystem(SCREEN_W, SCREEN_H, count=50)
        self.hud           = HUD(self.fonts)
        self.text_box      = TextBox(PAD, HUD_H + PAD_S, SCREEN_W - PAD * 2, NARRATION_H, self.fonts)
        self.combat_screen = CombatScreen(self.fonts, SCREEN_W, SCREEN_H)
        self.menu_screen   = MenuScreen(self.fonts, SCREEN_W, SCREEN_H)
        self.choices_panel = ChoicesPanel(self.fonts, SCREEN_W, SCREEN_H)

        # ── Estado de carregamento ────────────────────────────────────
        self.load_error:   str = ""
        self.load_tokens:  int = 0
        self.load_preview: str = ""

        # Scanlines pré-geradas
        self._scanlines = self._make_scanlines()

    # ── Scanlines ────────────────────────────────────────────────────
    def _make_scanlines(self):
        s = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        for y in range(0, SCREEN_H, 3):
            pygame.draw.line(s, (0, 0, 0, 18), (0, y), (SCREEN_W, y))
        return s

    # ── Fundo ─────────────────────────────────────────────────────────
    def _draw_background(self):
        self.screen.fill(BLACK)
        for gx in range(0, SCREEN_W, 40):
            pygame.draw.line(self.screen, STONE_MID, (gx, 0), (gx, SCREEN_H), 1)
        for gy in range(0, SCREEN_H, 40):
            pygame.draw.line(self.screen, STONE_MID, (0, gy), (SCREEN_W, gy), 1)
        self.particles.draw(self.screen)

    # ── Tela de carregamento ─────────────────────────────────────────
    def _draw_loading(self):
        cx = SCREEN_W // 2
        cy = SCREEN_H // 2 - 70

        # Título animado
        dots = "." * (1 + (self._tick // 20) % 4)
        draw_text(self.screen, f"O Narrador tece a próxima sala{dots}",
                  self.fonts["body"], AMBER_DIM, cx, cy, align="center")
        cy += 36

        # ── Painel de progresso ───────────────────────────────────────
        pw, ph = 620, 112
        px = cx - pw // 2
        draw_panel(self.screen, (px, cy, pw, ph), border_color=PANEL_EDGE)
        draw_corner_ornaments(self.screen, (px, cy, pw, ph), PANEL_EDGE, 8)

        # Barra de progresso
        bar_x = px + PAD
        bar_y = cy + PAD_S + 4
        bar_w = pw - PAD * 2
        bar_h = 12
        pygame.draw.rect(self.screen, STONE_MID, (bar_x, bar_y, bar_w, bar_h), border_radius=3)

        if self.load_tokens > 0:
            ratio  = min(self.load_tokens / 420, 0.92)
            fill_w = max(10, int(bar_w * ratio))
        else:
            ratio  = 0.06 + 0.06 * abs(math.sin(self._tick * 0.05))
            fill_w = int(bar_w * ratio)

        pygame.draw.rect(self.screen, AMBER_DIM, (bar_x, bar_y, fill_w, bar_h), border_radius=3)
        pygame.draw.rect(self.screen, STONE_LIGHT, (bar_x, bar_y, bar_w, bar_h), width=1, border_radius=3)

        # Contador de tokens (alinhado à direita da barra)
        token_txt = f"{self.load_tokens} tokens gerados" if self.load_tokens else "aguardando modelo..."
        draw_text(self.screen, token_txt, self.fonts["small"], GREY,
                  bar_x + bar_w, bar_y - PAD_S - 2, align="right")

        # Preview do texto sendo gerado
        if self.load_preview:
            draw_text(self.screen, self.load_preview,
                      self.fonts["mono"], STONE_LIGHT,
                      cx, cy + 38, align="center", max_width=pw - PAD * 2)

        # Mensagem de erro (se houver)
        if self.load_error:
            draw_text(self.screen, f"Erro: {self.load_error}",
                      self.fonts["small"], BLOOD,
                      cx, cy + ph + PAD_S, align="center", max_width=SCREEN_W - PAD_L * 2)

    # ── Tela de fim de jogo ───────────────────────────────────────────
    def _draw_gameover(self, player):
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((30, 0, 0, 190))
        self.screen.blit(overlay, (0, 0))

        cx = SCREEN_W // 2
        cy = SCREEN_H // 2

        draw_text(self.screen, "☠   VOCÊ PERECEU   ☠",
                  self.fonts["title"], BLOOD, cx, cy - 72, align="center")

        draw_divider(self.screen, cx - 200, cy - 38, 400, BLOOD_DIM)

        if player:
            stats = [
                ("Nível alcançado",   str(player.level)),
                ("Andar mais fundo",  str(player.floor)),
                ("Ouro coletado",     str(player.gold)),
            ]
            for i, (label, val) in enumerate(stats):
                row_y = cy - 16 + i * 30
                draw_text(self.screen, label + ":",
                          self.fonts["hud"], BONE_DIM, cx - 120, row_y)
                draw_text(self.screen, val,
                          self.fonts["hud"], BONE, cx + 120, row_y, align="right")

        draw_text(self.screen, "[ Esc ] para sair",
                  self.fonts["small"], GREY, cx, cy + 110, align="center")

    # ── Loop de renderização ─────────────────────────────────────────
    def draw_frame(self, player=None, extra_fn=None):
        """Renderiza um frame completo."""
        self._tick += 1
        self.particles.update()

        if self.state == "menu":
            self.menu_screen.update()
            self.menu_screen.draw(self.screen)
            self.screen.blit(self._scanlines, (0, 0))
            pygame.display.flip()
            self.clock.tick(FPS)
            return

        self._draw_background()

        if player:
            self.hud.draw(self.screen, player)

        if self.state == "loading":
            self._draw_loading()

        elif self.state == "narration":
            self.text_box.update()
            self.text_box.draw(self.screen)
            if self.text_box.is_done:
                self.choices_panel.draw(self.screen)

        elif self.state == "combat":
            self.combat_screen.update()
            self.combat_screen.draw(self.screen, player)

        elif self.state == "gameover":
            self._draw_gameover(player)

        if extra_fn:
            extra_fn(self.screen)

        self.screen.blit(self._scanlines, (0, 0))
        pygame.display.flip()
        self.clock.tick(FPS)
