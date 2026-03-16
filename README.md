# ☠ Dungeon Narrator

RPG de dungeon onde uma IA local ou remota **narra e gera cada sala dinamicamente**.
Nunca a mesma aventura duas vezes.

## Requisitos

- Python 3.11+
- [Ollama](https://ollama.com) (modo local) **ou** chave de API (modo remoto)

## Setup

```bash
# 1. Clone e entre no projeto
cd dungeon_narrator

# 2. Crie o ambiente virtual
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 3. Instale dependências
pip install -r requirements.txt

# 4. Configure o .env
cp .env.example .env
# Edite o .env com suas preferências
```

## Modo Local (Ollama)

```bash
# Instalar Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Baixar o modelo
ollama pull qwen2.5:7b

# No .env:
# LLM_MODE=local
# OLLAMA_MODEL=qwen2.5:7b
```

## Modo Remoto (API)

No `.env`, configure:

```env
LLM_MODE=remote
LLM_PROVIDER=claude      # ou openai | gemini
LLM_API_KEY=sua-chave
```

## Rodar

```bash
python main.py
```

## Estrutura

```
dungeon_narrator/
├── main.py              # game loop (terminal — Sprint 1)
├── core/
│   ├── player.py        # atributos, XP, level, inventário
│   └── combat.py        # sistema de combate por turnos
├── narrative/
│   ├── narrator.py      # orquestra IA + memória de sessão
│   ├── prompts.py       # templates de prompt
│   └── llm/
│       ├── base.py      # interface abstrata (Strategy Pattern)
│       ├── factory.py   # cria provider via .env (Factory Pattern)
│       ├── ollama_provider.py
│       └── remote_provider.py
└── requirements.txt
```

## Roadmap

| Sprint | Foco |
|--------|------|
| ✅ 1 | Core: player, combate, IA conectada, loop terminal |
| 2 | Pygame: HUD, caixa de texto animada, tela de combate |
| 3 | Inventário visual, progressão, itens gerados pela IA |
| 4 | Polish: pixel art, sons, menu, balanceamento |
