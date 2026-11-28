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

Moorhuhn 2 (G): SHA-1 prefix of the tested file `4f70cd84` is the upload id, not the hash; any German
Moorhuhn 2 GBC ROM shows the intro at the same frames with this key plan.
