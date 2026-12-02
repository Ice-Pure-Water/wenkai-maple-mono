# Maple WenKai Mono

A personal-use hybrid monospaced font built from **Maple Mono v7.9 Regular** and **LXGW WenKai Mono v1.530 Regular**.

- Latin letters, digits, and Western punctuation: Maple Mono
- CJK ideographs, CJK punctuation, and full-width forms: LXGW WenKai Mono
- Hyphen/dash coverage: Maple glyphs are retained where available; missing dash characters are added from LXGW
- Family name: **Maple WenKai Mono** (does not reuse LXGW's reserved font names)

The result is a modified font and is distributed under SIL Open Font License 1.1. See `OFL.txt` and `LICENSE-LXGW.txt` for the complete license and upstream notices. It is not sold as a standalone font.

## Install (macOS)

```sh
cp MapleWenKaiMono-Regular.ttf "$HOME/Library/Fonts/MapleWenKaiMono-Regular.ttf"
```

Then select **Maple WenKai Mono** in the target application. If the app was already open, restart it or refresh its font list.

## Build

Requirements: Python 3 with `fonttools` (`python3 -m pip install fonttools`). Download the exact upstream release files listed below into `build/`, then run:

```sh
python3 merge_fonts.py
```

Inputs used for this build:

- [LXGW WenKai v1.530 release](https://github.com/lxgw/LxgwWenKai/releases/tag/v1.530), `LXGWWenKaiMono-Regular.ttf`
- [Maple Mono v7.9 release](https://github.com/subframe7536/Maple-font/releases/tag/v7.9), `MapleMono-Regular.ttf`

`merge_fonts.py` grafts donor CJK glyphs and their composite dependencies into Maple's static TTF. Maple's Latin and shared Western glyphs take precedence; LXGW supplies CJK and missing dash characters. This is a static Regular face, not a variable font; it does not carry Maple's GSUB-based programming ligatures across the graft operation.

## Attribution

- Copyright © 2022 The Maple Mono Project Authors
- Copyright © 2021–2026 LXGW
- Copyright © 2020 The Klee Project Authors (upstream LXGW WenKai component)

This project is an unofficial, modified font; it is not endorsed by either upstream project.
