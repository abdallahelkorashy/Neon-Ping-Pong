# Neon Ping Pong

A neon-styled Ping Pong game built with Python and pygame. Computer Graphics course project.

![Neon Ping Pong in action](preview.png)

## The neon look

The glow effect is drawn in code:

- **Additive glow surfaces**: each paddle and the ball is drawn by blitting several translucent `SRCALPHA` surfaces on top of each other with `BLEND_ADD`. Stacking the layers with additive blending is what produces the bright neon halo around the shapes.
- **Background**: the game ships with a synthwave-style background (`assets/neon_bg.png`), scaled to the window at startup. If the image is missing, the game falls back to a vertical color gradient drawn line by line (dark blue-purple at the top to a deep red-purple at the bottom).
- Rounded paddle rectangles, a dashed center line, and per-side neon colors (blue vs red, green ball) complete the cyber look.

## Game modes

1. **Play vs AI**: you play the blue paddle, the computer tracks the ball with the red paddle.
2. **Two players**: two people share the keyboard.

First side to reach **8 points** wins, then the game returns to the menu.

## Controls

| Key | Action |
| --- | --- |
| `1` (in menu) | Start game vs AI |
| `2` (in menu) | Start two-player game |
| `W` / `S` | Move the blue (left) paddle up / down |
| `Up` / `Down` arrows | Move the red (right) paddle up / down (two-player mode) |

## Requirements

- Python 3
- pygame

```bash
pip install -r requirements.txt
```

## Run it

```bash
python main.py
```

## Assets

- `assets/neon_bg.png` — the background image, included in this repo.
- `assets/pop.mp3` — paddle hit sound (optional).
- `assets/score.mp3` — scoring / win sound (optional).

The two sounds are not included: without them the game runs normally and stays silent.

## Screenshots

| Menu | Gameplay (gradient fallback, no background image) |
| --- | --- |
| ![Main menu](menu.png) | ![Gameplay](gameplay.png) |
