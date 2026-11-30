# Satoru

<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>

[English](README.md) | [Deutsch](README.de.md) | [Español](README.es.md) | **Français** | [Italiano](README.it.md)

**Version actuelle : v0.9-rc1** – [notes de version](RELEASE_NOTES.md#français) (English, Deutsch, Español, Français, Italiano)

Satoru est un émulateur Game Boy et Game Boy Color pour la Game Boy Advance, version 0.9-rc1. L'objectif
est une compatibilité élevée sans ralentir la GBA : chaque modification est mesurée en temps CPU. Un rendu
parfait au pixel près n'est pas un objectif.

## Fonctions

### Sauvegarde
- **Les sauvegardes survivent à l'extinction** : la RAM de cartouche du jeu en cours est écrite
  directement dans la SRAM de la GBA (toujours jusqu'à 8 Ko, 32 Ko avec 64 Ko de SRAM GBA). Quand ce
  n'est pas possible (32 Ko de RAM de cartouche avec 32 Ko de SRAM GBA), une sauvegarde automatique
  compresse la sauvegarde dès que le jeu désactive sa RAM de cartouche après l'écriture, comme le fait
  Pokémon après avoir sauvegardé.
- **Pokémon Cristal japonais (MBC30, 64 Ko de RAM de cartouche)** a son propre mode de sauvegarde : sa RAM
  de cartouche est la SRAM GBA de 64 Ko elle-même. Uniquement s'il est le seul jeu de la ROM (pas de
  compilation, pas de Pogoshell), que la SRAM GBA fait 64 Ko et qu'elle ne contient pas de sauvegardes
  d'autres jeux. Ce jeu n'a pas d'états de sauvegarde, et les réglages et l'horloge réglée ne durent que
  jusqu'à l'extinction (l'horloge saute donc à chaque démarrage).
- **`tools/satorusave.py`** transfère les sauvegardes entre la sauvegarde GBA de Satoru et des sauvegardes
  Game Boy ordinaires (vraies cartouches, EverDrive GB, émulateurs), y compris l'horloge MBC3 pour les
  cartouches qui en ont une (bloc de 48 octets au format BGB/VBA-M/mGBA).
- **Cartouches repro sans pile** : le build séparé `satoru_batteryless_carts.gba` garde la SRAM de la GBA
  aussi dans la flash ROM de la cartouche et la recopie à l'allumage. Il écrit à l'ouverture et à la
  fermeture du menu (il demande d'abord : A oui, B non), après une sauvegarde rapide et avec Veille,
  Redémarrer et Quitter, chaque fois seulement si quelque chose a changé. Select+Haut+B à l'allumage démarre
  sans la sauvegarde. Sans puce flash, il sauvegarde comme le build normal.

### Horloge MBC3 (Pokémon Or, Argent, Cristal et hacks comme Prism)
- Horloge complète : réglable et arrêtable, avec les retenues du vrai matériel, compteur de jours sur 9
  bits et bit de dépassement. Elle fonctionne sur le temps émulé, donc les jeux la mesurent avec leur
  propre timer.
- Elle démarre depuis l'horloge de la cartouche GBA (jours depuis 2000 comme compteur de jours). Ce qu'un
  jeu règle lui-même est conservé dans la sauvegarde (pour les deux derniers jeux) et restauré au
  démarrage suivant, en ajoutant le temps écoulé.

### Affichage
- **Zones de couleur SGB** : ATTR_BLK, ATTR_LIN, ATTR_DIV et ATTR_CHR ; les quatre palettes SGB
  s'affichent sur le fond, la fenêtre et les sprites.
- **Affichage -> Couleurs GBC : GBA / LCD GBC** : les couleurs GBC telles que les montre l'écran de la
  GBC (moins saturées).
- **Affichage -> Ecran : Normal / Plein ecran / Plein ecr. 4:3 / Plein ecr. 10:9** : *Plein écran* remplit
  tout l'écran de la GBA (240x160) ; *Plein écran 4:3* occupe 213x160 au centre avec des bandes noires sur
  les côtés ; *Plein écran 10:9* a la forme de l'écran de la Game Boy, 177x160, mis à l'échelle de la même
  façon dans les deux sens. Dans les trois cas l'image est dessinée par logiciel dans un bitmap, en double
  tampon (pas de déchirement), et seules les lignes qui ont changé sont redessinées. Vitesse en plein écran (Auto, 10 000 images
  par jeu avec un plan de touches fixe, d'après la charge de la GBA, 58 jeux) : 94,9 % en moyenne (v0.30.0 :
  89,7 % ; mode normal 97,8 %), 41 des 58 en temps réel (v0.30.0 : 28), dont Pokémon Or, Bleu et Cristal,
  Polished Crystal, Link's Awakening DX, Tetris, Donkey Kong Country, Rayman, Mario Tennis et Beach'n Ball.
  Les plus lents le sont aussi en mode normal : Alone in the Dark: The New Nightmare 59 %, European Super
  League 68 %, F-1 World Grand Prix II 69 %.
- **Affichage -> Plein ecran, ips : Auto / 60 / 30 / 20 / 15** : à quelle fréquence le plein écran dessine
  une image. Auto dessine une image sur 2 tant que le jeu suit et une sur 4 quand il est en retard. Moins
  d'images laissent plus de temps au jeu (Pokémon Or en jeu : 67 % à 60, 88 % à 30, 92 % à 20, 93 % à 15 et
  en Auto ; mode normal 98 %).
- **Affichage -> Plein ecran, pal./ligne : OUI / NON** (activé par défaut) :
  les palettes de fond qui changent d'une ligne à l'autre, aussi en plein écran comme en mode normal
  (images haute couleur comme les logos de LEGO Racers, l'intro de Mickey's Racing Adventure, les
  cinématiques de Croc 2). Désactivé : au plus deux jeux de palettes par image.
- **Couleurs automatiques pour les jeux Game Boy**, choisies par jeu comme sur un vrai Super Game Boy :
  la palette propre du SGB pour le jeu (26 titres comme Tetris 3-A ou Link's Awakening 1-E, reconnus par
  le titre de l'en-tête, donc toutes les versions et régions), sinon celle recommandée par Nintendo Power
  (21 titres), sinon la palette Game Boy Color du jeu (jeux Nintendo seulement, comme sur une GBC), sinon
  la palette standard 1-A du SGB. Aucun jeu ne démarre en niveaux de gris. Les jeux avec leurs propres
  couleurs SGB les envoient eux-mêmes.
- **Affichage -> Palette** : toutes les palettes (p. ex. Pea Soup, niveaux de gris, les 32 sets SGB 1-A à
  4-H, les palettes de jeux GBC) en pages ; Gauche/Droite change de page, B revient à la palette d'avant. Le choix remplace le choix
  automatique et est conservé pour ce jeu dans la sauvegarde (pour les 8 derniers jeux choisis à la main) ;
  choisir de nouveau la palette automatique le supprime.
- **Palettes perso** : les trois dernières entrées de la liste, *Perso 1-3*, sont les vôtres. A ouvre un
  éditeur avec les couleurs du fond, des sprites 1 et des sprites 2 (quatre chacun) : choisissez une couleur
  avec la croix, A la modifie (Gauche/Droite : rouge, vert, bleu ; Haut/Bas : 0-31, répété en maintenant),
  et le jeu derrière montre le résultat. Une nouvelle commence comme copie de la palette affichée avant ;
  chaque changement est conservé dans la sauvegarde.
- Les écritures dans les palettes de fond pendant le dessin d'une ligne (mode 3) sont ignorées, comme
  sur le matériel (couleurs des courses de LEGO Racers).
- Palettes par ligne pour les jeux DMG et GBC, sprites par ligne, les sprites allongent le mode 3.
- Plusieurs DMA d'OAM dans une même image affichent leurs sprites par bandes, chacune sur les lignes pour
  lesquelles elle a été chargée (Moorhuhn 2 charge ses sprites trois fois par image).

### Menu
Le menu s'ouvre avec Select+L (maintenez d'abord L, ainsi le jeu ne voit pas Select) ; B le referme. Le jeu s'assombrit jusqu'au noir derrière lui.
Le menu principal se compose de deux pages de tuiles, chacune une image avec son nom dessous : Gauche/Droite passent de tuile en tuile et
à l'autre page, Haut/Bas changent de rangée, A ouvre une tuile. Les menus derrière les tuiles sont des listes : Haut/Bas
choisissent une entrée ; A ou Droite passe un réglage à la valeur suivante, Gauche à la précédente ; le texte a un fond noir pour rester lisible.
Dans Affichage, le jeu apparaît pendant 2 secondes après chaque changement (palette, gamma, couleurs) pour montrer le résultat ; dans l'éditeur
des palettes personnelles, le jeu reste à l'écran, les couleurs à côté de son image. La tuile **Credits** cite les personnes
et projets sur lesquels Satoru s'appuie.

**Boutons en jeu :** Select+L ouvre le menu ; L+Gauche passe tout de suite au mode d'écran suivant
(Normal, Plein ecran, Plein ecr. 4:3, Plein ecr. 10:9) ; R+Select fait une sauvegarde rapide et R+Start la charge ; L+Start
change la vitesse (normale, sans limite d'images, ralenti). Tant que seul L ou seul R est maintenu, le jeu
ne voit ni Select ni Start, et tant que L est maintenu, il ne voit pas Gauche.

**Langues :** English (anglais), Deutsch (allemand), Espanol (espagnol), Francais et Italiano (italien).
Sélectionnez la tuile *Lang* (le globe) et appuyez sur A pour passer à la
langue suivante. Le choix est conservé dans la sauvegarde et s'applique aux noms des tuiles, aux menus
Affichage, Parametres, Hacks de vitesse et Boutons avec leurs valeurs, ainsi qu'aux écrans des états de sauvegarde et
de la SRAM. Les noms des palettes restent inchangés. La police du menu n'a ni trémas ni accents, ils sont
donc omis.

<p align="center">
  <img src="docs/satoru_languages.png" alt="Menu de Satoru en anglais, allemand, espagnol, français et italien" width="720">
</p>

### Entrées du menu

| Tuile du menu principal | Fonction |
|---|---|
| Sauver / Charger | états de sauvegarde (plusieurs par jeu, dans la sauvegarde GBA) |
| Ecran | menu *Affichage*, voir ci-dessous |
| Palette | la liste des palettes d'Affichage, ouverte directement |
| Boutons | *Tir auto B / Tir auto A : NON / OUI / avec R*: tir automatique du bouton ; *avec R* : seulement tant que R est maintenu; *Inverser A-B* : A et B inversés |
| Config | menu *Parametres*, voir ci-dessous |
| Vitesse | menu *Hacks de vitesse*, voir ci-dessous |
| Langue | English, Deutsch, Espanol, Francais, Italiano |
| SRAM | les sauvegardes dans la sauvegarde GBA ; SELECT en supprime une |
| Veille | mode veille de la GBA ; Start+Select la réveille. Sur les consoles avec écran IPS ou modification LED, les touches peuvent ne pas la réveiller : n'utilisez pas Veille et laissez Veille auto sur NON |
| Reset | redémarre le jeu (avec plusieurs jeux : retour à la sélection) |
| Quitter | réinitialise la GBA et quitte Satoru : retour au menu du linker sur les cartouches qui le permettent, sinon Satoru redémarre |
| Credits | les personnes et projets sur lesquels Satoru s'appuie |

| Affichage | Rôle |
|---|---|
| Palette | palette des jeux Game Boy (automatique, ou choisie à la main et conservée par jeu ; pages : Gauche/Droite ; *Perso 1-3* : palettes perso, A les modifie) |
| Gamma | luminosité des couleurs |
| Couleurs GBC : GBA / LCD GBC | vives, ou telles que les montre l'écran de la GBC |
| Ecran : Normal / Plein ecran / Plein ecr. 4:3 / Plein ecr. 10:9 | 160x144, 240x160, 213x160 ou 177x160 (voir Ecran plus haut) |
| Plein ecran, ips : Auto / 60 / 30 / 20 / 15 | à quelle fréquence le plein écran dessine une image |
| Plein ecran, pal./ligne : OUI / NON | palettes par ligne en plein écran |
| Palette SGB no : 0-3 | jeux SGB seulement : 1-3 mettent la palette SGB 1-3 à la place de la palette 0 (0 : celle que fixe le jeu) |

| Parametres | Rôle |
|---|---|
| VSync : OUI / NON / RALENTI | attendre l'image de la GBA, tourner sans frein ou au ralenti |
| Compteur FPS | images par seconde à l'écran |
| Veille auto : 5min / 10min / 30min / NON | veille après ce délai sans action (NON par défaut ; à laisser sur NON sur les consoles avec écran IPS ou modification LED) |
| Inverser A-B | A et B inversés |
| Charger etat auto | charger le dernier état de sauvegarde au démarrage du jeu |
| Game Boy : GB / SGB avant GBC / GBC avant SGB / GBC+SGB | *GB* : tous les jeux tournent comme sur une Game Boy simple, les jeux GBC aussi ; les autres choix décident pour les jeux qui en gèrent plusieurs |
| Bordure SGB auto | afficher la bordure Super Game Boy du jeu |
| Se dire GBA | dire aux jeux GBC qu'ils tournent sur une GBA (certains ajoutent des fonctions ou ajustent les couleurs) |

| Hacks de vitesse | Rôle |
|---|---|
| Double vitesse : Pleine / Moitie | *Pleine* : les jeux GBC en double vitesse reçoivent un temps CPU double ; *Moitie* : seuls leurs timers vont au double (moins de temps GBA, le jeu peut ralentir) |
| Hack lignes LCD : NON / Bas / Moyen / Haut | Bas/Moyen/Haut : une boucle qui interroge LY avec `cp n` termine la ligne aussitôt ; chaque lecture de STAT avance le temps de 0, 32 ou 240 points. Les boucles d'attente finissent plus tôt, moins exact. Réglé par jeu à chaque démarrage (quelques jeux l'ont automatiquement), non sauvegardé |
| EWRAM (pas Micro/DS) : Normal / Rapide | RAM de travail de la GBA avec 1 cycle d'attente au lieu de 2 (quelques % plus rapide) ; plante sur GB Micro, DS et DS Lite ; non sauvegardé |

<p align="center">
  <img src="docs/satoru_display.png" alt="Menu Affichage de Satoru en anglais et en allemand" width="640">
</p>

### CPU, timers et mappers
- JR à travers $FFFF/$0000, bug de HALT, EI;DI, déclenchement des interruptions selon IE, valeurs
  initiales des registres.
- Interruption du timer à la prochaine limite de ligne ; DIV continue de tourner dans la ligne, et une
  écriture dans DIV redémarre le tick du timer.
- Interruption STAT de HBlank pendant le HBlank de la ligne, comme sur le matériel (barre d'état de
  Rayman 2, Pokémon Cristal, Croc).
- Les hacks de vitesse sautent l'attente dans les boucles qui interrogent LY (aussi `cp n / jr z`, `jp cc`
  vers la lecture, `ld a,(ff00+c)` et des boucles qui testent un drapeau ou le mode 3 de STAT avant LY :
  Winnie l'Ourson, Tarzan, Antz, Alone in the Dark), STAT (aussi via `ld a,(ff00+c)`, `and (hl)` et `and 3 /
  cp 3` : Mickey's Racing Adventure, Fish Files, The New Addams Family) ou un HDMA en cours (`and $7F`, `cp
  $FF`, `rlca` : LEGO Racers, Supreme Snowboarding, Donkey Kong Country).
- DMA HBlank : un bloc est transféré dans le HBlank de sa ligne quand le jeu y lit FF55, et le transfert
  s'arrête pendant le VBlank (couleurs d'Extreme Ghostbusters, A Bug's Life).
- Interruption STAT seulement sur front montant : pas d'interruption de mode 2 sur la ligne qui suit une
  égalité LY=LYC (Montezuma's Return).
- MBC1 mode 1 et MBC1M, MBC2 avec RAM intégrée, HuC-1, HuC-3 avec horloge, horloge MBC3, MBC30 ; le MBC5
  démarre avec la banque ROM 1 (Fort Boyard).
- MBC7 (Kirby Tilt 'n' Tumble, Command Master) : accéléromètre et sauvegarde en EEPROM. La croix
  directionnelle incline la Game Boy (progressivement, comme le capteur) et B donne une secousse (Kirby
  saute) ; en maintenant R, le jeu reçoit la croix (Kirby regarde autour de lui). Dans Command Master c'est
  l'inverse : la croix va au jeu et R + croix incline.
- MBC6 (Net de Get - Minigame @ 100) : deux fenêtres ROM et deux fenêtres RAM ; sa flash (mini-jeux
  téléchargés) se lit vide.
- TAMA5 (Tamagotchi 3) avec horloge : gardée dans la sauvegarde et rattrapée au démarrage avec l'horloge de
  la cartouche GBA, si elle en a une.
- Multicartouches Sachen (4-in-1 4B-001 à 4B-009, 8-in-1) : leur en-tête brouillé et le logo de
  démarrage qu'elles vérifient.

## Compatibilité

Collection de ROMs de test [c-sp/game-boy-test-roms](https://github.com/c-sp/game-boy-test-roms) v7.0,
exécutée sans interface dans mGBA (`tools/gbtest/runtests.py`) :

| Collection | réussis |
|---|---|
| Blargg | 1/9 |
| Mooneye Test Suite | 47/112 |
| Mooneye (wilbertpol) | 16/116 |
| GBMicrotest | 138/513 |
| SameSuite | 1/78 |
| AGE | 0/47 |
| Mealybug Tearoom | 1/35 |
| cgb-acid2 / dmg-acid2 | 0/2 |
| MBC3 tester | 1/1 |
| rtc3test (horloge MBC3) | 1/3 |
| **Total** | **206/916** |

Mesuré avec v0.9-rc1 ; les résultats sont les mêmes qu'en v0.12a à v0.32.0.

Blargg cpu_instrs réussit. La plupart des autres tests demandent une synchronisation exacte au cycle près
à l'intérieur d'une ligne, que Satoru n'émule pas au profit de la vitesse. Dans rtc3test, toutes les
vérifications logiques réussissent ; les mesures de temps sont décalées d'une période de DIV (15,6 ms)
parce que le timer se recharge aux limites de ligne.

**Jeux** : 224 jeux Game Boy et Game Boy Color (y compris des hacks comme Pokémon Prism) ont tourné 10 000
images chacun en mode normal et en plein écran avec un plan de touches fixe, en parallèle du cœur Game Boy
de mGBA. Aucun ne bloque. Vitesse en mode normal : 94 % en moyenne, 153 jeux à 95 % ou plus, 23 sous 80 % ;
en plein écran, 81 % en moyenne. Les plus lents sont des jeux hi-colour : The Fish Files 57 %, Deadly Skies
57 %, The New Addams Family 60 %, Alone in the Dark: The New Nightmare 67 %. Pokémon Polished Crystal a
parcouru 83 scénarios allant jusqu'à 60 000 images (environ 21 heures de jeu par mode) : 98 % en moyenne en
mode normal, 89 % en plein écran ; les sauvegardes qu'il a écrites se chargent dans mGBA.

**Test complet des jeux (v0.9-rc1)** : 1 922 ROM (1 145 Game Boy, 350 compatibles Super Game Boy, 427 Game
Boy Color ; sous licence, sans licence, hacks et multicarts) ont tourné 20 000 images chacune en mode normal
et en plein écran, à côté du cœur Game Boy de mGBA. Classées selon la vitesse (très bien ≥ 98 %, bien ≥ 92 %,
jouable ≥ 80 %, limité ≥ 60 %, en dessous à peine jouable) :

| Note | Normal | Plein écran |
|---|--:|--:|
| très bien | 1 737 | 1 306 |
| bien | 85 | 341 |
| jouable | 54 | 187 |
| limité | 37 | 72 |
| à peine jouable | 4 | 10 |
| injouable (bloque) | 5 | 6 |

Vitesse médiane 100 % en mode normal, 99,5 % en plein écran ; les jeux Game Boy Color 98 % et 90 % en
moyenne. Parmi ceux qui bloquent, Turok 3 en plein écran (image 6062) est le seul vrai jeu ; les autres sont
un BIOS de copieur, des dumps défectueux et des ROM que mGBA ne charge pas non plus. Mesuré dans le banc de
test, pas sur du vrai matériel. Tous les jeux : [docs/satoru_spieletest.html](docs/satoru_spieletest.html)
(en allemand ; à télécharger et ouvrir dans un navigateur) ou en liste dépliable dans le [README anglais](README.md#compatibility).

### Problèmes connus : attention aux mauvais réglages

Certains réglages du menu échangent précision ou vitesse contre autre chose. Mal réglé, un jeu semble cassé
ou lent alors que Satoru le fait bien tourner avec les valeurs par défaut :

- **Plein ecran, ips : 60 ou 30** (par défaut *Auto*) : le plein écran dessine alors chaque image ou une sur
  2 en logiciel. Les jeux qui défilent beaucoup deviennent nettement plus lents : Pokémon Prism en marchant
  tourne à environ 75 % avec 60, à 97 % avec Auto. Gardez *Auto* tant qu'un jeu n'est pas assez rapide.
- **VSync : NON** (aussi avec **L+Start**) : le jeu tourne aussi vite que possible, en général trop vite.
  *RALENTI* divise la vitesse par deux. Encore L+Start, ou *OUI* dans le menu.
- **Double vitesse : Moitie** : les jeux GBC en double vitesse n'ont que la moitié du temps CPU et peuvent
  ralentir.
- **Hack lignes LCD : Bas/Moyen/Haut** : les boucles d'attente finissent plus tôt, moins exact. Seulement pour
  les jeux qui en ont besoin.
- **EWRAM : Rapide** : plante sur GB Micro, DS et DS Lite.

Si un jeu se comporte bizarrement, comparez d'abord ces réglages aux valeurs par défaut.

### Pas encore testé sur du vrai matériel : vos retours sont les bienvenus

Ces parties fonctionnent dans les tests sous émulateur, mais personne ne les a encore essayées sur une GBA :

- **Multiboot** (la tuile MBoot du menu : Satoru et le jeu envoyés à une seconde GBA par câble link) avec
  le nouveau menu à tuiles.
- **Sauvegarde batteryless** (`satoru_batteryless_carts.gba`) : l'écriture de la sauvegarde dans la ROM flash de la cartouche.

Si vous en essayez une, dites-nous dans une
[issue GitHub](https://github.com/Excalica/Satoru/issues) si elle fonctionne, avec votre console et votre cartouche.

## Compilation

- Installez devkitPro avec les outils GBA (devkitARM) ; sous Windows, utilisez le shell MSYS2 de
  devkitPro.
- `make` dans ce répertoire produit `satoru.gba` (l'émulateur) et `satoru.elf` (avec les symboles de
  débogage).

| Commande | Sortie | Pour | Différence |
|---|---|---|---|
| `make` | `satoru.gba` | toutes les cartouches | |
| `make VARIANT=ezo` | `satoru_ezo.gba` | EZ-Flash Omega | horloge supposée au lieu d'être détectée ; les réglages ne sont pas enregistrés à la fermeture du menu ni avec Quitter (Redémarrer les enregistre) |
| `make VARIANT=ezode` | `satoru_ezode.gba` | EZ-Flash Omega Definitive Edition | horloge supposée ; vibration via la cartouche |
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | EverDrive GBA | horloge supposée ; en-tête de ROM SATORU / RTCX |
| `make VARIANT=rumble` | `satoru_rumble.gba` | cartouches avec vibration sur GPIO | vibration aussi sur la broche GPIO 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | cartouches repro avec SRAM mais sans pile | la sauvegarde est aussi gardée dans la flash ROM (voir Sauvegarde) ; seul ce build contient ce code |
| `make VARIANT=superchis` | `satoru_superchis.gba` | SuperChis / SuperCard avec SuperFW | **build de test** : pour l'instant identique au build standard (horloge détectée, code de jeu GMBC) |

L'en-tête de la ROM a le titre `SATORU` et le code de jeu `GMBC` (build EverDrive : `RTCX`).

`make GAMECODE=XXXX` définit le code de jeu (4 caractères ; la sortie s'appelle alors `satoru_XXXX.gba`).
Les linkers et émulateurs peuvent choisir le type de sauvegarde d'après le code de jeu, et la ROM n'a pas
d'autre marqueur de type de sauvegarde permettant de le reconnaître. Testez donc d'abord votre propre code
sur vos propres cartouches (sauvegarder, éteindre, rallumer ; aussi avec un jeu à 32 Ko de RAM de
cartouche et Pokémon Cristal japonais) et choisissez un code qu'aucun jeu GBA commercial n'utilise.

### Créer une ROM jouable

Une ROM jouable est l'émulateur suivi d'une ROM Game Boy :

    cat satoru.gba game.gbc > game.gba

Sous Windows : `copy /b satoru.gba + game.gbc game.gba`.

Sans ligne de commande : ouvrez [tools/rombuilder/satoru-rom-builder.html](tools/rombuilder/satoru-rom-builder.html) dans un navigateur (double clic ;
fonctionne hors ligne et n'envoie rien), choisissez le fichier Satoru et le jeu, et la ROM terminée est enregistrée.
Plusieurs jeux et des noms avec espaces y sont possibles aussi.

`make` le fait aussi, y compris pour plusieurs jeux avec un menu de sélection :

    make path/to/game.gbc [OUT=name.gba]                # -> game.gba
    make game1.gbc game2.gb game3.gbc [OUT=name.gba]    # -> compilation.gba

Une ROM précédée de l'en-tête de 512 octets d'un copieur est reconnue et démarre comme sans lui
(aussi quand le menu d'une cartouche flash la charge). Chaque ROM est complétée ou tronquée à la taille indiquée dans son en-tête ; le résultat doit tenir dans
32 Mo. Renommez d'abord les fichiers dont le nom contient des espaces.

## Sauvegardes

Satoru conserve tout dans la sauvegarde GBA (SRAM du linker ou de l'émulateur) : les états de sauvegarde
et la RAM de cartouche de chaque jeu, compressés avec LZO et retrouvés grâce à une somme de contrôle des
16 premiers Ko de la ROM.

| RAM de cartouche du jeu | SRAM GBA de 64 Ko | SRAM GBA de 32 Ko |
|---|---|---|
| jusqu'à 8 Ko | écrite directement | écrite directement |
| 32 Ko | écrite directement, si les états de sauvegarde et les autres sauvegardes tiennent dans les 32 premiers Ko | compressée à l'ouverture du menu (Select+L) et par la sauvegarde automatique quand le jeu désactive sa RAM de cartouche |
| 64 Ko (MBC30) | mode propre, voir plus haut | non pris en charge |

**SuperChis / SuperCard (SuperFW)** : pas encore testé sur du matériel. SuperFW garde la sauvegarde dans la
SRAM de la cartouche et l'écrit sur la carte SD (en `.sav` de 128 Ko) avec *Save to SD* dans son menu en
jeu ou avec *Direct-Save* ; vérifiez ses réglages pour que la sauvegarde arrive bien sur la carte SD. Les
retours sont les bienvenus.

**EZ-Flash Omega Definitive Edition** : sauvegarde en FRAM ; attendez une dizaine de secondes après avoir
sauvegardé avant d'éteindre.

**mGBA** donne 32 Ko de SRAM aux jeux GBA. Pour 64 Ko : Tools -> Game Overrides -> type de sauvegarde
"SRAM 64kB (bootlegs only)", ou dans `~/.config/mgba/config.ini` :

    [override.GMBC]
    savetype=SRAM512

### Transférer des sauvegardes

    python3 tools/satorusave.py list   SATORU.sav [GAME.gbc ...]
    python3 tools/satorusave.py export SATORU.sav GAME.gbc GAME.sav
    python3 tools/satorusave.py import SATORU.sav GAME.gbc GAME.sav [--delete-states]

L'outil a besoin de la ROM du jeu et crée `SATORU.sav.bak` lors de l'import (avec `--out NOUVEAU.sav`, il
écrit plutôt un nouveau fichier). Pour les cartouches avec horloge, l'export écrit aussi le bloc d'horloge,
et l'import le reprend (`--no-clock` désactive cela).

## Tests

`tools/gbtest` exécute Satoru sans interface dans libmgba (mise en place : `tools/gbtest/build.sh`,
`tools/gbtest/fetch_roms.sh`) :

- `runtests.py` : les collections de ROMs de test ; `diffruns.py` compare deux exécutions, temps CPU
  compris.
- `gametests.py` : de vrais jeux comparés à des écrans enregistrés et au cœur Game Boy de mGBA.
- `savetest.py`, `satorusave_test.py`, `rtctest.py`, `mbc30test.py` : sauvegardes à travers les
  redémarrages, états de sauvegarde et menu, horloge MBC3 et mode MBC30.
- `testroms/sgbattr/sgbattr.py` : zones de couleur SGB comparées au cœur SGB de mGBA.
- `stackcheck.py` : marge de pile en IWRAM. `profile.py` : où part le temps CPU.

Détails dans [tools/gbtest/README.md](tools/gbtest/README.md) et [AGENTS.md](AGENTS.md) (en anglais).

## Licence

Copyright (C) 2026 Excalica

Satoru est un logiciel libre : vous pouvez le redistribuer et/ou le modifier selon les termes de la GNU
General Public License publiée par la Free Software Foundation, soit la version 2 de la licence, soit (à
votre choix) toute version ultérieure (GPL-2.0-or-later). Il est distribué SANS AUCUNE GARANTIE ; voir
[LICENSE](LICENSE) pour les détails (texte original en anglais, seul à faire foi).

Cela s'applique aux modifications d'Excalica et à Satoru dans son ensemble. Les droits des auteurs des
projets antérieurs cités ci-dessous leur restent acquis. miniLZO est lui aussi sous GPL
(`src/minilzo.107/COPYING`).

---

Outils utilisés : Claude Code

Basé sur le travail de :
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
- **Excalica** – Exjagoombacolor (sauvegarde automatique, horloge MBC3, build EverDrive) :
  https://github.com/Excalica/Exjagoombacolor
- **Endrift** – mGBA, sur lequel reposent les outils de test, et dont la table de palettes SGB a servi à
  vérifier celle de Satoru : https://mgba.io/
- **Lior Halphon (LIJI32)** – SameBoy, la table du Super Game Boy des jeux qui ont leur propre palette et
  la reconnaissance par titre (licence Expat) : https://github.com/LIJI32/SameBoy
- **Sindre Aamås et l'équipe libretro** – Gambatte (libretro), la liste des recommandations de palettes
  SGB de Nintendo Power (GPLv2) : https://github.com/libretro/gambatte-libretro
- **Nintendo Power** (magazine, numéros #62-#83) – les recommandations originales de palettes SGB
- **gbdev** – Pan Docs, référence pour la table de couleurs de la Game Boy Color (jeux Nintendo
  seulement) : https://gbdev.io/pandocs/
- **Markus F.X.J. Oberhumer** – miniLZO, compression des sauvegardes (GPL, voir `src/minilzo.107/COPYING`) :
  http://www.oberhumer.com/opensource/lzo/
- **c-sp** – collection de ROMs de test Game Boy : https://github.com/c-sp/game-boy-test-roms
- **aaaaaa123456789** – rtc3test (test de l'horloge MBC3) : https://github.com/aaaaaa123456789/rtc3test
- **pret** – désassemblages de Pokémon Or/Argent/Cristal, référence pour le comportement de l'horloge :
  https://github.com/pret/pokecrystal
