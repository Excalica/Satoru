# Satoru as a plugin on the EZ-Flash Omega and Omega DE

**English** · [Deutsch](EZ-Flash_Plugin.de.md)

## What is this about?

With the **SimpleLight** kernel you start `.gb` and `.gbc` games directly from the cart's menu, and Satoru runs in the background as its plugin. With games of 4 MB, such as Shantae, the screen could stay white until now. With the two plugin files, most of these games run.

## Do you need these files?

- **Yes**, if you start games as `.gb` or `.gbc` files directly in SimpleLight's menu.
- **No**, if you play finished `.gba` files from the Satoru-Multi-Patcher. Keep using the normal files for those.
- **No**, if you use EZ-Flash's official kernel. It does not load plugins from the SD card.

The help page in the cart's menu tells you whether you have SimpleLight: "Simple v… by Atapi/Sterophonick" (Omega) or "SimpleDE v… by Atapi/Sterophonick" (Omega DE).

## Which file?

| Cart | File |
|---|---|
| EZ-Flash Omega | `satoru_v2.0a_ezo_plugin.gba` |
| EZ-Flash Omega Definitive Edition | `satoru_v2.0a_ezode_plugin.gba` |

## Setting it up (once)

1. Switch the console off and put the SD card into your PC.
2. **First back up the folder `/SYSTEM/SAVER` on your PC.** It holds your saves. If you have used another plugin until now, there are `GAME.esv` files in it already, and Satoru opens those very files.
3. Open the folder `/SYSTEM/PLUG` on the SD card. If there is none, create it.
4. If it already holds `gb.gba`, `gbc.gba`, `gb.bin` or `gbc.bin`, back them up on your PC. Then delete `gb.bin` and `gbc.bin` from the SD card, because the kernel takes them before the `.gba` files.
5. Copy the right Satoru file into the folder twice and rename the copies:
   - `gbc.gba` for `.gbc` games
   - `gb.gba` for `.gb` games
6. Put the SD card back into the cart.

If one of the two files is missing, the kernel starts its built-in emulator for those games.

## Playing

1. Choose a `.gb` or `.gbc` game in the cart's menu and press A. It starts at once.
2. L+R opens Satoru's menu.

## A message appears in place of the game

> This game was damaged by the menu of your flash cart when it loaded the game. Make a .gba file of it with the Satoru-Multi-Patcher and start that one instead.

While loading, the kernel has overwritten a part of the game in the cart's memory. Your game file on the SD card is fine.

- **Best:** make a `.gba` of the game with the Satoru-Multi-Patcher. Take the normal file for that, `satoru_v2.0a_ezo.gba` (Omega) or `satoru_v2.0a_ezode.gba` (Omega DE), not the plugin file.
- **A** starts the game anyway. It may run, but it can also hang or show wrong pictures later. Do not save anything important this way.

You get the message with Harry Potter and the Sorcerer's Stone, Rayman and Yu-Gi-Oh! Dark Duel Stories, for example.

## Saves

- Both are in the folder `/SYSTEM/SAVER`: `GAME.esv` from the plugin, `GAME.sav` from the finished `.gba`. They are separate.
- **Omega DE:** after playing, switch the console off and on again. The kernel asks "Copy game save?". **Press A**; only then is the save on the SD card. With B it is not written, and the question does not come again. If "Auto save" is on in the kernel's settings, it writes without asking.
- **Taking over a save:** copy `GAME.sav` and name the copy `GAME.esv`, or the other way round. The name has to be exactly that of the game file, without its extension. Always keep the original. On the Omega DE, first answer the question "Copy game save?" with A, and only then switch off. Otherwise the kernel writes the old save over it the next time you switch on.
- **Exception, Pokémon Crystal (Japan):** start it only as a `.gba`. Do not copy its save to `.esv`: the plugin overwrites it at once.

## If it does not work

- **Still white?** Check whether there is still a `gb.bin` or `gbc.bin` in `/SYSTEM/PLUG`.
- **Is the name right?** Windows hides extensions, so `gbc.gba` easily becomes `gbc.gba.gba`.
- **Is it the right file?** Both plugin files are exactly 917,596 bytes long. The normal files are a little smaller.
- **Is the game file complete?** A game of 4 MB has 4,194,304 bytes. If it has been trimmed, the kernel can damage Satoru itself, and then there is no message either.
- **If nothing helps,** use a `.gba` from the Satoru-Multi-Patcher.

Please [tell us](https://github.com/Excalica/Satoru/issues) whether it works for you. Name your cart, the kernel version from the help page and the game.

## Back to the old plugin

Delete `gb.gba` and `gbc.gba` from `/SYSTEM/PLUG` and copy the files you backed up back there. Restore the saves you backed up, too, as the old plugin may not be able to read Satoru's.
