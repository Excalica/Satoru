# Review of the full screen speed-up (branch ccr-74c3df01-ja55ql, 974bafd..6a3dde8)

Reviewed on 2026-11-28 against `main` (e8b8c4d, the merge base). The branch builds in all 7 variants.

## Speed (10k-frame game runs, `g10k`-style key plan, normal / full screen)

| Game | normal | full, main | full, branch |
|---|---|---|---|
| Moorhuhn 2 - Die Jagd geht weiter (G) | 95.0 % (same) | 74.1 % | 81.7 % |
| Original Moorhuhn Jagd, Die (G) | 85.6 % (same) | 71.7 % | 78.2 % |
| Shantae (USA) | 94.0 % (same) | 67.4 % | 73.6 % |

Normal mode: the 20 checkpoint screens of each game are pixel-identical to `main`.

## Regressions in full screen (Moorhuhn 2, both reproducible, not in `main`)

1. **Intro "A GAME BY" (GB frames ~980-1020):** the word "GAME" is torn horizontally: in each text row the
   lower lines are shifted against the upper ones, in every frame of the sequence. `main` (full screen),
   normal mode and the reference (mGBA) show it clean. Lines that differ only in their horizontal scroll seem
   to be reused (the per-line register cache / "line kept in IWRAM") although the game changed SCX between
   lines.
2. **In the game (GB frames ~2990-3014):** the sprites at the bottom left (a Moorhuhn and the hit effect, red)
   are missing in every frame on the branch; `main` (full screen) and normal mode show them. Moorhuhn 2 loads
   its sprites with several OAM DMAs per frame (bands, see lcd.s "Several OAM DMAs"); the new "nothing
   changed" check or the sprite loop probably misses OAM written by a later DMA in the frame.

Moorhuhn Jagd and Shantae (status screen with the portrait, gameplay checkpoints): no visible difference to
`main` apart from animation phase (full screen runs faster now).

## Reproducing

    # each build in its own directory; ROMs are not in the repository
    python3 tools/gbtest/fsreview/fsseq.py --emu main/satoru.gba   --rom moorhuhn2.gbc --at 980  --full --force --out /tmp/m2_main
    python3 tools/gbtest/fsreview/fsseq.py --emu branch/satoru.gba --rom moorhuhn2.gbc --at 980  --full --force --out /tmp/m2_branch
    python3 tools/gbtest/fsreview/fsseq.py --emu branch/satoru.gba --rom moorhuhn2.gbc --at 980  --out /tmp/m2_normal
    # sprites: --at 2990

Tested with the German Moorhuhn 2 GBC ROM (Moorhuhn 2 - Die Jagd geht weiter (G)); with this key plan the
intro shows at GB frames ~980-1020 and the game at ~3000.

## Re-test of 530dbe3..ec30bec (2026-11-28, evening)

- **Sprites after the third DMA (regression 2): fixed.** Moorhuhn 2 at GB frames 2990-3014 shows the sprites at
  the bottom left in every frame, as `main` does.
- **Intro "A GAME BY" (regression 1): still torn**, at 530dbe3, d164e5f and ec30bec alike, with and without
  FS_FORCE: `fsseq.py --at 980 --full [--force]` shows "GAME" with the lower lines of the letters shifted
  against the upper ones while the word slides in (frames ~983-1016); `main` in full screen and normal mode
  draw it clean.
- Normal mode: 240 checkpoint screens of 12 games pixel-identical to `main`.
- Full screen speed (10k-frame runs, main -> ec30bec): Joe & Mac 86.2 -> 92.2 %, Jungle Strike 97.7 -> 99.4 %,
  Jurassic Park 97.7 -> 98.5 %, King of Fighters '95 96.9 -> 97.5 %, Konami Golf 93.2 -> 97.7 %, Battle Arena
  Toshinden 90.3 -> 95.3 %, Prince Valiant 93.6 -> 96.1 %, KOF Heat of Battle 96.8 -> 97.8 %, Lemmings 86.1 ->
  96.1 %, Tintin Prisoners of the Sun 84.4 -> 86.6 %, Lemmings (Rev 1) 86.1 -> 96.0 %, Lingo 86.7 -> 92.5 %,
  Moorhuhn 2 74.1 -> 80.5 %, Moorhuhn Jagd 71.7 -> 77.3 %, Shantae 67.4 -> 72.9 %. No hangs; the checkpoint
  comparison with the reference (near matches) is unchanged for all 12 GB games.

## Re-test of a1bebc5 (dc9c2b7, b2d5534)

- **Intro "A GAME BY": fixed.** `fsseq.py --at 980 --full --force` shows "GAME" clean in every frame.
- **Sprites in the game: missing again.** At GB frames 2990-3014 (`--at 2990 --full --force`) the Moorhuhn
  and the red hit effect at the bottom left and some of the flying Moorhuhns in the sky are gone in every
  frame; ec30bec drew them, as `main` does. Probably b2d5534 ("sprites come off and onto a line without its
  BG drawn again"): sprites that a later OAM DMA of the frame puts on a line seem not to be drawn there.
