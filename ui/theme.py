import pygame

# --- Paleta gótica ---
BLACK       = (8,   6,   8)
STONE_DARK  = (18,  16,  20)
STONE_MID   = (30,  28,  34)
STONE_LIGHT = (50,  46,  58)
PANEL_BG    = (14,  12,  16)
PANEL_EDGE  = (60,  52,  70)

AMBER       = (200, 140,  40)
AMBER_DIM   = (120,  80,  20)
AMBER_GLOW  = (240, 180,  60)
BLOOD       = (160,  28,  28)
BLOOD_DIM   = ( 90,  16,  16)
BONE        = (200, 190, 170)
BONE_DIM    = (120, 112, 100)
GREY        = ( 90,  84,  96)
WHITE       = (230, 224, 210)

# HP / XP bars
HP_HIGH     = ( 80, 160,  80)
HP_MID      = (180, 160,  40)
HP_LOW      = (180,  50,  50)
XP_COLOR    = ( 80, 100, 180)

# --- Layout ---
SCREEN_W    = 1024
SCREEN_H    = 768
FPS         = 60

# Espaçamentos consistentes
PAD_S =  8   # pequeno  — separação interna leve
PAD   = 16   # médio    — padding padrão de painéis
PAD_L = 24   # grande   — separação entre seções

# Painéis
HUD_H       = 128          # altura do HUD no topo
NARRATION_H = 220          # altura da caixa de narração
CHOICES_Y   = HUD_H + NARRATION_H + PAD

# --- Fontes ---
def load_fonts():
    """
    Hierarquia tipográfica:
      title  (26 bold) — títulos de seção, nome do personagem
      body   (17)      — texto de narração
      hud    (15 bold) — rótulos de painel e HUD
      small  (13)      — valores secundários, dicas
      mono   (13)      — preview de tokens, texto técnico
    """
    fonts = {}
    try:
        fonts["title"] = pygame.font.SysFont("Georgia", 26, bold=True)
        fonts["body"]  = pygame.font.SysFont("Georgia", 17)
        fonts["hud"]   = pygame.font.SysFont("Georgia", 15, bold=True)
        fonts["small"] = pygame.font.SysFont("Georgia", 13)
        fonts["mono"]  = pygame.font.SysFont("Courier New", 13)
    except Exception:
        default = pygame.font.get_default_font()
        for k in ("title", "body", "hud", "small", "mono"):
            fonts[k] = pygame.font.Font(default, 15)
    return fonts
