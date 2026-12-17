# KeyLect

![KeyLect title art with a large gold and silver key](assets/images/title.png)

KeyLect is an endless top-down shooter prototype created for [ScoreSpace Jam #26](https://itch.io/jam/scorejam26/rate/2125507). Fight enemies, open chests, and find the key to each room's exit. Spend coins on health and pistol upgrades as you try to survive as long as you can.

ScoreSpace Jam #26: #109 overall and #92 in Gameplay. The jam had 144 entries; this result is based on 2 ratings. [Results](https://itch.io/jam/scorejam26/rate/2125507)

[Windows build and original source archive on itch.io](https://bigal25.itch.io/keylect)

![KeyLect cover art showing the player and a red demon beside a gold key](docs/images/keylect-cover.png)

## Run from source

Run these commands with Python 3 from the repository root.

```sh
python3 -m pip install -r requirements.txt
python3 main.py
```

This repository includes a Python 3.14 fix for spawning enemies and chests.

## Controls

| Input | Action |
| --- | --- |
| Space | Start or restart |
| W, A, S, D | Move |
| Mouse and left button | Aim and fire |
| Q, E, R in the shop | Buy a heart, buy an extra heart, or upgrade the pistol |
| F11 | Toggle fullscreen |

## Source layout

- `main.py` handles room generation, combat, loot, shops, and the game loop.
- `text.py` renders game text, and `sprite.py` provides sprite-sheet helpers.
- `assets/` contains artwork, music, sound effects, and fonts.

## Game credits

- Art — Hunter-Of-Artemis
- Audio — Artigence
- Programming — Alchitect

## Font credits

- Manrope (`assets/fonts/font.ttf`), copyright 2019 The Manrope Project Authors, is distributed under the [SIL Open Font License 1.1](assets/fonts/Manrope-OFL.txt).
- Burnstown Dam by Ray Larabie is available under [Typodermic Fonts' CC0 dedication](https://typodermicfonts.com/public-domain/).
- The original archive used Tales of Scare FX by Imagex for several screens. This copy uses Manrope for those screens by default.
