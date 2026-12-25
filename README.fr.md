<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<h1 align="center">Satoru</h1>
<p align="center">
  <b>Émulateur Game Boy et Game Boy Color pour la Game Boy Advance</b><br>
  Version 1.26 XMas Edition · tourne sur du vrai matériel depuis n'importe quel linker
</p>
<p align="center">
  <a href="https://github.com/Excalica/Satoru/releases/latest"><b>Téléchargement</b></a> ·
  <a href="https://satoru-emu.org/fr/">Site web</a> ·
  <a href="https://satoru-emu.org/fr/games/">Liste des jeux</a> ·
  <a href="RELEASE_NOTES.md#français">Notes de version</a> ·
  <a href="https://www.youtube.com/watch?v=dOjiHWQjnL0">Vidéo de la XMas Edition (YouTube, 13 min)</a>
</p>
<p align="center">
  <a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <a href="README.es.md">Español</a> · <b>Français</b> · <a href="README.it.md">Italiano</a>
</p>

<p align="center">
  <img src="docs/satoru_xmas.png" alt="Satoru XMas Edition : l'accueil et le menu de Noël" width="720"><br>
  🎄 <b>Joyeux Noël !</b> La première fois que vous ouvrez le menu après l'allumage, Satoru vous accueille avec un sapin, de la neige et Jingle Bells. 🎄
</p>

> [!CAUTION]
> **Satoru-Multi-Patcher 1.61 n'est compatible qu'avec Satoru v1.26 XMas ou plus récent.** Ne l'utilisez pas avec des versions plus anciennes : pour v1.20 et avant, gardez Multi-Patcher 1.51. Le traducteur n'accepte que les fichiers de l'émulateur de la v1.26 XMas. Comme version, le menu n'affiche que « Xmas ».

> [!CAUTION]
> **EverDrive GBA Pro :** n'activez Tilt pour Satoru dans l'EverDrive qu'avec le build expérimental `satoru_v1.26XMas_everdrive_pro_tilt_experimental.gba`. Avec tout autre build, cela endommagerait les sauvegardes.

> [!CAUTION]
> **Mise à jour depuis v1.1 ou antérieure : sauvegardez d'abord votre fichier de sauvegarde GBA (.sav).** Depuis v1.11, Satoru range la sauvegarde de chaque jeu sous une nouvelle clé, pour que les jeux aux 16 premiers Ko identiques (Pokémon Or/Argent, Rouge/Bleu, Medarot Kabuto/Kuwagata …) aient chacun leur sauvegarde. Une sauvegarde existante est reprise au premier lancement de son jeu. Si deux de ces jeux partageaient une sauvegarde en v1.1 (multi-ROM ou Pogoshell), elle va au jeu dont le titre y est enregistré ; l'autre démarre sans sauvegarde. Après le premier lancement de v1.11 ou plus récente, v1.1 ou antérieure ne retrouve plus ces sauvegardes : ne revenez pas en arrière. Pour importer ou exporter des sauvegardes, utilisez Satoru-Multi-Patcher 1.4 ou plus récent (1.3 ne trouve pas les sauvegardes de v1.11 et suivantes).

L'objectif est une compatibilité élevée sans ralentir la GBA : chaque modification est mesurée en temps CPU.
Un rendu parfait au pixel près n'est pas un objectif. Satoru repose sur Goomba, Goomba Color, Jagoomba Color et MiGoomba
(voir [Crédits](#crédits-et-licence)) ; la page [Famille Goomba](https://satoru-emu.org/fr/goomba-family/) compare les cinq.

**Sommaire :** [Démarrage rapide](#démarrage-rapide) · [Points forts](#points-forts) · [Commandes et menu](#commandes-et-menu) · [Fonctions](#fonctions-en-détail) · [Compatibilité](#compatibilité) · [Compilation](#compilation) · [Crédits et licence](#crédits-et-licence)

<p align="center">
  <a href="https://www.youtube.com/watch?v=dOjiHWQjnL0"><img src="docs/satoru_xmas_video.jpg" alt="La vidéo de Satoru XMas Edition (13 minutes) : à voir sur YouTube" width="480"></a>
</p>

## Démarrage rapide

1. **Téléchargez** le build pour votre linker depuis la [dernière version](https://github.com/Excalica/Satoru/releases/latest) :

   | Fichier | Pour |
   |---|---|
   | `satoru_v1.26XMas.gba` | tous les linkers |
   | `satoru_v1.26XMas_everdrive.gba` | EverDrive GBA |
   | `satoru_v1.26XMas_everdrive_pro_tilt_experimental.gba` | EverDrive GBA Pro avec son capteur d'inclinaison pour Kirby Tilt 'n' Tumble et Command Master, **expérimental** : non testé sur le matériel |
   | `satoru_v1.26XMas_ezo.gba` | EZ-Flash Omega |
   | `satoru_v1.26XMas_ezode.gba` | EZ-Flash Omega Definitive Edition (vibration via la cartouche) |
   | `satoru_v1.26XMas_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |
   | `satoru_v1.26XMas_batteryless_carts.gba` | cartouches repro avec SRAM mais sans pile |
   | `satoru_v1.26XMas_superchis.gba` | SuperChis / SuperCard (SuperFW), build de test |
   | `satoru-multi-patcher_1.61_windows.zip`, `…_linux_x64`, `…_linux_arm64`, `…_macos_arm`, `…_macos_intel` (`.tar.gz`) | Satoru-Multi-Patcher pour Windows, Linux et macOS, **uniquement pour v1.26 XMas et plus récent** |
   | `Translator_Games.txt` | les 445 jeux traduits, avec leur vitesse avant et après (en anglais) |

2. **Ajoutez votre jeu.** Satoru-Multi-Patcher (Windows, Linux, macOS ; dans les téléchargements de la version) crée la
   ROM jouable, aussi avec plusieurs jeux et un menu de sélection avec les noms de votre choix. Ou ajoutez le jeu vous-même :
   `copy /b satoru.gba + game.gbc game.gba` (Windows) ou `cat satoru.gba game.gbc > game.gba`. Seul le Multi-Patcher peut ajouter une [traduction](docs/Translator_Games.txt) qui accélère un jeu.
3. **Jouez.** L+R ouvre le menu.

<p align="center">
  <img src="docs/multipatcher_build.png" alt="Satoru-Multi-Patcher : créer la ROM" width="260">
  <img src="docs/multipatcher_patch.png" alt="Satoru-Multi-Patcher : patcher une ROM" width="260">
  <img src="docs/multipatcher_saves.png" alt="Satoru-Multi-Patcher : sauvegardes" width="260">
</p>

## Points forts

- **Traducteur** (nouveau) : Satoru-Multi-Patcher convertit en instructions GBA les parties d'un jeu qui s'exécutent le plus souvent, à partir de votre propre ROM.
  [445 jeux](docs/Translator_Games.txt) sont pris en charge ; en moyenne ils passent de 91 à 97 % en plein écran et de 94 à 99 % en image normale.
- **Plein écran** en trois formats (240x160, 4:3, 10:9), en double tampon, en ne dessinant que les lignes qui ont changé.
- **Couleurs automatiques** pour les jeux Game Boy, choisies par jeu comme sur un Super Game Boy ; toutes les palettes SGB,
  les palettes de jeux de la GBC et trois palettes perso avec un éditeur.
- **Super Game Boy** : bordures et zones de couleur ; une bordure Satoru pour les jeux qui n'en ont pas.
- **Les sauvegardes survivent à l'extinction** : la RAM de cartouche est écrite directement dans la SRAM de la GBA ; états de
  sauvegarde ; les sauvegardes passent vers et depuis d'autres émulateurs et linkers.
- **Horloges** : horloge MBC3 complète (Pokémon Or, Argent, Cristal), HuC-3 et TAMA5, avec un menu d'horloge.
- **Cartouches spéciales** : MBC6, jeux à inclinaison MBC7 (Kirby Tilt 'n' Tumble), multicartouches Sachen, vibration.
- **Boucles d'attente reconnues** et sautées, si bien que beaucoup de jeux tournent à pleine vitesse sur la GBA.
- **Plusieurs jeux dans une ROM** avec menu de sélection ; Satoru-Multi-Patcher donne à chaque jeu le nom que vous voulez.
- **Menu** à tuiles, cinq langues (English, Deutsch, Español, Français, Italiano) et onze designs.
- **Cheats** : une tuile du menu avec des codes prêts à l'emploi pour 1 430 versions de jeux (GameShark et Game Genie,
  intégrés) ; Satoru reconnaît le jeu tout seul et retient pour chaque jeu ce qui est activé.

## Commandes et menu

| Boutons en jeu | |
|---|---|
| L+R | ouvre le menu (B le ferme) ; L+Select à la place si choisi dans le menu *Boutons* |
| R+Select / R+Start | sauvegarde rapide / chargement rapide : désactivés tant qu'ils ne sont pas activés dans le menu *Sauver* / *Charger* (dernière ligne) |
| R+Droite / R+Gauche | mode d'écran suivant / précédent (Normal, Plein ecran, Plein ecr. 4:3, Plein ecr. 10:9) |

Tant que seul L ou seul R est maintenu, le jeu ne voit ni Select ni Start ; tant que R est maintenu, ni Gauche ni Droite. Dans les jeux à inclinaison (Kirby Tilt 'n' Tumble, Command Master) et avec le tir auto « avec R », il n'y a pas de touches de mode d'écran : R y appartient au jeu. La vitesse (normale, sans limite
d'images, ralenti) se change avec *VSync* dans le menu Options.

Le menu principal se compose de deux pages de tuiles : Gauche/Droite et Haut/Bas déplacent, A ouvre une tuile. Dans les
listes derrière elles, A ou Droite passe un réglage à la valeur suivante, Gauche à la précédente. Les réglages sont conservés
dans la sauvegarde. La police du menu n'a ni trémas ni accents, ils sont donc omis.

<details>
<summary><b>Toutes les entrées du menu</b> (tuiles, Ecran, Config, Vitesse)</summary>

<p align="center">
  <img src="docs/satoru_display.png" alt="Menu Affichage de Satoru en anglais et en allemand" width="640">
</p>

| Tuile | Fonction |
|---|---|
| Sauver, Charger | états de sauvegarde (plusieurs par jeu, dans la sauvegarde GBA) |
| Ecran | écran, couleurs et palettes, voir ci-dessous |
| Palette | la liste des palettes, ouverte directement |
| Boutons | tir automatique pour A et B (toujours ou seulement avec R maintenu), inverser A et B ; les boutons qui ouvrent le menu (L+R ou L+Select) |
| Config | autres réglages, voir ci-dessous |
| Vitesse | hacks de vitesse, voir ci-dessous |
| Langue | English, Deutsch, Espanol, Francais, Italiano |
| Mode GB | sur quelle Game Boy tourne un jeu, voir ci-dessous |
| SRAM | les sauvegardes dans la sauvegarde GBA ; Select en supprime une |
| Cheats | des codes GameShark et Game Genie prêts à l'emploi pour le jeu en cours, jusqu'à 16 à la fois, gardés pour chaque jeu ; les jeux traduits n'en ont pas |
| Horloge | jeux avec horloge seulement (MBC3, HuC-3, TAMA5) : la modifier champ par champ, reprendre l'horloge de la cartouche GBA, +1 heure/jour/semaine, remettre à 0 ; rien n'atteint le jeu avant *Enregistrer* ; *Utiliser horloge GBA : OUI / NON* |
| Veille | mode veille de la GBA ; Start+Select la réveille (pas sur les consoles avec écran IPS ou modification LED : les touches peuvent ne pas les réveiller) |
| Reset | redémarre le jeu (avec plusieurs jeux : retour à la sélection) |
| Quitter | retour au menu du linker sur les cartouches qui le permettent, sinon Satoru redémarre |
| Credits | les personnes et projets sur lesquels Satoru s'appuie |

| Ecran | Rôle |
|---|---|
| Palette | pour les jeux Game Boy : automatique, ou choisie à la main et conservée par jeu ; Gauche/Droite changent de page ; *Perso 1-3* sont les vôtres (A les modifie : fond, sprites 1, sprites 2, quatre couleurs chacun) |
| Gamma | luminosité des couleurs |
| Couleurs GBC : GBA / LCD GBC | vives, ou telles que les montre l'écran de la GBC. Dans les jeux qui changent leurs couleurs de fond à l'intérieur de l'image (Lucky Luke, images hi-colour), LCD GBC ne change que les sprites : c'est voulu, convertir les couleurs de chaque ligne coûterait trop de temps GBA |
| Ecran : Normal / Plein ecran / Plein ecr. 4:3 / Plein ecr. 10:9 | 160x144, 240x160, 213x160 ou 177x160 |
| Plein ecran, ips : Auto / 60 / 30 / 20 / 15 | à quelle fréquence le plein écran dessine une image ; Auto : une image sur 2, une sur 4 quand le jeu est en retard |
| Plein ecran, pal./ligne : OUI / NON | palettes qui changent d'une ligne à l'autre, aussi en plein écran (images haute couleur) |
| Palette SGB no : 0-3 | jeux SGB seulement : 1-3 mettent la palette SGB 1-3 à la place de la palette 0 |
| Bordure Satoru : OUI / NON | une bordure avec le logo Satoru pour les jeux sans bordure SGB (écran normal), aux couleurs du design du menu |
| Design | les couleurs du menu : Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic, Christmas (avec de la neige) |

| Config | Rôle |
|---|---|
| VSync : OUI / NON / RALENTI | attendre l'image de la GBA, tourner sans frein ou au ralenti |
| Compteur FPS | images par seconde à l'écran |
| Veille auto : 5min / 10min / 30min / NON | veille après ce délai sans action (NON par défaut ; à laisser sur NON avec un écran IPS ou une modification LED) |
| Charger etat auto | charger le dernier état de sauvegarde au démarrage du jeu |
| Bordure SGB auto | afficher la bordure Super Game Boy du jeu |
| Sauvegarde auto : OUI / NON | *NON* : les jeux dont la sauvegarde n'est pas écrite directement ne sont sauvegardés qu'à l'ouverture du menu, sans courte pause dans le jeu ; les jeux Pokémon le sont aussitôt malgré tout |

| Mode GB | Rôle |
|---|---|
| Mode : Gameboy Classic / Gameboy Color / Super Game Boy | *Gameboy Classic* : chaque jeu tourne comme une Game Boy simple ; les jeux qui tournent aussi sur la Game Boy d'origine utilisent alors leur code monochrome et sont souvent nettement plus rapides, les jeux réservés à la Color affichent un avis ou rien. *Gameboy Color* (par défaut) et *Super Game Boy* choisissent pour les jeux qui acceptent les deux. À partir du prochain démarrage du jeu (*Reset*). La ligne *Ordre* en dessous montre ce que reçoit un jeu : *GBC > SGB > GB* signifie Color si le jeu l'accepte, sinon Super Game Boy, sinon Game Boy simple |
| Se dire GBA : Oui / Non | dire aux jeux GBC qu'ils tournent sur une GBA (certains ajoutent des fonctions ou éclaircissent leurs couleurs). *Oui* dès le départ sur une GBA, *Non* sur une DS. Les jeux connus pour se bloquer sur une GBA (Pocket Music, Chee-Chai Alien) ne le savent jamais |

| Vitesse | Rôle |
|---|---|
| Double vitesse : Pleine / Moitie | *Moitie* : les jeux GBC en double vitesse n'ont que la moitié du temps CPU (moins de temps GBA, le jeu peut ralentir) |
| Hack lignes LCD : NON / Bas / Moyen / Haut | une boucle qui interroge LY termine la ligne aussitôt ; les lectures de STAT font avancer le temps. Moins exact ; réglé par jeu à chaque démarrage, non sauvegardé |
| EWRAM (pas Micro/DS) : Normal / Rapide | RAM de travail de la GBA avec 1 cycle d'attente au lieu de 2 (quelques % plus rapide) ; plante sur GB Micro, DS et DS Lite ; non sauvegardé |
| Acces ROM : Normal / Rapide | cycles d'attente plus rapides pour la cartouche (2 à 10 % plus rapide) ; *Rapide* dès le départ sur les cartouches qui réussissent un test de lecture ; non sauvegardé |

<p align="center">
  <img src="docs/satoru_designs.png" alt="Les dix designs du menu de Satoru" width="800">
</p>

<p align="center">
  <img src="docs/satoru_languages.png" alt="Menu de Satoru en anglais, allemand, espagnol, français et italien" width="720">
</p>

</details>

## Fonctions en détail

<details>
<summary><b>Affichage</b></summary>

- **Plein écran** (*Plein ecran*, *Plein ecr. 4:3*, *Plein ecr. 10:9*) est dessiné par logiciel dans un bitmap, en double
  tampon (pas de déchirement) ; seules les lignes qui ont changé sont redessinées. Vitesse par jeu :
  [satoru-emu.org/fr/games](https://satoru-emu.org/fr/games/).
- **Couleurs automatiques pour les jeux Game Boy**, comme sur un vrai Super Game Boy : la palette propre du SGB pour le jeu
  (26 titres, reconnus par le titre de l'en-tête, donc toutes les versions et régions), sinon celle recommandée par Nintendo
  Power (21 titres), sinon la palette Game Boy Color du jeu (jeux Nintendo seulement, comme sur une GBC), sinon la
  palette standard 1-A du SGB. Les jeux avec leurs propres couleurs SGB les envoient eux-mêmes. Une palette
  choisie à la main remplace ce choix et est conservée pour les 8 derniers jeux.
- **Zones de couleur du Super Game Boy** (ATTR_BLK, ATTR_LIN, ATTR_DIV, ATTR_CHR) sur le fond, la fenêtre et les sprites ;
  les zones de couleur, palettes et bordures envoyées par la VRAM (ATTR_TRN, PAL_TRN, CHR_TRN, PCT_TRN) sont lues là où
  l'image défile. Les demandes multijoueur (MLT_REQ) changent de manette comme sur le SGB.
- Palettes et sprites par ligne pour les jeux DMG et GBC ; les sprites allongent le mode 3 ; les écritures dans les palettes
  de fond pendant le mode 3 sont ignorées, comme sur le matériel (LEGO Racers). Plusieurs DMA d'OAM dans une même image
  affichent leurs sprites par bandes (Moorhuhn 2).

</details>

<details>
<summary><b>Sauvegarde</b></summary>

- **Les sauvegardes survivent à l'extinction** : la RAM de cartouche du jeu en cours est écrite directement dans la SRAM de
  la GBA (toujours jusqu'à 8 Ko, 32 Ko avec 64 Ko de SRAM GBA). Sinon, une sauvegarde automatique compresse la sauvegarde
  dès que le jeu désactive sa RAM de cartouche après l'écriture, comme le fait Pokémon après avoir sauvegardé. Un jeu
  qui écrit sans arrêt (Telefang sur sa carte) ou ne la désactive jamais (Survival Kids) est sauvegardé aussi, en
  général en 10 secondes ; les données qui ne cessent de changer, toutes les 30 à 60 secondes.
- Tout est conservé dans la sauvegarde GBA : les états de sauvegarde et la RAM de cartouche de chaque jeu, compressés avec
  LZO et retrouvés grâce à une somme de contrôle des 16 premiers Ko de la ROM et de son titre dans l'en-tête : les jeux
  qui ne diffèrent que plus loin (Pokémon Or et Argent) gardent chacun leurs sauvegardes. Les menus de sauvegarde
  affichent chaque entrée sous le nom du jeu dans la liste des jeux (sinon son titre dans l'en-tête) et marquent d'un
  `*` celles du jeu en cours.

  | RAM de cartouche du jeu | SRAM GBA de 64 Ko | SRAM GBA de 32 Ko |
  |---|---|---|
  | jusqu'à 8 Ko | écrite directement | écrite directement |
  | 32 Ko | écrite directement, si les états de sauvegarde et les autres sauvegardes tiennent dans les 32 premiers Ko | compressée à l'ouverture du menu et par la sauvegarde automatique |
  | 64 Ko (MBC30) | mode propre, voir ci-dessous | non pris en charge |

- **Pokémon Cristal japonais** (MBC30, 64 Ko de RAM de cartouche) utilise la SRAM GBA de 64 Ko elle-même : seulement s'il est
  le seul jeu de la ROM et qu'aucune autre sauvegarde n'est dans la SRAM. Il n'a pas d'états de sauvegarde, et les réglages
  et l'horloge réglée ne durent que jusqu'à l'extinction.
- **Les cartouches repro sans pile** (`satoru_batteryless_carts.gba`) gardent la SRAM aussi dans la flash ROM de la
  cartouche et la recopient à l'allumage. L'écriture a lieu à l'ouverture ou à la fermeture du menu (A oui, B non), après
  une sauvegarde rapide et avec Veille, Redémarrer et Quitter, seulement si quelque chose a changé. Select+Haut+B à
  l'allumage démarre sans la sauvegarde.
- **Transférer des sauvegardes** entre Satoru et des sauvegardes Game Boy ordinaires (vraies cartouches, EverDrive GB,
  émulateurs), avec l'horloge MBC3 : la page *Saves* de Satoru-Multi-Patcher, ou

      python3 tools/satorusave.py list   SATORU.sav [GAME.gbc ...]
      python3 tools/satorusave.py export SATORU.sav GAME.gbc GAME.sav
      python3 tools/satorusave.py import SATORU.sav GAME.gbc GAME.sav [--delete-states]

- **EZ-Flash Omega DE** : sauvegarde en FRAM ; attendez une dizaine de secondes après avoir sauvegardé avant d'éteindre.
  **SuperChis / SuperCard** : SuperFW écrit la sauvegarde sur la carte SD avec *Save to SD* ou *Direct-Save*.
- **mGBA** donne 32 Ko de SRAM aux jeux GBA. Pour 64 Ko : Tools -> Game Overrides -> type de sauvegarde "SRAM 64kB
  (bootlegs only)", ou `[override.SATR]` `savetype=SRAM512` dans `~/.config/mgba/config.ini`.

</details>

<details>
<summary><b>Horloges, mappers et CPU</b></summary>

- **Horloge MBC3** (Pokémon Or, Argent, Cristal, hacks comme Prism) : réglable et arrêtable, avec les retenues du vrai
  matériel, compteur de jours sur 9 bits et bit de dépassement ; fonctionne sur le temps émulé et démarre depuis
  l'horloge de la cartouche GBA. Ce qu'un jeu règle lui-même est conservé dans la sauvegarde, en ajoutant le temps écoulé.
- **Pokémon Or, Argent, Cristal** et les hacks qui en dérivent (Crystal Clear, Polished Crystal, Prism) ajoutent
  à l'horloge une heure de départ gardée dans leur sauvegarde. *Prendre l'horloge GBA* dans le menu de l'horloge
  en tient compte : le jeu affiche ensuite l'heure et le jour de la semaine du GBA (le compteur de jours avance
  de 6 jours au plus). À utiliser dans le jeu, sauvegarde chargée. Prism affiche une date : elle suit aussi si
  la date du GBA est postérieure au jour où la partie a commencé et au plus 511 jours après ; sinon seule
  l'heure est juste.
- **HuC-3** et **TAMA5** (Tamagotchi 3) avec leurs horloges.
- **Mappers** : MBC1 (mode 1, MBC1M), MBC2 avec RAM intégrée, MBC3, MBC30, MBC5 (aussi au-delà de 4 Mo), HuC-1,
  HuC-3, TAMA5, multicartouches Sachen (4B-001 à 4B-009, 8-in-1, 31-in-1 ; elles lancent leur propre menu), Rocman X
  Gold, Digimon 2/4 (Unl), Li Cheng (Tezhong Budui 2 – Jidi), en-têtes ROM-only avec une taille (Final Robot).
- **MBC7** (Kirby Tilt 'n' Tumble, Command Master) : accéléromètre et EEPROM. La croix directionnelle incline la Game Boy,
  B donne une secousse, en maintenant R le jeu reçoit la croix (Command Master : l'inverse).
- **MBC6** (Net de Get) : deux fenêtres ROM et deux fenêtres RAM ; sa flash se lit vide.
- **CPU et timing** : bug de HALT, EI;DI, déclenchement des interruptions selon IE, les opcodes illégaux bloquent le CPU,
  registres comme après la ROM de démarrage de la GBC ; interruption du timer à la ligne suivante, DIV continue de tourner
  dans la ligne ; interruption STAT de HBlank pendant le HBlank de la ligne (barre d'état de Rayman 2), aucune tant que LY=LYC maintient le signal haut ; DMA HBlank avec
  les banques de son démarrage.
- **Les boucles d'attente** qui interrogent LY, STAT, la HRAM, le joypad ou un HDMA en cours, les boucles de temporisation
  dans chaque banque de ROM, les attentes qui comptent leurs passages en RAM, les boucles sans fin qui ne font que remuer
  un octet de RAM et beaucoup d'attentes propres à certains jeux terminent la ligne aussitôt au lieu de s'exécuter
  instruction par instruction. Les suites d'écritures de palette de fond (images hi-colour) sont faites d'un coup.
- **Son** par les propres canaux sonores Game Boy de la GBA, échantillonnés à 262 kHz.

</details>

## Compatibilité

**Jeux** : la vitesse et l'image de Satoru sont testées sur toute la collection Game Boy et Game Boy Color, en
parallèle du cœur Game Boy de mGBA. Les résultats de chaque jeu, en écran normal et en plein écran, sont sur le site web :
**[satoru-emu.org/fr/games](https://satoru-emu.org/fr/games/)**.

**ROMs de test** ([c-sp/game-boy-test-roms](https://github.com/c-sp/game-boy-test-roms) v7.0, sans interface dans
mGBA) : **213/916** avec v1.1. Blargg cpu_instrs et halt_bug réussissent ; la plupart des autres tests demandent une
synchronisation exacte au cycle près à l'intérieur d'une ligne, que Satoru laisse de côté au profit de la vitesse.


<details>
<summary>Résultats par collection</summary>

| Collection | réussis |
|---|--:|
| Blargg | 2/9 |
| Mooneye | 48/112 |
| Mooneye (wilbertpol) | 17/116 |
| GBMicrotest | 138/513 |
| SameSuite | 4/78 |
| AGE | 1/47 |
| Mealybug | 1/35 |
| acid2 | 0/2 |
| MBC3 tester | 1/1 |
| rtc3test | 1/3 |

</details>

### Problèmes connus

<details>
<summary><b>Tous les défauts connus de la v1.26 XMas (y compris ceux trouvés après sa fin)</b></summary>

« Nouveau » veut dire : absent de la v1.20.

- *États* : dans de rares cas, un jeu Game Boy se bloque après le chargement d'un état, par exemple Bubsy II, Legend of Prince Valiant (Europe), WWF Superstars 2, The Jungle Book (USA), Spirou (USA), Game & Watch Gallery 2 (Japon), Mogu Mogu Gombo (Japon) et Nokia 3310 (5 jeux sur 270 dans un test, comme en v1.20). L'état lui-même n'est pas endommagé, une correction est prévue pour la prochaine version. D'ici là, sauvegardez aussi dans le jeu quand il le permet.
- *Sauvegarde* :
  - Avec des cartouches de 32 Ko et Pokémon Rouge, Vert et Bleu (Japon), Pokémon Vert (USA) et Polished Crystal : n'éteignez que lorsque le message de sauvegarde a disparu.
  - Chou Gals!, Game Boy Wars 3 et Mobile Golf : les sauvegardes faites dans ces jeux ne sont pas conservées, et les états de sauvegarde n'y changent rien. Ouvrir le menu de Satoru les annule même. Une correction est prévue pour la v1.30. GB Harobots et Bouken! Dondoko-tou (Japon) : ouvrez-le une fois après leur premier démarrage, car la sauvegarde automatique ne remarque pas qu'ils préparent leur mémoire.
  - Avec *Sauvegarde auto* désactivée, les jeux autres que Pokémon ne sont sauvegardés qu'à l'ouverture du menu de Satoru.
  - Pokémon Cristal (Japon) seul sur une cartouche vide de 64 Ko n'a pas d'états, et Satoru ne le dit pas.
  - Avant de revenir à la v1.20 avec une cartouche presque pleine, libérez d'abord de la place. Lors d'une mise à jour depuis v1.1 ou antérieure, deux jeux jumeaux comme Pokémon Or et Argent peuvent avoir échangé leurs sauvegardes : vérifiez les deux avant de commencer une nouvelle partie.
- *Bordure Satoru* : activée, certains jeux Game Boy Color montrent de fausses couleurs en image normale, et dans quelques-uns un menu ou un affichage est illisible, par exemple dans Tom and Jerry, Razor Freestyle Scooter et Dejiko no Mahjong Party (comme en v1.20). Désactivez la bordure, c'est le réglage par défaut, ou utilisez le plein écran.
- *Image normale* :
  - Quelques fausses couleurs dans des jeux qui ont leur propre bordure : Tetris DX, Madden NFL 2000, Chase H.Q. - Secret Police, Dear Daniel no Sweet Adventure, Hello Kitty no Sweet Adventure, J.League Big Wave Soccer.
  - Des sprites devant une fenêtre au lieu d'être derrière : Tetris DX, Pac-Man, Ms. Pac-Man, Sky Ace, Street Rider, World Ice Hockey (Japon), Croc (ModRetro), Warau Inu no Bouken. Dans George Foreman's KO Boxing, votre boxeur est derrière l'adversaire.
  - Gold and Glory - The Road to El Dorado (Europe) : le personnage est en morceaux pendant une seule image quand il retombe. Marie no Atelier GB : le bord supérieur de la zone de texte saute.
  - The Wild Thornberrys - Rambler : un minuscule cœur au-dessus de la barre d'état (nouveau).
- *Image normale et plein écran* :
  - Road Rash : le rétroviseur a de fausses couleurs dans la version Game Boy Color ; dans la version Game Boy, il manque le « m » après la distance. ECW Hardcore Revolution : le visage de gauche a des taches sombres.
  - European Super League : quelques sprites manquent. Mia Hamm Soccer Shootout : des bandes de couleur au bord de l'image de titre.
  - Super Black Bass Pocket et Nettou Garou 2 (Japon) sur Super Game Boy : au démarrage, l'écran est crème au lieu de blanc pendant environ une seconde (nouveau).
  - Pokémon Jaune (Europe, Allemagne) : appuyer sur Start pendant que Pikachu surfe dans l'introduction peut prendre jusqu'à 15 secondes.
  - Boxxle, Double Dragon 3 et Ferrari - Grand Prix Challenge (Japon) tournent avec un rythme légèrement différent de celui d'une Game Boy.
- *Plein écran* :
  - Le Roi Lion (Allemagne, France) : des traits colorés au-dessus de la barre d'état, moins souvent qu'en v1.20. Godzilla - The Series - Monster Wars : une ligne jaune à travers une jambe, plus souvent qu'en v1.20.
  - Avec la fréquence fixée à 60, certains jeux sont jusqu'à 12 % plus lents qu'en v1.20 (nouveau), par exemple The Wild Thornberrys - Rambler, Ren & Stimpy, Chicken Run, Pocket Bomberman, Jeff Gordon XS Racing, Army Men 2, Rocky and Bullwinkle (Game Boy) et Return of the Ninja. La fréquence automatique, réglée par défaut, n'est pas concernée.
  - Quand un jeu change en même temps ses tuiles et ses couleurs, une image déchirée peut se voir un instant, le plus rarement avec la fréquence automatique. Catz (Europe) : au changement de page, rarement une image dans les anciennes couleurs.
  - Pac-Panic (Japon) : un petit morceau d'une ligne en haut du terrain peut clignoter (nouveau). Moorhuhn 3 : la ligne du bas est en partie noire. NASCAR Challenge : certaines lignes de la barre d'état peuvent être décalées.
  - Madden '95 : une image à moitié dessinée pendant environ 0,3 seconde au changement de menu (nouveau). Super Chinese Land 1.2.3 Dash (Japon) : l'ancienne image de sélection reste jusqu'à une seconde au lieu du noir (nouveau).
  - Le plein écran dessine au plus 10 sprites par ligne, comme une vraie Game Boy : dans les jeux de sport, des joueurs côte à côte peuvent clignoter ou perdre des morceaux. L'image normale les montre tous.
- *Son* : les sons enregistrés peuvent être presque muets, selon l'instant où le jeu démarre, dans Gauntlet II (nouveau), Ren & Stimpy: Veediots!, Medarot 3 à 5, Yakouchuu, Cardcaptor Sakura (Japon) et Gensan Quiz. Relancer le jeu aide. Kirby Tilt 'n' Tumble : la voix est hachée.
- *Jeux traduits* : au changement de scène, une fausse image peut apparaître le temps d'une seule image. Dans l'ensemble, c'est un peu plus rare que sans traduction, mais plus fréquent dans quelques jeux (nouveau).

</details>

- **Mémoire pleine** : si vous choisissez plusieurs fois *Continuer sans sauver*, Satoru ne demande plus à chaque sauvegarde.
  Ouvrez alors le menu de Satoru et libérez de la place : votre dernière sauvegarde est conservée aussitôt.
- **Éteinte pendant une sauvegarde** : démarrez d'abord la cartouche encore une fois avec cette version, elle remet les
  sauvegardes en ordre. Ensuite, la v1.20 peut de nouveau être utilisée.
- **Game Boy Camera** : les ROM de la caméra démarrent, mais prendre et garder des photos ne fonctionne pas (128 Ko de RAM
  de cartouche, et la GBA n'a pas de caméra).
- **Sachen 4 in 1 / 8 in 1** en plein écran : les chiffres de l'horloge dans la barre d'état peuvent s'afficher avec 1 à 2 images de retard.
- **Défauts ouverts** du test de la collection : Uchuu Senkan Yamato (tuiles brouillées dans la scène du cockpit), Mary-Kate & Ashley Pocket Planner (une ligne parasite dans
  une photo hi-colour en plein écran).
- **Réglages** : un jeu qui semble cassé ou lent n'a souvent qu'un réglage différent de sa valeur par défaut. Vérifiez
  *Plein ecran, ips* (Auto), *VSync* (OUI), *Double vitesse* (Pleine), *Hack lignes
  LCD* (NON) et *EWRAM* (Normal ; Rapide plante sur GB Micro et DS).
- **Matériel réel** : tout n'a pas encore été testé sur toutes les consoles et cartouches. Si une erreur
  apparaît, signalez-la dans une [issue GitHub](https://github.com/Excalica/Satoru/issues).

## Compilation

<details>
<summary>Afficher les variantes de build, les compilations de jeux et les tests</summary>

Installez devkitPro avec les outils GBA (devkitARM ; sous Windows, le shell MSYS2 de devkitPro), puis `make` : il
produit `satoru.gba` et `satoru.elf` (avec les symboles de débogage).

| Commande | Sortie | Différence avec le build standard |
|---|---|---|
| `make` | `satoru.gba` | |
| `make VARIANT=ezo` | `satoru_ezo.gba` | horloge supposée ; les réglages sont enregistrés par Redémarrer, pas à la fermeture du menu ni avec Quitter |
| `make VARIANT=ezode` | `satoru_ezode.gba` | horloge supposée ; vibration via la cartouche |
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | horloge supposée |
| `make VARIANT=everdrive_tilt` | `satoru_everdrive_tilt.gba` | horloge supposée ; capteur d'inclinaison de l'EverDrive GBA Pro pour les jeux MBC7 (expérimental) |
| `make VARIANT=rumble` | `satoru_rumble.gba` | vibration aussi sur la broche GPIO 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | la sauvegarde est aussi gardée dans la flash ROM |
| `make VARIANT=superchis` | `satoru_superchis.gba` | *Acces ROM* reste toujours sur *Normal* (la mémoire de la SuperCard est trop lente) |

`make game.gbc [OUT=name.gba]` crée une ROM jouable, `make game1.gbc game2.gb ...` une compilation avec un
menu de sélection. Chaque ROM est complétée ou tronquée à la taille indiquée dans son en-tête (l'en-tête de 512 octets
d'un copieur est reconnu) ; le résultat doit tenir dans 32 Mo.

Les fichiers de la v1.26 XMas peuvent être compilés à l'octet près sans devkitPro : `sh tools/toolchain/build_release.sh out`, voir
[BUILDING.md](BUILDING.md) (en anglais). Le traducteur du Multi-Patcher n'accepte que ces fichiers.

Chaque build a le titre d'en-tête `SATORU` et le code de jeu `SATR`. `make GAMECODE=XXXX` définit un autre code ;
les linkers et émulateurs peuvent choisir le type de sauvegarde d'après lui, donc testez d'abord votre propre code sur vos cartouches.

**Tests** : `tools/gbtest` exécute Satoru sans interface dans libmgba : ROMs de test (`runtests.py`), de vrais jeux comparés
au cœur Game Boy de mGBA (`gametests.py`), sauvegardes, horloges et marge de pile. Détails dans
[tools/gbtest/README.md](tools/gbtest/README.md) et [AGENTS.md](AGENTS.md).

</details>

## Crédits et licence

Satoru repose sur MiGoomba (Michele Primavera), un fork de Jagoomba Color (Jaga), lui-même fork de Goomba Color
(Dwedit), issu de Goomba (FluBBa). Le cœur de l'émulateur (CPU, mémoire, graphismes, son, prise en charge GBC et SGB,
menu, sauvegardes d'état) vient de Goomba et Goomba Color. Les fonctions ci-dessous viennent des projets
intermédiaires ; elles n'ont pas été écrites pour Satoru :

<details>
<summary><b>Ce qui vient de MiGoomba, Jagoomba Color et Lesserkuma</b></summary>

- **De MiGoomba (Michele Primavera) :**
  - CPU et timing : JR à travers $FFFF/$0000, le bug de HALT, EI;DI, déclenchement des interruptions selon
    IE, valeurs de démarrage de JOYP/SB/IF/DIV, l'interruption du timer au début de ligne le plus proche avec
    TIMA exact, les sprites allongent le mode 3.
  - Mémoire et E/S : les bits d'E/S inutilisés se lisent à 1, registres CGB verrouillés en mode DMG, relecture
    de $FF46, DMA d'OAM depuis la RAM écho et plus de lectures d'OAM périmées, la particularité d'écriture
    dans STAT du DMG (Road Rash), $FF à la lecture de la RAM de cartouche désactivée.
  - Mappers : la correction du mode 1 du MBC1, MBC1M, MBC2 avec sa RAM intégrée, HuC-1, HuC-3 avec son port
    d'horloge.
  - Affichage : palettes par ligne pour DMG et GBC, sprites par ligne, bits de modification corrects pour
    les DMA vers les cartes de fond, DMA d'affichage relancés à chaque image, la carte de fond entière
    dessinée après un reset.
  - Sauvegardes : la RAM de cartouche est écrite directement dans la SRAM de la GBA (les sauvegardes
    survivent à l'extinction), sauvegardes d'état qui conservent l'OAM que voit le jeu, l'outil de
    conversion des sauvegardes (`tools/satorusave.py`, le `goombasave.py` de MiGoomba).
  - Vitesse : l'option de vitesse de l'EWRAM, 240 octets d'IWRAM libérés (correction de la pile), moins de
    travail par ligne.
  - Compilation : la correction pour GCC 14, la compilation en une passe, `make game.gbc` et les
    compilations de jeux, les versions EZ-Flash Omega / Omega DE et leur CI, les options de débogage
    PERF_COUNTER et PERF_PROFILE ; la routine de vibration (la version de MiGoomba pour Maelle).
  - Tests : le banc de test de `tools/gbtest`.
- **De Jagoomba Color (Jaga et contributeurs) :** le HDMA retravaillé (Pokémon Cristal, Donkey Kong Country,
  Shantae), les corrections de palettes de Minucce (Kirby's Dream Land DX), des corrections pour Wario Land DX
  (changement de banque MBC1) et Kirby Tilt 'n' Tumble, les corrections de radimerry pour Metal Gear Solid:
  Ghost Babel (lectures de FF4F/FF70), Faceball 2000 (délai de l'interruption série) et Super Mario Land DX
  (RAM de la cartouche désactivée au démarrage), le type de Game Boy enregistré par jeu (NuVanDibe), les
  versions EZ-Flash Omega (Sterophonick et EZ-Flash).
- **Du fork de Goomba Color de Lesserkuma :** détection et écriture de la flash pour
  les cartouches repro sans pile (`make VARIANT=batteryless_carts`).

Également dans Satoru dès le début : sauvegarde automatique, l'horloge MBC3 complète (réglable et arrêtable),
DIV qui continue de compter dans la ligne et une écriture dans DIV qui relance le pas du timer, zones de
couleur SGB, couleurs LCD de la GBC, l'écran étiré, le mode de sauvegarde de Pokémon Cristal japonais et la
version EverDrive. Tout le reste a été ajouté dans Satoru.

</details>

**Licence.** Le code de Goomba, Goomba Color, Jagoomba Color et MiGoomba n'a pas de licence : tous les droits sur ce code
restent à ses auteurs (FluBBa, Dwedit, Jaga et les contributeurs de Jagoomba Color, Michele Primavera). Satoru ne place
pas ce code sous licence, et la GPL ne le couvre pas, pas plus que le code flash du fork de Goomba Color de Lesserkuma
. Les modifications propres d'Excalica sont Copyright (C) 2026 Excalica, logiciel libre sous la
GNU General Public License version 2 ou (à votre choix) toute version ultérieure (GPL-2.0-or-later), SANS AUCUNE
GARANTIE ; voir [LICENSE](LICENSE) (texte original en anglais, seul à faire foi). miniLZO est sous GPL
(`src/minilzo.107/COPYING`). La table de codes intégrée (`src/cheatdb.bin`) est tirée des listes de codes de
libretro-database et, comme elles, est sous [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/),
non sous GPL. Les autres éléments tiers conservent leurs propres licences.

Outils utilisés : Claude Code

<details>
<summary><b>Basé sur le travail de</b></summary>

- **FluBBa** – Goomba, l'émulateur Game Boy original pour GBA : http://goomba.webpersona.com/
- **Dwedit** – Goomba Color : https://www.dwedit.org/gba/goombacolor.php
- **Jaga (EvilJagaGenius)** – Jagoomba Color, fork de Goomba Color (sources du 2019-05-04) :
  https://github.com/EvilJagaGenius/jagoombacolor
- Contributions à Jagoomba Color de **Minucce** (assembleur ARM), **Sterophonick** (améliorations du code,
  noyau Simple pour EZ-Flash Omega), **EZ-Flash** (sources de leurs builds de Goomba Color), **Nuvie**
  (enregistrement du type de Game Boy par jeu), **Radimerry** (correctifs pour Metal Gear Solid: Ghost
  Babel, Faceball 2000, Super Mario Land DX) et **Therealteamplayer** (palette en niveaux de gris par
  défaut pour les jeux GB ; depuis v0.14a les jeux Game Boy démarrent avec une palette de couleurs, voir
  Affichage)
- **Michele Primavera (michyprima)** – MiGoomba, fork de Jagoomba Color avec des correctifs CPU, graphiques,
  mappers et sauvegarde, et les outils de test de `tools/gbtest` : https://github.com/michyprima/migoomba
- **Michele Primavera (michyprima)** – Maelle, un émulateur Wii U qui vibre quand un jeu pilote la broche GPIO 3 ;
  la routine correspondante (`make VARIANT=rumble`) vient du build de MiGoomba pour Maelle : https://github.com/michyprima/Maelle
- **Lesserkuma** – sauvegarde sans pile dans Goomba Color (détection et écriture de la flash des cartouches
  repro, dans `make VARIANT=batteryless_carts`) : https://github.com/lesserkuma/goombacolor
- **Endrift** – mGBA, sur lequel reposent les outils de test, et dont la table de palettes SGB a servi à
  vérifier celle de Satoru : https://mgba.io/
- **Lior Halphon (LIJI32)** – SameBoy, la table du Super Game Boy des jeux qui ont leur propre palette et
  la reconnaissance par titre (licence Expat) : https://github.com/LIJI32/SameBoy
- **Sindre Aamås et l'équipe libretro** – Gambatte (libretro), la liste des recommandations de palettes
  SGB de Nintendo Power (GPLv2) : https://github.com/libretro/gambatte-libretro
- **libretro-database et ses contributeurs** – les listes de codes des cheats intégrés : converties pour la
  Game Boy Advance avec `tools/cheatdb.py`, noms raccourcis, sans doublons ni codes qui ne peuvent pas fonctionner
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) : https://github.com/libretro/libretro-database
- **Nintendo Power** (magazine, numéros #62-#83) – les recommandations originales de palettes SGB
- **gbdev** – Pan Docs, référence pour la table de couleurs de la Game Boy Color (jeux Nintendo
  seulement) : https://gbdev.io/pandocs/
- **Markus F.X.J. Oberhumer** – miniLZO, compression des sauvegardes (GPL, voir `src/minilzo.107/COPYING`) :
  http://www.oberhumer.com/opensource/lzo/
- **c-sp** – collection de ROMs de test Game Boy : https://github.com/c-sp/game-boy-test-roms
- **aaaaaa123456789** – rtc3test (test de l'horloge MBC3) : https://github.com/aaaaaa123456789/rtc3test
- **pret** – désassemblages de Pokémon Or/Argent/Cristal, référence pour le comportement de l'horloge :
  https://github.com/pret/pokecrystal

</details>

## Remerciements particuliers

Un merci tout particulier pour leur contribution en coulisses à une équipe très chère : **Eric**, **Xaver**, **Cori**, **Angos**, **Leon**, **Isabella** et **Chantal**.

<p align="center">
  <a href="https://buymeacoffee.com/excalica" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="180"></a>
</p>

<sub>Satoru est développé avec l'aide d'outils d'IA sous la direction et la vérification du développeur – voir [utilisation de l'IA](AI_USAGE.md#français).</sub>
