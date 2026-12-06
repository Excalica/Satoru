# Satoru

<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<p align="center">
  <b>Site web: <a href="https://satoru-emu.org/fr/">satoru-emu.org</a></b><br>
  Fonctions, liste des jeux du test en trois phases, téléchargements pour chaque linker et la vidéo de présentation, en cinq langues.
</p>

[English](README.md) | [Deutsch](README.de.md) | [Español](README.es.md) | **Français** | [Italiano](README.it.md)

**Version actuelle : Satoru v0.99-rc1** – [notes de version](RELEASE_NOTES.md#français) (English, Deutsch, Español, Français, Italiano)

Satoru est un émulateur Game Boy et Game Boy Color pour la Game Boy Advance, version 0.99-rc1. L'objectif
est une compatibilité élevée sans ralentir la GBA : chaque modification est mesurée en temps CPU. Un rendu
parfait au pixel près n'est pas un objectif.

## Fonctions

### D'où viennent les fonctions
Satoru repose sur MiGoomba (Michele Primavera), un fork de Jagoomba Color
(Jaga), lui-même fork de Goomba Color (Dwedit), issu de Goomba (FluBBa). Le cœur de l'émulateur (CPU,
mémoire, graphismes, son, prise en charge GBC et SGB, menu, sauvegardes d'état) vient de Goomba et Goomba
Color. Les fonctions ci-dessous viennent des projets intermédiaires ; elles n'ont pas été écrites pour
Satoru :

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
- **Du fork de Goomba Color de Lesserkuma (utilisé avec permission) :** détection et écriture de la flash pour
  les cartouches repro sans pile (`make VARIANT=batteryless_carts`).

Également dans Satoru dès le début : sauvegarde automatique, l'horloge MBC3 complète (réglable et arrêtable),
DIV qui continue de compter dans la ligne et une écriture dans DIV qui relance le pas du timer, zones de
couleur SGB, couleurs LCD de la GBC, l'écran étiré, le mode de sauvegarde de Pokémon Cristal japonais et la
version EverDrive. Tout le reste a été ajouté dans Satoru.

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
  cartouches qui en ont une (bloc de 48 octets au format BGB/VBA-M/mGBA). Le programme Satoru-Multi-Patcher fait de
  même dans une fenêtre (onglet *Saves*).
- **Cartouches repro sans pile** : le build séparé `satoru_batteryless_carts.gba` garde la SRAM de la GBA
  aussi dans la flash ROM de la cartouche et la recopie à l'allumage. Il écrit à l'ouverture et à la fermeture
  du menu (il demande d'abord : A oui, B non), après une sauvegarde rapide et avec Veille, Redémarrer et
  Quitter, chaque fois seulement si quelque chose a changé. Select+Haut+B à l'allumage démarre sans la
  sauvegarde. Sans puce flash, il sauvegarde comme le build normal. Le code de la flash vient du fork de
  Goomba Color de Lesserkuma.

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
| Horloge | jeux avec horloge seulement (MBC3, HuC-3, TAMA5) : l'horloge du jeu ; la modifier champ par champ, reprendre l'horloge de la cartouche GBA, +1 heure/jour/semaine, remettre à 0, enregistrer (rien n'atteint le jeu avant *Enregistrer*) ; *Utiliser horloge GBA : OUI / NON* |

| Affichage | Rôle |
|---|---|
| Palette | palette des jeux Game Boy (automatique, ou choisie à la main et conservée par jeu ; pages : Gauche/Droite ; *Perso 1-3* : palettes perso, A les modifie) |
| Gamma | luminosité des couleurs |
| Couleurs GBC : GBA / LCD GBC | vives, ou telles que les montre l'écran de la GBC |
| Ecran : Normal / Plein ecran / Plein ecr. 4:3 / Plein ecr. 10:9 | 160x144, 240x160, 213x160 ou 177x160 (voir Ecran plus haut) |
| Plein ecran, ips : Auto / 60 / 30 / 20 / 15 | à quelle fréquence le plein écran dessine une image |
| Plein ecran, pal./ligne : OUI / NON | palettes par ligne en plein écran |
| Palette SGB no : 0-3 | jeux SGB seulement : 1-3 mettent la palette SGB 1-3 à la place de la palette 0 (0 : celle que fixe le jeu) |
| Design | les couleurs du menu : Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic (Haut/Bas en montrent un aussitôt, A le garde, B revient en arrière) |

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
| Bordure Satoru : OUI / NON | une bordure avec le logo Satoru autour de l'image des jeux sans bordure SGB propre (écran normal ; NON par défaut) |

| Hacks de vitesse | Rôle |
|---|---|
| Double vitesse : Pleine / Moitie | *Pleine* : les jeux GBC en double vitesse reçoivent un temps CPU double ; *Moitie* : seuls leurs timers vont au double (moins de temps GBA, le jeu peut ralentir) |
| Hack lignes LCD : NON / Bas / Moyen / Haut | Bas/Moyen/Haut : une boucle qui interroge LY avec `cp n` termine la ligne aussitôt ; chaque lecture de STAT avance le temps de 0, 32 ou 240 points. Les boucles d'attente finissent plus tôt, moins exact. Réglé par jeu à chaque démarrage (quelques jeux l'ont automatiquement), non sauvegardé |
| EWRAM (pas Micro/DS) : Normal / Rapide | RAM de travail de la GBA avec 1 cycle d'attente au lieu de 2 (quelques % plus rapide) ; plante sur GB Micro, DS et DS Lite ; non sauvegardé |
| Acces ROM : Normal / Rapide | ROM de la cartouche avec les cycles d'attente qu'utilisent les jeux (3 et 1, tampon de prefetch activé) au lieu des 4 et 2 de la mise sous tension : 2 à 10 % plus rapide. *Rapide* dès le départ sur les cartouches qui réussissent un test de lecture à l'allumage ; les cartouches trop lentes (SuperCard) restent sur *Normal* ; non sauvegardé |

<p align="center">
  <img src="docs/satoru_display.png" alt="Menu Affichage de Satoru en anglais et en allemand" width="640">
</p>

Les dix designs du menu d'Affichage -> Design (le menu principal dans chacun) :

<p align="center">
  <img src="docs/satoru_designs.png" alt="Les dix designs du menu de Satoru : Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic" width="800">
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
| Mooneye Test Suite | 48/112 |
| Mooneye (wilbertpol) | 17/116 |
| GBMicrotest | 138/513 |
| SameSuite | 2/78 |
| AGE | 1/47 |
| Mealybug Tearoom | 1/35 |
| cgb-acid2 / dmg-acid2 | 0/2 |
| MBC3 tester | 1/1 |
| rtc3test (horloge MBC3) | 1/3 |
| **Total** | **210/916** |

Mesuré avec v0.99-rc1 (210/916, comme v0.91-rc1). v0.12a à v0.9-rc1 : 206/916 ; depuis, intr_timing (Mooneye et wilbertpol), ei_delay_halt (SameSuite) et ei-halt (AGE) passent aussi.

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
(en allemand ; à télécharger et ouvrir dans un navigateur) ou dans la liste ci-dessous :

<details>
<summary><b>Les 1 922 jeux avec leurs résultats</b> (cliquer pour ouvrir ; trouver un jeu avec Ctrl+F / Cmd+F)</summary>

| Jeu | Type | Normal | Plein écran |
|---|---|---|---|
| 10-Pin Bowling (Europa) | CGB | 100,0 % très bien | 99,9 % très bien |
| 102 Dalmatiens a la Rescousse (Frankreich) | CGB | 99,1 % très bien | 97,3 % bien |
| 102 Dalmatiner (Deutschland) | CGB | 99,1 % très bien | 97,3 % bien |
| 2097 ROM Pack II (USA) (Test Program) | DMG | 100,0 % très bien | 100,0 % très bien |
| 2440 ROM Pack (USA) (Test Program) | DMG | 100,0 % très bien | 100,0 % très bien |
| 2nd Space (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % très bien | 100,0 % très bien |
| 3 Choume no Tama - Tama and Friends - 3 Choume Obake Panic!! (Japan) | DMG | 100,0 % très bien | 98,4 % très bien |
| 3D Pocket Pool (Europa) | CGB | 81,0 % jouable | 68,4 % limité |
| 4 in 1 (Europa) (4B-001, Sachen-Commin) (Unl) | DMG | 100,0 % très bien | 89,2 % jouable |
| 4 in 1 (Europa) (4B-002, Sachen) (Unl) | DMG | 100,0 % très bien | 100,0 % très bien |
| 4 in 1 (Europa) (4B-004, Sachen-Commin) (Unl) | DMG | 100,0 % très bien | 100,0 % très bien |
| 4 in 1 (Europa) (4B-005, Sachen-Commin) (Unl) | DMG | 100,0 % très bien | 100,0 % très bien |
| 4 in 1 (Europa) (4B-006, Sachen) (Unl) | DMG | 100,0 % très bien | 99,8 % très bien |
| 4 in 1 (Europa) (4B-007, Sachen) (Unl) | DMG | 100,0 % très bien | 99,5 % très bien |
| 4 in 1 (Europa) (4B-008, Sachen) (Unl) | DMG | 100,0 % très bien | 99,4 % très bien |
| 4 in 1 (Europa) (4B-009, Sachen) (Unl) | DMG | 100,0 % très bien | 100,0 % très bien |
| 4 in 1 (Europa) (Zh, En) (4B-003, Sachen-Commin) (Unl) | DMG | 100,0 % très bien | 99,6 % très bien |
| 4-in-1 Funpak (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| 4-in-1 Funpak (USA/Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| 4-in-1 Funpak Vol II (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| 4x4 World Trophy (Europa) | CGB | 100,1 % très bien | 87,6 % jouable |
| 8-in-1 (Sachen) [C] | CGB | 100,1 % très bien | 96,2 % bien |
| A-Force (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % très bien | 99,8 % très bien |
| Ace Striker (Japan) | DMG | 100,2 % très bien | 88,9 % jouable |
| Addams Family, The (Europa) | DMG | 100,0 % très bien | 99,4 % très bien |
| Addams Family, The (Japan) | DMG | 100,0 % très bien | 99,4 % très bien |
| Addams Family, The (USA) | DMG | 100,1 % très bien | 88,6 % jouable |
| Addams Family, The - Pugsley's Scavenger Hunt (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Adventure Island (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Adventure Island II (USA/Europa) | DMG | 100,2 % très bien | 100,1 % très bien |
| Adventures of Lolo (USA) | SGB | 99,8 % très bien | 99,8 % très bien |
| Adventures of Pinocchio, The (USA) | DMG | 100,1 % très bien | 100,1 % très bien |
| Adventures of Rocky and Bullwinkle and Friends, The (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Adventures of Star Saver, The (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| The Adventures of the Smurfs (Europa) | CGB | 82,8 % jouable | 84,1 % jouable |
| Aero Star (Japan) | DMG | 100,0 % très bien | 99,4 % très bien |
| Aero Star (USA) | DMG | 100,0 % très bien | 99,4 % très bien |
| After Burst (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Agro Soar (Australia) | DMG | 100,0 % très bien | 100,0 % très bien |
| Aguri Suzuki F-1 Super Driving (Japan) | DMG | 100,0 % très bien | 97,3 % bien |
| Ah Harimanada (Japan) | DMG | 101,5 % très bien | 100,9 % très bien |
| Akazukin Cha Cha (Japan) | SGB | 100,0 % très bien | 97,9 % bien |
| Akumajou Dracula - Shikkokutaru Zensoukyoku (Japan) | SGB | 100,0 % très bien | 99,8 % très bien |
| Akumajou Special - Boku Dracula-kun (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Aladdin (Europa) | CGB | 84,2 % jouable | 72,1 % limité |
| Aladdin (SGB Enhanced) (Europa) | SGB | 100,0 % très bien | 99,1 % très bien |
| Aladdin (USA) | SGB | 100,0 % très bien | 99,1 % très bien |
| Aladdin (Welt) (Disney Classic Games) (SGB Enhanced) | SGB | 100,0 % très bien | 99,1 % très bien |
| Alfred Chicken (Europa) | DMG | 100,0 % très bien | 97,1 % bien |
| Alfred Chicken (Japan) | SGB | 100,0 % très bien | 99,5 % très bien |
| Alfred Chicken (USA) | DMG | 100,0 % très bien | 97,2 % bien |
| Alfreds Adventure (Europa) | CGB | 95,2 % bien | 93,0 % bien |
| Alice in Wonderland (Europa) | CGB | 98,8 % très bien | 92,2 % bien |
| Alien 3 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Alien 3 (USA/Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Alien Olympics 2044 AD (USA) | DMG | 100,0 % très bien | 87,8 % jouable |
| Alien vs Predator (Japan) | DMG | 100,0 % très bien | 99,7 % très bien |
| Alien vs Predator - The Last of His Clan (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| All Star Tennis 2000 (USA) | CGB | 100,0 % très bien | 99,9 % très bien |
| All-Star Baseball '99 (USA) | DMG | 100,2 % très bien | 99,5 % très bien |
| Alleyway (Welt) | DMG | 100,0 % très bien | 100,0 % très bien |
| Alone in the Dark - The New Nightmare (Europa) | CGB | 63,6 % limité | 53,7 % à peine jouable |
| Altered Space (Europa) | DMG | 100,4 % très bien | 94,5 % bien |
| Altered Space (Japan) | DMG | 100,4 % très bien | 94,7 % bien |
| Altered Space (USA) | DMG | 100,5 % très bien | 94,7 % bien |
| Amazing Penguin (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Amazing Spider-Man 2, The (USA/Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Amazing Spider-Man 3, The - Invasion of the Spider-Slayers (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| Amazing Spider-Man, The (USA/Europa) | DMG | 100,1 % très bien | 100,1 % très bien |
| Amazing Tater (USA) | DMG | 100,0 % très bien | 99,2 % très bien |
| America Oudan Ultra Quiz (Japan) | DMG | 100,5 % très bien | 100,5 % très bien |
| America Oudan Ultra Quiz Part 2 (Japan) | DMG | 100,3 % très bien | 100,2 % très bien |
| America Oudan Ultra Quiz Part 2 (Japan) (Rev 1) | DMG | 100,3 % très bien | 100,2 % très bien |
| America Oudan Ultra Quiz Part 3 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| America Oudan Ultra Quiz Part 4 (Japan) | DMG | 100,3 % très bien | 99,9 % très bien |
| Amida (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Animal Breeder (Japan) | SGB | 100,0 % très bien | 99,3 % très bien |
| Animal Breeder 2 (Japan) | SGB | 99,9 % très bien | 96,2 % bien |
| Animaniacs (SGB Enhanced) (Europa) | SGB | 100,0 % très bien | 100,0 % très bien |
| Animaniacs (USA) | SGB | 100,0 % très bien | 100,0 % très bien |
| Another Bible (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Anpfiff - Der RTL Fussball-Manager (Deutschland) | CGB | 93,4 % bien | 90,8 % jouable |
| Ant Soldiers (Sachen) | DMG | 100,0 % très bien | 99,5 % très bien |
| Antz (Europa) | CGB | 100,0 % très bien | 100,0 % très bien |
| Antz Racing (Europa) | CGB | 99,1 % très bien | 82,5 % jouable |
| Antz World Sportz (Europa) | CGB | 92,1 % bien | 94,1 % bien |
| Aoki Densetsu Shoot! (Japan) | SGB | 100,0 % très bien | 99,6 % très bien |
| Arctic Zone (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % très bien | 100,0 % très bien |
| Aretha (Japan) | DMG | 100,1 % très bien | 98,2 % très bien |
| Aretha II (Japan) | DMG | 97,9 % bien | 90,9 % jouable |
| Aretha III (Japan) | DMG | 90,4 % jouable | 78,6 % limité |
| Armorines - Project S.W.A.R.M. (Europa) | CGB | 96,9 % bien | 83,8 % jouable |
| Asterix & Obelix (SGB Enhanced) (S) | SGB | 99,9 % très bien | 99,8 % très bien |
| Asterix & Obelix Contre Cesar (Europa) | CGB | 100,3 % très bien | 94,1 % bien |
| Asterix (Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Asterix - Search for Dogmatix (Europa) | CGB | 100,0 % très bien | 96,2 % bien |
| Asteroids & Missile Command (USA) | SGB | 100,0 % très bien | 99,9 % très bien |
| Asteroids (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Astro Rabby (Japan) | DMG | 100,3 % très bien | 100,3 % très bien |
| Atlantis - The Lost Empire (Europa, En/Es/It) | CGB | 99,2 % très bien | 84,3 % jouable |
| Atlantis - The Lost Empire (Europa, Fr/De/Nl) | CGB | 99,2 % très bien | 84,2 % jouable |
| Atomic Punk (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Attack of the Killer Tomatoes (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Attack of the Killer Tomatoes (USA) | DMG | 100,2 % très bien | 98,1 % très bien |
| Austin Powers - Oh Behave (Europa) | CGB | 73,8 % limité | 67,0 % limité |
| Austin Powers - Welcome to My Underground Lair (Europa) | CGB | 82,7 % jouable | 76,3 % limité |
| Avenging Spirit (USA) | DMG | 100,0 % très bien | 99,6 % très bien |
| Ayakashi no Shiro (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Azure Dreams (Europa) | CGB | 96,9 % bien | 91,6 % jouable |
| B.C. Kid (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| B.C. Kid 2 (Europa) | SGB | 100,1 % très bien | 99,7 % très bien |
| Babe and Friends (Europa) | CGB | 99,9 % très bien | 99,4 % très bien |
| Baby Felix - Halloween (Europa) | CGB | 99,0 % très bien | 96,4 % bien |
| Baby T-Rex (Europa) | DMG | 100,0 % très bien | 99,7 % très bien |
| Backgammon (Europa) | CGB | 100,1 % très bien | 100,0 % très bien |
| Bakenou TV '94 (Japan) | SGB | 100,5 % très bien | 100,3 % très bien |
| Bakenou V3 (Japan) | DMG | 99,6 % très bien | 99,5 % très bien |
| Balloon Kid (USA/Europa) | DMG | 100,0 % très bien | 99,3 % très bien |
| Bamse (Sw) | DMG | 100,1 % très bien | 99,7 % très bien |
| Banishing Racer (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Barbie - Chasse au Tresor Sous-marine (Frankreich) | CGB | 80,3 % jouable | 66,0 % limité |
| Barbie - Game Girl (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| Barbie - Meeresabenteuer (Deutschland) | CGB | 80,3 % jouable | 66,0 % limité |
| Barbie - Ocean Discovery (Europa) | CGB | 80,3 % jouable | 65,9 % limité |
| Barbie - Pet Rescue (Europa) | CGB | 92,3 % bien | 88,4 % jouable |
| Barca Total 2000 (Europa) | CGB | 98,6 % très bien | 89,2 % jouable |
| Bart no Survival Camp (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Baseball (Welt) | DMG | 100,1 % très bien | 97,7 % bien |
| Baseball Kids (Japan) | DMG | 100,1 % très bien | 99,3 % très bien |
| Bases Loaded (USA) | DMG | 100,1 % très bien | 99,3 % très bien |
| Bataille Navale (Frankreich) | DMG | 100,3 % très bien | 100,3 % très bien |
| Batman - Return of the Joker (Japan) | DMG | 100,0 % très bien | 97,1 % bien |
| Batman - Return of the Joker (USA) | DMG | 100,0 % très bien | 97,1 % bien |
| Batman - The Animated Series (USA) | DMG | 100,0 % très bien | 99,8 % très bien |
| Batman - The Video Game (Welt) | DMG | 100,0 % très bien | 99,8 % très bien |
| Batman Forever (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Batman Forever (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Batman of the Future - Return of the Joker (Europa) | CGB | 88,2 % jouable | 78,6 % limité |
| Battle Arena Toshinden (Europa) [512-Byte-Kopierer-Header entfernt] | DMG | 99,9 % très bien | 97,3 % bien |
| Battle Arena Toshinden (Japan) | SGB | 99,9 % très bien | 95,6 % bien |
| Battle Arena Toshinden (USA) | SGB | 99,9 % très bien | 91,4 % jouable |
| Battle Bull (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Battle Bull (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Battle Crusher (Japan) | SGB | 100,0 % très bien | 90,0 % jouable |
| Battle Dodge Ball (Japan) | DMG | 100,1 % très bien | 99,7 % très bien |
| Battle of Kingdom (Japan) | DMG | 100,0 % très bien | 99,1 % très bien |
| Battle of Olympus, The (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Battle Pingpong (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Battle Space (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Battle Unit Zeoth (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Battle Unit Zeoth (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Battle Zone & Super Breakout (USA) | SGB | 100,1 % très bien | 89,1 % jouable |
| BattleCity (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Battleship (USA) | DMG | 102,4 % très bien | 98,5 % très bien |
| BattleTanx (Europa) | CGB | 99,6 % très bien | 99,3 % très bien |
| Battletoads (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Battletoads (USA) | DMG | 100,0 % très bien | 99,6 % très bien |
| Battletoads Double Dragon - The Ultimate Team (Europa) | DMG | 100,0 % très bien | 99,4 % très bien |
| Battletoads Double Dragon - The Ultimate Team (USA) | DMG | 100,2 % très bien | 92,8 % bien |
| Battletoads in Ragnarok's World (Europa) | DMG | 100,0 % très bien | 97,2 % bien |
| Battletoads in Ragnarok's World (USA) | DMG | 100,0 % très bien | 97,2 % bien |
| Beach Volleyball (Japan) | SGB | 100,1 % très bien | 99,7 % très bien |
| Beachn Ball (Europa) | CGB | 98,0 % très bien | 91,3 % jouable |
| Beast Fighter (Asia) (Unl) | DMG | 100,0 % très bien | 99,4 % très bien |
| Beast Fighter (Asia) (Unl) [b] | DMG | 100,0 % très bien | 99,4 % très bien |
| Beauty and the Beast - A Board Game Adventure (Europa) | CGB | 93,2 % bien | 91,1 % jouable |
| Beavis and Butthead (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| Beethoven's 2nd (USA) | SGB | 100,0 % très bien | 88,0 % jouable |
| Beetlejuice (USA) | DMG | 100,0 % très bien | 98,5 % très bien |
| Benjamin Bluemchen - Ein Verrueckter Tag im Zoo (Deutschland) | CGB | 99,0 % très bien | 95,7 % bien |
| Berlitz French Language Translator (USA) | DMG | 100,2 % très bien | 100,2 % très bien |
| Berlitz Spanish Language Translator (USA) | DMG | 100,2 % très bien | 100,2 % très bien |
| Berutomo Kurabu (Japan) | SGB | 101,4 % très bien | 101,2 % très bien |
| Best of the Best - Championship Karate (Europa) | DMG | 100,0 % très bien | 93,0 % bien |
| Best of the Best - Championship Karate (USA) | DMG | 100,0 % très bien | 93,1 % bien |
| Bibi Blocksberg - Im Bann der Hexenkugel (Deutschland) | CGB | 100,0 % très bien | 98,9 % très bien |
| Bibi und Tina - Fohlen Felix in Gefahr (Deutschland) | CGB | 99,9 % très bien | 94,3 % bien |
| Bikkuri Nekketsu Shinkiroku! - Dokodemo Kin Medal (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Bill & Ted's Excellent Gameboy Adventure (USA/Europa) | DMG | 100,1 % très bien | 100,1 % très bien |
| Bill Elliott's NASCAR Fast Tracks (USA) | DMG | 98,2 % très bien | 97,6 % bien |
| Bionic Battler (USA) | DMG | 100,1 % très bien | 100,0 % très bien |
| Bionic Commando (Europa) | DMG | 100,0 % très bien | 99,6 % très bien |
| Bionic Commando (Japan) | DMG | 100,0 % très bien | 99,3 % très bien |
| Bionic Commando (USA) | DMG | 100,0 % très bien | 99,3 % très bien |
| Bionic Commando - Elite Forces (USA/Australien) | CGB | 98,7 % très bien | 98,6 % très bien |
| Bishoujo Senshi Sailor Moon (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Bishoujo Senshi Sailor Moon R (Japan) | DMG | 100,5 % très bien | 99,9 % très bien |
| Black Bass - Lure Fishing (USA) | DMG | 101,4 % très bien | 101,4 % très bien |
| Black Forest Tale (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % très bien | 100,0 % très bien |
| Blades of Steel (Europa) | DMG | 100,0 % très bien | 96,8 % bien |
| Blades of Steel (USA) | DMG | 100,0 % très bien | 96,8 % bien |
| Blaster Master Boy (USA) | DMG | 100,0 % très bien | 99,6 % très bien |
| Blaster Master Jr. (Europa) | DMG | 100,0 % très bien | 99,6 % très bien |
| Block Kuzushi GB (Japan) | SGB | 100,3 % très bien | 100,2 % très bien |
| Blodia (Japan) | DMG | 100,3 % très bien | 100,3 % très bien |
| Blues Brothers, The (USA) | DMG | 100,2 % très bien | 100,2 % très bien |
| Blues Brothers, The - Jukebox Adventure (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Bo Jackson Hit and Run (USA) | DMG | 100,2 % très bien | 100,2 % très bien |
| Bob the Builder - Fix It Fun (Europa, En/Fr/De/Es/Nl) | CGB | 99,4 % très bien | 87,3 % jouable |
| Bob the Builder - Fix it Fun (Europa, En/Fr/It) | CGB | 99,4 % très bien | 87,2 % jouable |
| Bob the Builder - Fix it Fun (Europa, En/Sv/No/Da/Fi) | CGB | 99,4 % très bien | 87,4 % jouable |
| Boggle Plus (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Bokujou Monogatari GB (Japan) | SGB | 100,0 % très bien | 99,2 % très bien |
| Bokujou Monogatari GB (Japan) (SGB Enhanced) (NP) | SGB | 100,0 % très bien | 99,8 % très bien |
| Bokujou Monogatari GB (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 99,2 % très bien |
| Bomb Disposer (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % très bien | 99,8 % très bien |
| Bomb Jack (USA) | DMG | 100,1 % très bien | 100,1 % très bien |
| Bomber Boy (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Bomber King - Scenario 2 (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Bomberman Collection (Japan) | SGB | 100,0 % très bien | 99,8 % très bien |
| Bomberman GB (Japan) | SGB | 100,2 % très bien | 100,1 % très bien |
| Bomberman GB (USA) | SGB | 99,7 % très bien | 98,9 % très bien |
| Bomberman GB 2 (Japan) | SGB | 99,7 % très bien | 99,0 % très bien |
| Bomberman GB 3 (Japan) | SGB | 100,2 % très bien | 99,8 % très bien |
| Bomberman Quest (Europa) | CGB | 99,6 % très bien | 97,5 % bien |
| Bonk's Adventure (USA) | DMG | 100,0 % très bien | 99,2 % très bien |
| Bonk's Revenge (USA) | SGB | 100,1 % très bien | 99,7 % très bien |
| Booby Boys (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Boomer's Adventure in ASMIK World (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Boomer's Adventure in ASMIK World (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Boomer's Adventure in ASMIK World 2 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Boulder Dash (Japan) | DMG | 100,1 % très bien | 93,9 % bien |
| Boulder Dash (USA) | DMG | 100,1 % très bien | 94,7 % bien |
| Boxing (Japan) | DMG | 100,3 % très bien | 99,8 % très bien |
| Boxxle (USA) | DMG | 100,2 % très bien | 100,2 % très bien |
| Boxxle (USA/Europa) (Rev 1) | DMG | 100,2 % très bien | 100,0 % très bien |
| Boxxle 2 (USA) | DMG | 100,1 % très bien | 100,0 % très bien |
| Boy and His Blob, A - The Rescue of Princess Blobette (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Boy and His Blob, A - The Rescue of Princess Blobette (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Brain Bender (Europa) | DMG | 100,0 % très bien | 99,5 % très bien |
| Brain Drain (Europa) | SGB | 100,1 % très bien | 100,0 % très bien |
| Brain Drain (Japan) | SGB | 100,1 % très bien | 100,0 % très bien |
| Brain Drain (USA) | SGB | 100,1 % très bien | 100,0 % très bien |
| Brainbender (USA) | DMG | 100,0 % très bien | 99,5 % très bien |
| Bram Stoker's Dracula (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| BreakThru! (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Bubble Bobble (Europa) | CGB | 100,1 % très bien | 99,9 % très bien |
| Bubble Bobble (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Bubble Bobble (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Bubble Bobble Jr. (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Bubble Bobble Part 2 (USA/Europa) | DMG | 100,0 % très bien | 99,6 % très bien |
| Bubble Ghost (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Bubble Ghost (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Bubsy 2 (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Bubsy 2 (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Bugs Bunny & Lola Bunny - Operation Carrots (Europa) | CGB | 100,1 % très bien | 95,1 % bien |
| Bugs Bunny (USA) | DMG | 100,1 % très bien | 98,6 % très bien |
| Bugs Bunny - Crazy Castle 4 (Europa) | CGB | 98,8 % très bien | 95,6 % bien |
| Bugs Bunny - Crazy Castle II (USA) | DMG | 101,8 % très bien | 100,7 % très bien |
| Bugs Bunny Collection (Japan) | SGB | 100,1 % très bien | 100,1 % très bien |
| Bugs Bunny Collection (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,1 % très bien | 100,1 % très bien |
| Bugs Bunny et le Chateau des Catastrophes (Frankreich) | CGB | 98,8 % très bien | 95,6 % bien |
| A Bugs Life (Europa) | CGB | 98,9 % très bien | 97,7 % bien |
| Bundesliga Stars 2001 (Deutschland) | CGB | 86,1 % jouable | 79,5 % limité |
| Burai Fighter Deluxe (Japan) | DMG | 100,0 % très bien | 99,2 % très bien |
| Burai Fighter Deluxe (USA/Europa) | DMG | 100,1 % très bien | 96,5 % bien |
| BurgerTime Deluxe (Welt) | DMG | 100,4 % très bien | 100,3 % très bien |
| Burning Paper (Japan) | DMG | 100,0 % très bien | 99,7 % très bien |
| Bust-A-Move 2 - Arcade Edition (USA) | DMG | 100,2 % très bien | 99,5 % très bien |
| Bust-A-Move 3 DX (USA) | DMG | 100,2 % très bien | 100,1 % très bien |
| Buster Brothers (USA) | DMG | 100,1 % très bien | 90,7 % jouable |
| Buzz Lightyear of Star Command (Deutschland) | CGB | 97,1 % bien | 97,7 % bien |
| Ca Da (Japan) | DMG | 100,0 % très bien | 99,5 % très bien |
| Cadillac II (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Caesars Palace (Europa) | DMG | 100,2 % très bien | 100,2 % très bien |
| Caesars Palace (Japan) | DMG | 100,6 % très bien | 100,6 % très bien |
| Caesars Palace (Rev 1) (USA) | DMG | 100,6 % très bien | 100,6 % très bien |
| Caesars Palace (USA) | DMG | 100,6 % très bien | 100,6 % très bien |
| Cannon Fodder (Europa) | CGB | 84,0 % jouable | 76,4 % limité |
| Capcom Quiz (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Captain America and the Avengers (USA) | DMG | 100,1 % très bien | 99,2 % très bien |
| Captain Knick-Knack (Sachen) | DMG | 157,1 % très bien | 122,2 % très bien |
| Captain Tsubasa (Japan) | SGB | 102,5 % très bien | 89,2 % jouable |
| Captain Tsubasa VS (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Card Game (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Carl Lewis Athletics 2000 (Europa) | CGB | 98,2 % très bien | 95,3 % bien |
| Carmageddon (Deutschland) | CGB | 99,1 % très bien | 97,1 % bien |
| Casino Funpak (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Casper (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Casper (Europa, En/Es/It) | CGB | 99,6 % très bien | 98,0 % très bien |
| Casper (Europa, En/Fr/De) | CGB | 99,6 % très bien | 98,0 % très bien |
| Casper (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Castelian (Europa) | DMG | 100,0 % très bien | 99,7 % très bien |
| Castelian (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| Castle Quest (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Castlevania - Legends (USA) | SGB | 100,0 % très bien | 99,9 % très bien |
| Castlevania - The Adventure (USA) (Castlevania Anniversary Collection) | DMG | 100,0 % très bien | 99,9 % très bien |
| Castlevania Adventure, The (Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Castlevania Adventure, The (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Castlevania II - Belmont's Revenge (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Castlevania II - Belmont's Revenge (USA/Europa) (Castlevania Anniversary Collection) | DMG | 100,0 % très bien | 99,9 % très bien |
| Catrap (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Catwoman (Europa) | CGB | 99,7 % très bien | 98,6 % très bien |
| Catz - Your Virtual Petz Palz (Europa) | CGB | 79,8 % limité | 72,2 % limité |
| Cave Noire (Japan) | DMG | 100,3 % très bien | 100,3 % très bien |
| Centipede (Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Centipede (Europa) | CGB | 100,0 % très bien | 97,2 % bien |
| Centipede (USA) | DMG | 100,0 % très bien | 99,8 % très bien |
| Chacha Maru Panic (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Chachamaru Boukenki 3 - Abyss no Tou (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Chalvo 55 - Super Puzzle Action (Japan) | DMG | 100,9 % très bien | 99,5 % très bien |
| Championship Pool (USA) | DMG | 100,1 % très bien | 99,4 % très bien |
| Chase H.Q. (Japan) | DMG | 100,0 % très bien | 87,5 % jouable |
| Chase H.Q. (USA) | DMG | 100,0 % très bien | 97,9 % bien |
| Chase H.Q. - Secret Police (USA) | CGB | 100,1 % très bien | 100,0 % très bien |
| Chessmaster, The (Europa) | DMG | 100,8 % très bien | 100,5 % très bien |
| Chessmaster, The (Japan) | DMG | 100,8 % très bien | 100,5 % très bien |
| Chessmaster, The (USA) (Rev 1) | DMG | 100,2 % très bien | 100,2 % très bien |
| Chessmaster, The (USA/Europa) | DMG | 100,2 % très bien | 100,2 % très bien |
| Chibi Maruko-chan - Maruko Deluxe Gekijou (Japan) | SGB | 100,1 % très bien | 94,0 % bien |
| Chibi Maruko-chan - Okozukai Daisakusen (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Chibi Maruko-chan 2 - Deluxe Maruko World (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Chibi Maruko-chan 3 - Mezase! Game Taishou no Maki (Japan) | DMG | 100,0 % très bien | 98,0 % très bien |
| Chibi Maruko-chan 4 - Kore ga Nippon dayo! Ouji-sama (Japan) | DMG | 100,0 % très bien | 95,6 % bien |
| Chiki Chiki Tengoku (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Chiki Race (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Choplifter II (Japan) | DMG | 100,0 % très bien | 98,6 % très bien |
| Choplifter II - Rescue & Survive (Europa) | DMG | 100,0 % très bien | 98,6 % très bien |
| Choplifter II - Rescue & Survive (USA) | DMG | 100,0 % très bien | 98,6 % très bien |
| Choplifter III (Europa) | DMG | 100,0 % très bien | 91,6 % jouable |
| Chuck Rock (USA) | DMG | 100,0 % très bien | 99,6 % très bien |
| Chuugaku Eijukugo 350 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Chuugaku Eitango 1700 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Cliffhanger (USA/Europa) | DMG | 100,1 % très bien | 98,5 % très bien |
| Colin McRae Rally (Europa) | CGB | 91,8 % jouable | 70,6 % limité |
| Collection Pocket (Japan) | SGB | 100,1 % très bien | 100,0 % très bien |
| College Slam (USA) | DMG | 100,1 % très bien | 85,7 % jouable |
| Command Master (Japan) | CGB | 80,3 % jouable | 72,0 % limité |
| Contra (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Contra (Welt) (Contra Anniversary Collection) | DMG | 100,1 % très bien | 100,1 % très bien |
| Contra - The Alien Wars (USA) | SGB | 100,1 % très bien | 97,5 % bien |
| Contra Spirits (Japan) | SGB | 100,1 % très bien | 97,6 % bien |
| Cool Ball (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Cool Bricks (Europa) | CGB | 96,9 % bien | 95,9 % bien |
| Cool Hand (Europa) | DMG | 100,0 % très bien | 94,5 % bien |
| Cool Hand (Europa) | CGB | 99,5 % très bien | 98,1 % très bien |
| Cool Hand (Fr/De) (Europa) | DMG | 100,0 % très bien | 94,6 % bien |
| Cool Spot (Europa) | DMG | 100,0 % très bien | 99,7 % très bien |
| Cool Spot (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| Cool World (USA) | DMG | 99,9 % très bien | 99,0 % très bien |
| Cosmo Tank (Japan) | DMG | 100,7 % très bien | 95,6 % bien |
| Cosmo Tank (USA) | DMG | 100,4 % très bien | 99,4 % très bien |
| Crayon Shin-Chan (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Crayon Shin-Chan 2 (Japan) | DMG | 100,1 % très bien | 98,8 % très bien |
| Crayon Shin-Chan 3 - Ora no Gokigen Athletic (Japan) | DMG | 100,0 % très bien | 98,7 % très bien |
| Crayon Shin-Chan 4 (Japan) | SGB | 100,3 % très bien | 99,1 % très bien |
| Crayon Shin-Chan 5 (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Crazy Bikers (Europa) | CGB | 94,6 % bien | 86,1 % jouable |
| Crazy Burger (Sachen) | DMG | 100,1 % très bien | 94,6 % bien |
| Croc (USA/Europa) | CGB | 99,7 % très bien | 87,0 % jouable |
| Croc 2 (USA/Europa) | CGB | 99,8 % très bien | 97,1 % bien |
| Cross Country Racing (Europa) | CGB | 98,7 % très bien | 98,4 % très bien |
| Crystal Clear | CGB | 100,0 % très bien | 99,9 % très bien |
| Crystal Quest (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Cult Jump (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Cult Master - Ultraman ni Miserarete (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Cutthroat Island (USA) | DMG | 100,0 % très bien | 99,8 % très bien |
| Cyber Formula GPX (Japan) | DMG | 100,0 % très bien | 93,0 % bien |
| Cyraid (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Daedalean Opus (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Daffy Duck (SGB Enhanced) (USA/Europa) | SGB | 100,2 % très bien | 98,9 % très bien |
| Daffy Duck - The Marvin Missions (Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Daffy Duck - The Marvin Missions (Japan) | SGB | 100,0 % très bien | 98,7 % très bien |
| Dai-2-Ji Super Robot Taisen G (Deutschland) | SGB | 88,8 % jouable | 87,2 % jouable |
| Daikatana (Europa, En/Fr/It) | CGB | 99,0 % très bien | 97,5 % bien |
| Daikatana (Europa, Fr/De/Es) | CGB | 99,1 % très bien | 97,6 % bien |
| Daisenryaku (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Dan Laser (Sachen) | DMG | 100,0 % très bien | 100,0 % très bien |
| Darkman (USA) | DMG | 100,0 % très bien | 95,3 % bien |
| Darkwing Duck (Deutschland) | DMG | 100,1 % très bien | 99,0 % très bien |
| Darkwing Duck (Europa) | DMG | 100,1 % très bien | 98,8 % très bien |
| Darkwing Duck (S) | DMG | 100,1 % très bien | 98,9 % très bien |
| Darkwing Duck (USA) | DMG | 100,1 % très bien | 98,9 % très bien |
| Daruman Busters (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Das Geheimnis der Happy Hippo-Insel (Deutschland) | CGB | 74,5 % limité | 61,8 % limité |
| David Beckham Soccer (Europa) | CGB | 95,0 % bien | 93,9 % bien |
| Days of Thunder (USA) | DMG | 100,2 % très bien | 97,2 % bien |
| Dead Heat Scramble (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Dead Heat Scramble (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Deadly Skies (Europa) | CGB | 55,4 % à peine jouable | 50,4 % à peine jouable |
| Deep - Final Mission (Sachen) | DMG | 100,0 % très bien | 97,6 % bien |
| Defender-Joust (USA) | SGB | 100,0 % très bien | 99,7 % très bien |
| Deja Vu I & II - The Casebooks of Ace Harding (Europa, En/Fr) | CGB | 100,0 % très bien | 99,5 % très bien |
| Deja Vu I & II - The Casebooks of Ace Harding (Europa, Fr/De) | CGB | 99,9 % très bien | 99,5 % très bien |
| Denki Blocks (Europa) | CGB | 96,4 % bien | 93,2 % bien |
| Dennis (Europa) | DMG | 100,0 % très bien | 99,4 % très bien |
| Dennis the Menace (USA) | DMG | 100,0 % très bien | 99,4 % très bien |
| Densha de Go! (Unl) | CGB | 97,9 % bien | 97,8 % bien |
| Der Koenig der Loewen - Simbas grosses Abenteuer (Deutschland) | CGB | 99,2 % très bien | 84,0 % jouable |
| Desert Strike - Return to the Gulf (Europa) | SGB | 99,9 % très bien | 93,6 % bien |
| Desert Strike - Return to the Gulf (USA) | SGB | 99,9 % très bien | 93,6 % bien |
| Dexterity (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Dick Tracy (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Die Maus - Verrueckte Olympiade (Deutschland) | CGB | 90,9 % jouable | 80,5 % jouable |
| Die Monster AG (Deutschland) | CGB | 99,4 % très bien | 89,4 % jouable |
| Die Original Moorhuhn Jagd (Deutschland) | CGB | 92,4 % bien | 85,8 % jouable |
| Dig Dug (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Dig Dug (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Dino Breeder (Japan) | SGB | 100,1 % très bien | 95,2 % bien |
| Dino Breeder (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,2 % très bien | 97,4 % bien |
| Dino Breeder 2 (Japan) | SGB | 100,2 % très bien | 96,1 % bien |
| Dinosaur (Europa) | CGB | 98,3 % très bien | 93,6 % bien |
| Dinosaurus (USA) | CGB | 99,5 % très bien | 98,6 % très bien |
| Dirty Racing (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Disney's Mulan (USA) | SGB | 100,0 % très bien | 92,5 % bien |
| Disneys Tarzan (Deutschland) | CGB | 98,6 % très bien | 89,7 % jouable |
| Diva Starz (Deutschland) | CGB | 92,7 % bien | 87,4 % jouable |
| Diva Starz (Europa) | CGB | 83,1 % jouable | 73,7 % limité |
| Diva Starz (Frankreich) | CGB | 92,6 % bien | 86,4 % jouable |
| DMG Gariba Boui (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Dodge Ball (Japan) | DMG | 100,1 % très bien | 96,6 % bien |
| Dodge Boy (Japan) | DMG | 100,1 % très bien | 85,0 % jouable |
| Dodge Danpei (Japan) | DMG | 100,0 % très bien | 95,3 % bien |
| Dogz - Your Virtual Petz Palz (Europa) | CGB | 79,7 % limité | 72,9 % limité |
| Donald Duck - Goin Quackers (Europa) | CGB | 99,2 % très bien | 95,5 % bien |
| Donald Duck in Maui Mallard (USA) | DMG | 100,1 % très bien | 97,2 % bien |
| Donkey Kong (SGB Enhanced) (UJ) | SGB | 100,3 % très bien | 96,1 % bien |
| Donkey Kong (Welt) (Rev 1) (SGB Enhanced) | SGB | 100,3 % très bien | 98,8 % très bien |
| Donkey Kong Country (USA/Europa) | CGB | 99,2 % très bien | 98,4 % très bien |
| Donkey Kong Land (Japan) | SGB | 100,1 % très bien | 99,6 % très bien |
| Donkey Kong Land (USA) | SGB | 100,0 % très bien | 92,4 % bien |
| Donkey Kong Land 2 (USA/Europa) | SGB | 100,0 % très bien | 99,6 % très bien |
| Donkey Kong Land III (Rev 1) (SGB Enhanced) (USA/Europa) | SGB | 100,0 % très bien | 99,6 % très bien |
| Donkey Kong Land III (USA) | SGB | 100,0 % très bien | 99,6 % très bien |
| Doraemon (Japan) | DMG | 100,0 % très bien | 99,7 % très bien |
| Doraemon 2 (Japan) | DMG | 100,6 % très bien | 100,3 % très bien |
| Doraemon DX 10 (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Doraemon Kart (Japan) | SGB | 100,0 % très bien | 87,3 % jouable |
| Doraemon no Study Boy 1 - Shou 1 Kokugo Kanji (Japan) | DMG | 100,3 % très bien | 100,3 % très bien |
| Doraemon no Study Boy 2 - Shou 1 Sansuu Keisan (Japan) | DMG | 100,3 % très bien | 100,3 % très bien |
| Doraemon no Study Boy 3 - Ku Ku Master (Japan) | DMG | 100,3 % très bien | 100,0 % très bien |
| Doraemon no Study Boy 4 - Shou ni Kokugo Kanji (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Doraemon no Study Boy 5 - Shou 2 Sansuu Keisan (Japan) | DMG | 101,0 % très bien | 101,0 % très bien |
| Doraemon no Study Boy 6 - Gakushuu Kanji Master 1006 (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Double Dragon (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Double Dragon (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Double Dragon 2 (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Double Dragon 3 (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Double Dribble - 5 on 5 (USA) | DMG | 100,0 % très bien | 95,0 % bien |
| Double Yakuman (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Double Yakuman 2 (Japan) | DMG | 100,7 % très bien | 100,3 % très bien |
| Double Yakuman Jr (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Doug - Le Grande Aventure (Frankreich) | CGB | 96,3 % bien | 96,5 % bien |
| Dougs Big Game (Deutschland) | CGB | 96,3 % bien | 96,3 % bien |
| Dougs Big Game (Europa) | CGB | 95,0 % bien | 94,8 % bien |
| Dr. Franken (Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Dr. Franken (Japan) | DMG | 100,4 % très bien | 99,2 % très bien |
| Dr. Franken (USA) | DMG | 100,4 % très bien | 99,2 % très bien |
| Dr. Franken II (USA/Europa) | DMG | 100,0 % très bien | 99,3 % très bien |
| Dr. Mario (Welt) | DMG | 100,0 % très bien | 100,0 % très bien |
| Dr. Mario (Welt) (Rev 1) | DMG | 100,0 % très bien | 100,0 % très bien |
| Dracula - Crazy Vampire (Europa) | CGB | 100,0 % très bien | 97,7 % bien |
| Dracula Densetsu (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Dracula Densetsu (Japan) (Castlevania Anniversary Collection) | DMG | 100,0 % très bien | 99,9 % très bien |
| Dracula Densetsu II (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Dracula Densetsu II (Japan) (Castlevania Anniversary Collection) | DMG | 100,0 % très bien | 99,9 % très bien |
| Dragon Ball Z - Gokuu Gekitouden (Japan) | SGB | 99,9 % très bien | 99,8 % très bien |
| Dragon Ball Z - Gokuu Hishouden (Japan) | SGB | 100,0 % très bien | 99,1 % très bien |
| Dragon Ball Z - Legendaere Superkaempfer (Deutschland) | CGB | 99,8 % très bien | 99,8 % très bien |
| Dragon Ball Z - Legendary Super Warriors (Europa) | CGB | 99,8 % très bien | 99,8 % très bien |
| Dragon Ball Z - Les Guerriers Legendaires (Frankreich) | CGB | 99,8 % très bien | 99,8 % très bien |
| Dragon Heart (Frankreich) | DMG | 100,1 % très bien | 98,8 % très bien |
| Dragon Heart (USA) | DMG | 100,0 % très bien | 98,9 % très bien |
| Dragon Quest Monsters (Deutschland) | CGB | 100,0 % très bien | 98,6 % très bien |
| Dragon Slayer Gaiden (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Dragon Slayer I (Japan) | DMG | 100,0 % très bien | 99,4 % très bien |
| Dragon Tail (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Dragon Tales - Dragon Wings (Europa) | CGB | 88,2 % jouable | 71,3 % limité |
| Dragon Warrior I & II (USA) | CGB | 98,6 % très bien | 90,0 % jouable |
| Dragon Warrior III (USA) | CGB | 99,8 % très bien | 99,8 % très bien |
| Dragon's Lair (Japan) | DMG | 100,2 % très bien | 98,1 % très bien |
| Dragon's Lair - The Legend (Europa) | DMG | 100,0 % très bien | 99,4 % très bien |
| Dragon's Lair - The Legend (USA) | DMG | 100,2 % très bien | 98,2 % très bien |
| Driver (Europa) | CGB | 99,9 % très bien | 99,7 % très bien |
| Dropzone (Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Dropzone (USA) | CGB | 100,0 % très bien | 99,7 % très bien |
| Duck Adventures (Sachen 4-in-1 Vol. 1) (Unl) | DMG | 100,0 % très bien | 99,3 % très bien |
| Duck Tales (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Duck Tales (Japan) | DMG | 100,1 % très bien | 99,6 % très bien |
| Duck Tales (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Duck Tales 2 (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Duck Tales 2 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Duck Tales 2 (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Duke Nukem (Europa) | CGB | 99,6 % très bien | 85,5 % jouable |
| The Dukes of Hazzard - Racing for Home (Europa, En/Fr/De) | CGB | 96,3 % bien | 84,3 % jouable |
| Dungeonland (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| DX Bakenou (Japan) | DMG | 103,4 % très bien | 103,4 % très bien |
| DX Bakenou Z (Japan) | DMG | 100,3 % très bien | 100,3 % très bien |
| DX Bakenou Z (Japan) (Rev 1) | DMG | 100,3 % très bien | 100,3 % très bien |
| Dynablaster (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| E.T. - The Extra-Terrestrial - Escape from Planet Earth (Europa) | CGB | 99,6 % très bien | 99,6 % très bien |
| E.T. - The Extra-Terrestrial and the Cosmic Garden (Europa) | CGB | 96,7 % bien | 90,1 % jouable |
| Earthworm Jim (Europa) | DMG | 100,3 % très bien | 94,4 % bien |
| Earthworm Jim (USA) | DMG | 100,3 % très bien | 94,4 % bien |
| Eijukugo Target 1000 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Eitango Center 1500 (Japan) | DMG | 100,4 % très bien | 100,4 % très bien |
| Eitango Target 1900 (Japan) | DMG | 100,3 % très bien | 100,3 % très bien |
| Elevator Action (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Elevator Action (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| Elevator Action EX (Europa) | CGB | 98,9 % très bien | 98,3 % très bien |
| Elite Soccer (USA) | SGB | 100,1 % très bien | 90,3 % jouable |
| Elmo in Grouchland (Europa) | CGB | 86,6 % jouable | 89,3 % jouable |
| The Emperors New Groove (Europa) | CGB | 92,3 % bien | 78,5 % limité |
| Emperors New Groove The E EnFrDeEsIt | CGB | 92,3 % bien | 78,5 % limité |
| European Super League (Europa) | CGB | 75,4 % limité | 66,1 % limité |
| Evel Knievel (Europa) | CGB | 93,0 % bien | 78,9 % limité |
| Exchanger (Japan) | SGB | 100,1 % très bien | 99,9 % très bien |
| Exodus - Journey to the Promised Land (USA) (Unl) | DMG | 100,0 % très bien | 99,3 % très bien |
| Explosive Brick '94 (Sachen) | DMG | 100,0 % très bien | 100,0 % très bien |
| Extra Bases! (USA) | DMG | 100,2 % très bien | 97,4 % bien |
| Extreme Ghostbusters (Europa) | CGB | 99,5 % très bien | 85,2 % jouable |
| F-1 Boy (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| F-1 Race (Welt) | DMG | 100,0 % très bien | 100,0 % très bien |
| F-1 Race (Welt) (Rev 1) | DMG | 100,0 % très bien | 100,0 % très bien |
| F-1 Racing Championship (Europa) | CGB | 66,2 % limité | 60,2 % limité |
| F-1 Spirit (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| F-1 World Grand Prix (USA) | CGB | 100,0 % très bien | 99,9 % très bien |
| F-1 World Grand Prix II (Europa) | CGB | 70,8 % limité | 65,2 % limité |
| F-15 Strike Eagle (USA) | DMG | 100,0 % très bien | 97,5 % bien |
| The F.A. Premier League Stars 2001 (USA) | CGB | 99,9 % très bien | 99,8 % très bien |
| F1 Championship Season 2000 (Europa) | CGB | 94,9 % bien | 82,5 % jouable |
| F1 Pole Position (USA/Europa) | DMG | 100,0 % très bien | 99,4 % très bien |
| F1 Racing Championship E EnFrDeEsIt | CGB | 66,2 % limité | 60,2 % limité |
| Faceball 2000 (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Fairy Tale's Club (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Family Jockey (Japan) | DMG | 100,0 % très bien | 99,7 % très bien |
| Family Jockey 2 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Famista (Japan) | DMG | 100,2 % très bien | 97,3 % bien |
| Famista 2 (Japan) | DMG | 100,3 % très bien | 96,4 % bien |
| Famista 3 (Japan) | DMG | 100,3 % très bien | 97,2 % bien |
| Fastest Lap (UJ) | DMG | 101,7 % très bien | 101,6 % très bien |
| Fastest Lap (USA) | DMG | 101,7 % très bien | 101,6 % très bien |
| Felix the Cat (USA) | DMG | 100,1 % très bien | 99,8 % très bien |
| Ferrari - Grand Prix Challenge (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Ferrari - Grand Prix Challenge (USA) | DMG | 100,0 % très bien | 95,1 % bien |
| Fidgetts, The (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Fidgetts, The (USA/Europa) | DMG | 100,0 % très bien | 99,8 % très bien |
| FIFA - Road to World Cup 98 (Rev 1) (SGB Enhanced) (Europa) | SGB | 100,0 % très bien | 87,4 % jouable |
| FIFA International Soccer (USA) | SGB | 100,0 % très bien | 82,0 % jouable |
| FIFA Soccer '96 (USA/Europa) | SGB | 100,1 % très bien | 83,7 % jouable |
| FIFA Soccer '97 (USA) [512-Byte-Kopierer-Header entfernt] | DMG | 99,9 % très bien | 86,2 % jouable |
| FIFA Soccer '98 - Road to the World Cup (USA) | SGB | 100,0 % très bien | 87,4 % jouable |
| Fighting Simulator 2in1 - Flying Warriors (USA) | DMG | 100,1 % très bien | 99,3 % très bien |
| Final Fantasy 4 (Unl) | DMG | 100,0 % très bien | 98,8 % très bien |
| Final Fantasy Adventure (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Final Fantasy Adventure (Welt) (Collection of Mana) | DMG | 100,0 % très bien | 100,0 % très bien |
| Final Fantasy Legend II (USA) | DMG | 100,0 % très bien | 98,6 % très bien |
| Final Fantasy Legend II (Welt) (Collection of SaGa) | DMG | 100,0 % très bien | 98,6 % très bien |
| Final Fantasy Legend III (USA) | DMG | 100,0 % très bien | 97,8 % bien |
| Final Fantasy Legend III (Welt) (Collection of SaGa) | DMG | 100,0 % très bien | 97,8 % bien |
| Final Fantasy Legend, The (USA) | DMG | 100,0 % très bien | 97,3 % bien |
| Final Fantasy Legend, The (Welt) (Collection of SaGa) | DMG | 100,0 % très bien | 97,3 % bien |
| Final Reverse (Japan) | DMG | 100,3 % très bien | 100,0 % très bien |
| Fire Dragon (Unl) | DMG | 100,2 % très bien | 100,0 % très bien |
| Fire Fighter (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| Fish Dude (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| The Fish Files (Europa) | CGB | 57,1 % à peine jouable | 43,7 % à peine jouable |
| Fist of the North Star (USA) | DMG | 100,1 % très bien | 100,0 % très bien |
| Fix & Foxi - Episode 1 Lupo (Europa) | CGB | 98,0 % très bien | 90,6 % jouable |
| Flappy Special (Japan) | DMG | 100,0 % très bien | 99,4 % très bien |
| Flash, The (USA) | DMG | 99,1 % très bien | 84,4 % jouable |
| Fleet Commander VS (Japan) | DMG | 100,3 % très bien | 99,9 % très bien |
| The Flintstones - Burgertime in Bedrock (Europa) | CGB | 97,5 % bien | 96,6 % bien |
| Flintstones, The (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Flintstones, The - King Rock Treasure Island (USA) | DMG | 100,1 % très bien | 99,0 % très bien |
| Flipper & Lopaka E M10 | CGB | 99,6 % très bien | 96,5 % bien |
| Flipull (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Flipull (Unl) [p2] | DMG | 100,0 % très bien | 100,0 % très bien |
| Flipull (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Football International (USA) | DMG | 100,5 % très bien | 90,5 % jouable |
| Foreman for Real (Japan) | DMG | 100,7 % très bien | 100,7 % très bien |
| Foreman for Real (USA) | DMG | 100,7 % très bien | 100,7 % très bien |
| Fort Boyard (Europa) | CGB | 98,8 % très bien | 97,8 % bien |
| Fortified Zone (USA) | DMG | 100,1 % très bien | 100,1 % très bien |
| Frank Thomas' Big Hurt Baseball (USA) | DMG | 100,2 % très bien | 99,9 % très bien |
| Freestyle Scooter (Europa) | CGB | 82,0 % jouable | 67,1 % limité |
| Frisky Tom (Japan) | SGB | 100,0 % très bien | 99,7 % très bien |
| Frogger (Europa) | CGB | 100,1 % très bien | 100,1 % très bien |
| Frogger (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| From TV Animation Slam Dunk - Gakeppuchi no Kesshou League (Japan) | SGB | 100,1 % très bien | 100,0 % très bien |
| From TV Animation Slam Dunk 2 - Zenkoku heno Tip Off (Japan) | SGB | 102,2 % très bien | 94,6 % bien |
| From TV Animation Slam Dunk Limited Edition (Japan) | SGB | 101,4 % très bien | 97,5 % bien |
| Frommer's Personal Organizer (USA) | DMG | 100,0 % très bien | 99,6 % très bien |
| Frommer's Travel Guide (USA) | DMG | 100,0 % très bien | 97,4 % bien |
| Funny Field (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Fushigi na Blobby - Princess Blob o Tsukue! (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Fushigi no Dungeon - Fuurai no Shiren GB (Japan) | SGB | 100,8 % très bien | 95,8 % bien |
| G1 King - 3 Biki no Yosouya (Japan) | DMG | 101,4 % très bien | 101,4 % très bien |
| Galaga & Galaxian (Europa) | SGB | 100,1 % très bien | 100,0 % très bien |
| Galaga & Galaxian (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Galaga & Galaxian (USA) | SGB | 100,1 % très bien | 100,0 % très bien |
| Game & Watch Gallery (Europa) | SGB | 100,7 % très bien | 99,5 % très bien |
| Game & Watch Gallery (SGB Enhanced) (USA) | SGB | 100,7 % très bien | 99,5 % très bien |
| Game & Watch Gallery (USA) | SGB | 100,7 % très bien | 99,5 % très bien |
| Game & Watch Gallery 2 (Japan) | SGB | 100,3 % très bien | 100,1 % très bien |
| Game Boy Controller Kensa Cartridge (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Game Boy Datenlogger 1 (Deutschland) (v1.0) (GBD1) (Unl) | CGB | 100,2 % très bien | 99,5 % très bien |
| Game Boy Digital Sampling Oscilloscope (Europa) (v3.6) (GBDSO) (Unl) | DMG | 100,0 % très bien | 96,5 % bien |
| Game Boy Wars Turbo - Famitsu Version (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Game of Harmony, The (USA) | DMG | 98,5 % très bien | 98,0 % très bien |
| Gameboy Camera (USA/Europa) – **non pris en charge** | SGB | 107,7 % très bien | 100,0 % très bien |
| Gameboy Camera Gold - Zelda Edition (USA) – **non pris en charge** | SGB | 107,7 % très bien | 100,0 % très bien |
| Gameboy Gallery (Japan) | SGB | 103,3 % très bien | 100,3 % très bien |
| Gameboy Gallery (USA) | SGB | 100,0 % très bien | 100,0 % très bien |
| Gameboy Gallery 2 (A) | SGB | 100,7 % très bien | 99,5 % très bien |
| Gameboy Gallery 3 (A) | CGB | 100,3 % très bien | 100,1 % très bien |
| Gameboy Smart Card (CCL Copier) (Unl) | DMG | 0,0 % injouable | 0,0 % injouable |
| Gameboy Wars (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Gameboy Wars Turbo (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Gamera - Daikai Jukuchuu Kessen (Japan) | SGB | 99,4 % très bien | 99,0 % très bien |
| Games Frenzy (Europa) | CGB | 100,0 % très bien | 99,9 % très bien |
| Ganbare Goemon (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Ganbare Goemon 2 (Japan) | SGB | 100,0 % très bien | 99,4 % très bien |
| Ganbaruga (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Ganso!! Yancha Maru (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Garfield Labyrinth (Europa) | DMG | 100,2 % très bien | 99,4 % très bien |
| Gargoyle's Quest (Europa) (Rev 1) | DMG | 100,0 % très bien | 100,0 % très bien |
| Gargoyle's Quest - Ghosts'n Goblins (USA/Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Gauntlet II (USA) | DMG | 100,0 % très bien | 99,3 % très bien |
| GB Basketball (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| GB Gamejack 16M Test Program (Unl) | DMG | 100,0 % très bien | 100,0 % très bien |
| GB Gamejack 16M V2.00 (Unl) | DMG | 101,3 % très bien | 100,7 % très bien |
| GB Gamejack 64M (Unl) | DMG | 101,3 % très bien | 100,7 % très bien |
| GB Genjin (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| GB Genjin 2 (Japan) | SGB | 100,1 % très bien | 98,4 % très bien |
| GB Genjin Collection (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| GB Genjin Land - Viva Chikkun Oukoku (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| GB Pachislot Hissyouhou Jr. (Japan) | DMG | 100,0 % très bien | 99,3 % très bien |
| GBKiss Mini Games (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Gear Works (USA) | DMG | 99,9 % très bien | 90,3 % jouable |
| Gem Gem (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Genjin Cottu (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Gensan 2 (Japan) | DMG | 100,0 % très bien | 99,1 % très bien |
| Gensan Quiz (Japan) | DMG | 100,1 % très bien | 99,1 % très bien |
| George Foreman's KO Boxing (USA) | DMG | 100,2 % très bien | 88,5 % jouable |
| Getaway, The (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Gex - Enter the Gecko (USA, Europa) | CGB | 100,0 % très bien | 89,0 % jouable |
| Gex 3 - Deep Cover Gecko (Europa) | CGB | 78,5 % limité | 68,3 % limité |
| Ghostbusters II (Japan) | DMG | 100,0 % très bien | 98,5 % très bien |
| Ghostbusters II (USA/Europa) | DMG | 100,0 % très bien | 98,8 % très bien |
| Gift (Demo Version) (Europa) | CGB | 100,1 % très bien | 99,7 % très bien |
| Gift (Europa) | CGB | 100,0 % très bien | 96,3 % bien |
| Gifty (Deutschland) | CGB | 100,0 % très bien | 96,3 % bien |
| Ginga (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Go Go Ackman (Japan) | SGB | 100,0 % très bien | 95,1 % bien |
| Go Go Hitchike (Japan) | SGB | 99,7 % très bien | 99,4 % très bien |
| Go! Go! Tank (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Go! Go! Tank (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Goal! (Europa) | DMG | 100,2 % très bien | 88,9 % jouable |
| Goal! (USA) | DMG | 100,2 % très bien | 89,0 % jouable |
| God Medicine (Japan) | DMG | 100,0 % très bien | 98,4 % très bien |
| God Medicine FB (Japan) | SGB | 100,0 % très bien | 98,3 % très bien |
| Godzilla (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Godzilla (USA) | DMG | 100,3 % très bien | 100,1 % très bien |
| Godzilla - The Series (Europa) | CGB | 99,7 % très bien | 84,6 % jouable |
| Godzilla - The Series - Monster Wars (Europa) | CGB | 99,6 % très bien | 87,6 % jouable |
| Gojira (Japan) | DMG | 99,7 % très bien | 99,1 % très bien |
| Gold and Glory - The Road to El Dorado (Europa) | CGB | 99,5 % très bien | 99,2 % très bien |
| Golden Goal (Deutschland) | CGB | 72,2 % limité | 62,7 % limité |
| Golden Goal (Europa) | CGB | 71,8 % limité | 62,2 % limité |
| Golf (Welt) | DMG | 100,1 % très bien | 100,1 % très bien |
| Golf Classic (USA) | SGB | 100,0 % très bien | 90,8 % jouable |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Joushiki no Sho (IE Institute) (Japan) | DMG | 100,0 % très bien | 91,0 % jouable |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Joushiki no Sho (Imagineer) (Japan) | DMG | 100,0 % très bien | 90,2 % jouable |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Kanji no Tatsujin (Imagineer) (Japan) | DMG | 100,0 % très bien | 97,0 % bien |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Kanji no Tatsujin (Japan) (IE Institute) | DMG | 100,0 % très bien | 97,0 % bien |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Keisan no Tatsujin (Imagineer) (Japan) | DMG | 100,0 % très bien | 97,1 % bien |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Keisan no Tatsujin (Japan) (IE Institute) | DMG | 100,0 % très bien | 97,0 % bien |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Zukei no Tatsujin (Japan) | DMG | 100,0 % très bien | 97,5 % bien |
| Goukaku Boy Series - Gakken - Yojijukugo 288 (Japan) | DMG | 102,1 % très bien | 101,7 % très bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Kokugo Battle Hen (IE Institute) (Japan) | DMG | 100,2 % très bien | 99,6 % très bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Kokugo Battle Hen (Imagineer) (Japan) | DMG | 100,2 % très bien | 98,6 % très bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Rika Battle Hen (IE Institute) (Japan) | DMG | 100,6 % très bien | 99,2 % très bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Rika Battle Hen (Imagineer) (Japan) | DMG | 100,6 % très bien | 99,1 % très bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Sansuu Battle Hen (IE Institute) (Japan) | DMG | 100,6 % très bien | 100,5 % très bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Sansuu Battle Hen (Imagineer) (Japan) | DMG | 100,6 % très bien | 100,5 % très bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Shakai Battle Hen (IE Institute) (Japan) | DMG | 100,8 % très bien | 97,6 % bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Shakai Battle Hen (Imagineer) (Japan) | DMG | 100,8 % très bien | 97,5 % bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Suuji de Asobou Sansuu Hen (Rev 1) (Japan) | DMG | 101,3 % très bien | 100,9 % très bien |
| Gourmet Paradise (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Gradius - The Interstellar Assault (USA) | DMG | 100,0 % très bien | 99,3 % très bien |
| Grand Prix (USA/Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Grand Theft Auto (Europa) | CGB | 83,4 % jouable | 83,0 % jouable |
| Grand Theft Auto 2 (Europa) | CGB | 68,6 % limité | 60,3 % limité |
| Great Greed (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Gremlins 2 - The New Batch (Welt) | DMG | 100,0 % très bien | 99,6 % très bien |
| Gremlins Unleashed (Europa) | CGB | 99,1 % très bien | 99,0 % très bien |
| The Grinch (Europa) | CGB | 100,0 % très bien | 99,4 % très bien |
| Gurander Musashi RV (Japan) | SGB | 99,8 % très bien | 99,6 % très bien |
| Gute Zeiten Schlechte Zeiten Quiz (Deutschland) | CGB | 99,8 % très bien | 98,8 % très bien |
| Hal Wrestling (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Halloween Racer (Europa) | CGB | 79,3 % limité | 63,5 % limité |
| Hammerin' Harry - Ghost Building Company (Japan) | DMG | 99,7 % très bien | 98,8 % très bien |
| Hammerin' Harry - Ghost Building Company (USA) | DMG | 99,7 % très bien | 98,7 % très bien |
| Hamtaro - Ham-Hams Unite (Europa) | CGB | 99,9 % très bien | 94,9 % bien |
| Harvest Moon (Deutschland) | CGB | 99,5 % très bien | 99,5 % très bien |
| Harvest Moon (Europa) | CGB | 99,5 % très bien | 99,5 % très bien |
| Harvest Moon 2 GBC (Deutschland) | CGB | 98,7 % très bien | 97,0 % bien |
| Harvest Moon 2 GBC (Europa) | CGB | 98,7 % très bien | 97,1 % bien |
| Harvest Moon GB (USA) | SGB | 99,6 % très bien | 98,9 % très bien |
| Hatris (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Hayaosi Kuizu - The King of Quiz (Japan) | SGB | 100,1 % très bien | 99,3 % très bien |
| Head On (Japan) | DMG | 100,5 % très bien | 100,5 % très bien |
| Heavyweight Championship Boxing (USA) | DMG | 100,1 % très bien | 99,8 % très bien |
| Heiankyo Alien (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Heiankyo Alien (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Hercules (USA) | SGB | 99,9 % très bien | 96,4 % bien |
| Hercules - The Legendary Journeys (USA) | CGB | 97,6 % bien | 79,9 % limité |
| Hercules Eikou (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Heroes of Might and Magic (Europa) | CGB | 94,5 % bien | 91,0 % jouable |
| Higashio Osamu Kanshuu Pro Yakyuu Stadium '91 (Japan) | DMG | 100,0 % très bien | 95,9 % bien |
| Higashio Osamu Kanshuu Pro Yakyuu Stadium '92 (Japan) | DMG | 100,1 % très bien | 95,0 % bien |
| High Stakes Gambling (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Hinsyutu Eibunpo (Japan) | DMG | 101,4 % très bien | 101,1 % très bien |
| Hiryuu Gaiden (Japan) | DMG | 100,1 % très bien | 99,3 % très bien |
| Hit the Ice (USA/Europa) | DMG | 100,1 % très bien | 95,8 % bien |
| Hitoride Dekirumon - Cooking Densetsu (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Hoi Hoi - Gameboy Ban (Japan) | DMG | 100,2 % très bien | 100,1 % très bien |
| Hokuto no Ken - Fist of the North Star (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Hollywood Pinball (Europa) | CGB | 98,3 % très bien | 98,0 % très bien |
| Holy Magic Century (Europa) | CGB | 100,1 % très bien | 100,1 % très bien |
| Home Alone (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Home Alone (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Home Alone 2 (USA) [512-Byte-Kopierer-Header entfernt] | DMG | 100,1 % très bien | 100,1 % très bien |
| Hon Shougi (Japan) | SGB | 100,0 % très bien | 99,5 % très bien |
| Hong Kong (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Honmei Boy (Japan) | DMG | 102,2 % très bien | 102,2 % très bien |
| Hook (Europa) | DMG | 100,2 % très bien | 98,3 % très bien |
| Hook (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Hook (USA) | DMG | 100,2 % très bien | 100,2 % très bien |
| Hoshi no Kirby (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Hoshi no Kirby (Rev 1) (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Hoshi no Kirby 2 (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 99,6 % très bien |
| Houghton Mifflin Spell Checker and Calculator (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Hudson Hawk (Japan) | DMG | 100,0 % très bien | 99,5 % très bien |
| Hudson Hawk (USA) | DMG | 100,0 % très bien | 95,5 % bien |
| Hugo (Europa) | SGB | 101,5 % très bien | 100,0 % très bien |
| Hugo - Black Diamond Fever E M11 | CGB | 99,3 % très bien | 96,1 % bien |
| Hugo - The Evil Mirror (Europa) | CGB | 99,5 % très bien | 96,3 % bien |
| Hugo 2 (Deutschland) | DMG | 100,1 % très bien | 99,7 % très bien |
| Hugo 2.5 (Deutschland) | CGB | 86,2 % jouable | 81,2 % jouable |
| Humans, The (Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Humans, The (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Hunchback of Notre Dame, The - Topsy Turvy Games (USA) | SGB | 92,5 % bien | 80,9 % jouable |
| Hunt for Red October, The (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Hunt for Red October, The (USA) | DMG | 100,1 % très bien | 98,6 % très bien |
| Hype - The Time Quest (Europa) (M8) | CGB | 99,3 % très bien | 93,8 % bien |
| Hyper Black Bass '95 (Japan) | DMG | 100,1 % très bien | 99,8 % très bien |
| Hyper Black Bass (Japan) | DMG | 100,1 % très bien | 99,8 % très bien |
| Hyper Dunk (USA) | DMG | 100,0 % très bien | 95,0 % bien |
| Hyper Lode Runner (Welt) (Rev 1) | DMG | 100,0 % très bien | 100,0 % très bien |
| Ikari no Yousai (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Ikari no Yousai 2 (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| In Your Face (USA) | DMG | 100,3 % très bien | 99,9 % très bien |
| Incredible Crash Dummies, The (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| Indiana Jones and the Last Crusade (Japan) | DMG | 100,0 % très bien | 92,9 % bien |
| Indiana Jones and the Last Crusade (USA/Europa) | DMG | 100,0 % très bien | 92,9 % bien |
| InfoGenius Systems - Personal Organizer with Phone Book (Europa) | DMG | 100,0 % très bien | 99,6 % très bien |
| Initial D Gaiden (Japan) | SGB | 100,0 % très bien | 99,5 % très bien |
| Inspector Gadget - Operation Madkactus (Europa) | CGB | 98,0 % très bien | 80,0 % jouable |
| International Karate (Europa) | CGB | 68,0 % limité | 69,6 % limité |
| International Superstar Soccer '99 (USA) | CGB | 100,0 % très bien | 84,2 % jouable |
| International Superstar Soccer (USA) | SGB | 100,0 % très bien | 88,2 % jouable |
| International Superstar Soccer 2000 (Europa) | CGB | 82,9 % jouable | 71,0 % limité |
| International Track & Field (Europa) | CGB | 99,2 % très bien | 97,7 % bien |
| International Track & Field - Summer Games (Europa) | CGB | 101,5 % très bien | 94,3 % bien |
| Iron League (Japan) | DMG | 100,0 % très bien | 97,9 % bien |
| Ironman - X-O Manowar in Heavy Metal (USA) | SGB | 100,1 % très bien | 99,5 % très bien |
| Ishido (USA) | DMG | 100,0 % très bien | 96,7 % bien |
| Ishidou (Japan) | DMG | 100,0 % très bien | 98,0 % très bien |
| Itchy & Scratchy - Miniature Golf Madness (USA) | DMG | 100,0 % très bien | 97,4 % bien |
| Itsudemo Nyanto Wonderful (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| J.Cup Soccer (Japan) | DMG | 100,2 % très bien | 89,2 % jouable |
| J.League Big Wave Soccer (Japan) | SGB | 99,5 % très bien | 93,2 % bien |
| J.League Fighting Soccer (Japan) | DMG | 100,4 % très bien | 100,4 % très bien |
| J.League Live '95 (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| J.League Supporter Soccer (Japan) | SGB | 100,0 % très bien | 99,8 % très bien |
| J.League Winning Goal (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Jack Nicklaus Golf (Frankreich) | DMG | 100,2 % très bien | 100,1 % très bien |
| Jack Nicklaus Golf (USA) | DMG | 100,1 % très bien | 100,1 % très bien |
| James Bond 007 (SGB Enhanced) (USA/Europa) | SGB | 100,2 % très bien | 100,2 % très bien |
| Jankenman (Japan) | DMG | 100,0 % très bien | 98,7 % très bien |
| Janshirou (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Janshirou 2 (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Jantaku Boy (Japan) | DMG | 100,2 % très bien | 96,9 % bien |
| Jay und Die Spielzeugdiebe (Deutschland) | CGB | 100,0 % très bien | 98,4 % très bien |
| Jeep Jamboree (USA) | DMG | 100,0 % très bien | 97,4 % bien |
| Jelly Boy (USA) | DMG | 100,1 % très bien | 99,9 % très bien |
| Jeopardy! (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Jeopardy! - Platinum Edition (SGB Enhanced) (USA) | SGB | 100,0 % très bien | 100,0 % très bien |
| Jeopardy! - Sports Edition (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Jeopardy! - Teen Tournament (USA) | SGB | 100,0 % très bien | 100,0 % très bien |
| Jetsons, The (USA) | DMG | 100,0 % très bien | 99,4 % très bien |
| Jida Igeki (Japan) | DMG | 101,6 % très bien | 101,6 % très bien |
| Jikuu Senki Mu (Japan) | DMG | 100,1 % très bien | 98,9 % très bien |
| Jim Henson's Bear in the Big Blue House (Europa) | CGB | 59,9 % à peine jouable | 52,1 % à peine jouable |
| Jim Hensons Muppets (Europa) | CGB | 98,5 % très bien | 94,2 % bien |
| Jimmy Connors Tennis (Japan) | DMG | 100,0 % très bien | 98,0 % très bien |
| Jimmy Connors Tennis (USA) | DMG | 100,0 % très bien | 98,0 % très bien |
| Jimmy White's Cueball (Europa) | CGB | 97,3 % bien | 96,7 % bien |
| Jinsei (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Jinsei Game (Japan) | SGB | 100,1 % très bien | 99,9 % très bien |
| Jissen Mahjong Kyoshitsu (Japan) | SGB | 101,5 % très bien | 100,8 % très bien |
| Joe & Mac (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Joe & Mac - Caveman Ninja (Europa) | DMG | 100,2 % très bien | 95,8 % bien |
| Jordan vs Bird - One-on-One (Japan) | DMG | 100,0 % très bien | 92,3 % bien |
| Jordan vs Bird - One-on-One (USA) | DMG | 100,0 % très bien | 92,3 % bien |
| Joshua & the Battle of Jericho (USA) (Unl) | DMG | 100,0 % très bien | 99,9 % très bien |
| Judge Dredd (Japan) | DMG | 100,0 % très bien | 99,5 % très bien |
| Judge Dredd (USA) | DMG | 100,0 % très bien | 99,6 % très bien |
| The Jungle Book - Mowglis Wild Adventure (Europa) | CGB | 91,7 % jouable | 82,9 % jouable |
| Jungle Book, The (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| Jungle Strike (Europa) | DMG | 100,2 % très bien | 100,1 % très bien |
| Jungle Strike (USA) | DMG | 100,2 % très bien | 100,1 % très bien |
| Jungle Wars (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Jurassic Boy 2 (Europa) | CGB | 100,1 % très bien | 98,6 % très bien |
| Jurassic Park (Europa) | DMG | 100,0 % très bien | 99,6 % très bien |
| Jurassic Park (USA) | DMG | 100,1 % très bien | 88,5 % jouable |
| Jurassic Park - Lost World, The (USA) | SGB | 100,0 % très bien | 99,6 % très bien |
| Jurassic Park 2 - The Chaos Continues (USA/Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Jurassic Park 3 (Unl) | DMG | 100,1 % très bien | 97,7 % bien |
| Kachiu Mayoso Keiba Kizoku Ex '94 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Kachiu Mayoso Keiba Kizoku Ex '95 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Kaeptn Blaubaer - Die verrueckte Schatzsuche (Deutschland) | CGB | 98,2 % très bien | 97,6 % bien |
| Kaeruno Tameni (Japan) | DMG | 100,2 % très bien | 95,3 % bien |
| Kaguyahime (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Kaisen Game - Radarmission (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Kandume Monsters (Japan) | SGB | 87,0 % jouable | 80,7 % jouable |
| Kanjiro (Japan) | SGB | 96,5 % bien | 96,1 % bien |
| Kanyoku Kotowaza 210 (Japan) | DMG | 102,0 % très bien | 101,6 % très bien |
| Karamucho Ziken (Japan) | SGB | 97,9 % bien | 97,6 % bien |
| Kaseki Reborn (Japan) | SGB | 96,7 % bien | 96,3 % bien |
| Kaseki Sousei Reborn (Japan) (Rev 1) (SGB Enhanced) | SGB | 96,7 % bien | 96,3 % bien |
| Kattobi Road (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Kawa no Nushi Tsuri 3 (Japan) | SGB | 99,8 % très bien | 88,7 % jouable |
| Keep the Balance (Europa) | CGB | 91,4 % jouable | 73,2 % limité |
| Keiba Kizoku (Japan) | DMG | 100,0 % très bien | 99,1 % très bien |
| Keitai Keiba 8 Special (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Ken Griffey Jr. Presents Major League Baseball (USA) | SGB | 100,2 % très bien | 90,8 % jouable |
| KendanAndTheGemOfEru | DMG | 100,0 % très bien | 99,4 % très bien |
| Kesamaru (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Kick Boxing, The (Japan) | DMG | 100,1 % très bien | 86,2 % jouable |
| Kid Dracula (USA) | DMG | 100,0 % très bien | 95,3 % bien |
| Kid Icarus - Of Myths and Monsters (USA/Europa) | DMG | 100,2 % très bien | 99,0 % très bien |
| Killer Instinct (USA) | SGB | 100,3 % très bien | 86,6 % jouable |
| King James Bible (USA) (Unl) | DMG | 100,3 % très bien | 100,3 % très bien |
| King of Fighters '95, The (SGB Enhanced) (Europa) | SGB | 100,1 % très bien | 99,1 % très bien |
| King of Fighters '95, The (USA) | SGB | 100,1 % très bien | 99,5 % très bien |
| King of Fighters 98, The (Unl) | SGB | 100,5 % très bien | 95,4 % bien |
| King of Fighters, The - Heat of Battle (SGB Enhanced) (Europa) | SGB | 100,2 % très bien | 99,2 % très bien |
| King of the Zoo (Japan) | DMG | 100,1 % très bien | 99,9 % très bien |
| Kingdom Crusade (USA) | DMG | 100,5 % très bien | 99,2 % très bien |
| Kingyo Chuuihou! 2 (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Kinin Koumaroku Oni (Japan) (Rev 1) | DMG | 100,0 % très bien | 99,9 % très bien |
| Kinnikuman DM (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Kira Kira Kids (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Kirby - Tilt n Tumble (USA) | CGB | 99,3 % très bien | 85,6 % jouable |
| Kirby no Block Ball (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 99,8 % très bien |
| Kirby no Pinball (Japan) | DMG | 102,1 % très bien | 102,1 % très bien |
| Kirby's Block Ball (USA) | SGB | 99,4 % très bien | 99,2 % très bien |
| Kirby's Dream Land (USA/Europa) | DMG | 100,0 % très bien | 99,0 % très bien |
| Kirby's Dream Land 2 (USA) | SGB | 100,0 % très bien | 99,6 % très bien |
| Kirby's Pinball Land (USA) | DMG | 103,1 % très bien | 103,1 % très bien |
| Kirby's Star Stacker (USA) | SGB | 100,0 % très bien | 100,0 % très bien |
| Kirikou (Europa) | CGB | 99,5 % très bien | 99,3 % très bien |
| Kitarou (Japan) | SGB | 100,0 % très bien | 99,8 % très bien |
| Kitchin Panic (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Kiteretu Zyuraki (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Klax (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Klax (USA) | DMG | 100,1 % très bien | 100,0 % très bien |
| Klustar (Europa) | CGB | 100,1 % très bien | 100,1 % très bien |
| Knight Quest (Japan) | DMG | 100,3 % très bien | 100,2 % très bien |
| Knight Quest (USA) | DMG | 100,3 % très bien | 100,2 % très bien |
| Koi Wa Kakehiki (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Kokiatsu Boy (Japan) | SGB | 100,1 % très bien | 99,3 % très bien |
| Konami Basketball (Japan) | DMG | 100,0 % très bien | 95,1 % bien |
| Konami Collection 1 (Japan) | SGB | 100,3 % très bien | 99,4 % très bien |
| Konami Collection 2 (Japan) | SGB | 100,1 % très bien | 97,0 % bien |
| Konami Collection 3 (Japan) | SGB | 100,0 % très bien | 99,8 % très bien |
| Konami Collection 4 (Japan) | SGB | 100,1 % très bien | 99,4 % très bien |
| Konami GB Collection Vol.1 (Europa) | CGB | 100,0 % très bien | 99,4 % très bien |
| Konami GB Collection Vol.2 (Europa) | CGB | 99,9 % très bien | 98,9 % très bien |
| Konami GB Collection Vol.3 (Europa) | CGB | 72,7 % limité | 70,3 % limité |
| Konami GB Collection Vol.4 (Europa) | CGB | 99,8 % très bien | 99,0 % très bien |
| Konami Golf (Europa) | DMG | 101,5 % très bien | 99,3 % très bien |
| Konami Golf (Japan) | DMG | 101,5 % très bien | 98,9 % très bien |
| Konami Ice Hockey (Japan) | DMG | 100,0 % très bien | 98,9 % très bien |
| Konami Sports (Japan) | DMG | 100,0 % très bien | 98,8 % très bien |
| Konami Winter Games (Europa) | CGB | 94,2 % bien | 92,7 % bien |
| Konchuu Hakase (Japan) | SGB | 100,0 % très bien | 98,2 % très bien |
| Konchuu Hakase (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 98,2 % très bien |
| Korodice (Japan) | DMG | 100,0 % très bien | 99,3 % très bien |
| Koukou Nyuushi Deru Jun - Kanji Mondai no Seifuku (Japan) | DMG | 102,2 % très bien | 101,0 % très bien |
| Koukou Nyuushi Rika - Anki Point 250 (Japan) | DMG | 101,4 % très bien | 101,0 % très bien |
| Krusty World (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Kumano Putaru (Japan) | SGB | 100,1 % très bien | 100,0 % très bien |
| Kung-Fu Master (USA) | DMG | 100,1 % très bien | 100,0 % très bien |
| Kwirk (USA/Europa) | DMG | 100,1 % très bien | 97,4 % bien |
| Kyorochan Land (Japan) | DMG | 100,0 % très bien | 99,7 % très bien |
| Kyoudai Jingi (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| La Sa Ma Chuan Qi - Story of Lasama (Unlicensed) [Fixed] | DMG | injouable | injouable |
| La Sa Ma Chuan Qi - Story of Lasama (Unlicensed) [Raw Dump] | DMG | 0,0 % injouable | 0,0 % injouable |
| la sa ma chuan qi - story of lasama (unlicensed) [raw dump] [trimmed] | DMG | 0,0 % injouable | 0,0 % injouable |
| Lamborghini American Challenge (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Land Before Time, The (Europa) | CGB | 100,0 % très bien | 89,6 % jouable |
| Last Action Hero (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Laura (Europa) (En/Fr/De/Es/It/Nl/Sv/Da) | CGB | 99,5 % très bien | 98,1 % très bien |
| Laura (Europa) (M8) | CGB | 99,5 % très bien | 98,1 % très bien |
| Lawnmower Man, The (USA) | DMG | 90,9 % jouable | 86,6 % jouable |
| Lazlos' Leap (USA) | DMG | 100,1 % très bien | 100,1 % très bien |
| Le Mans 24 Hours (Europa) | CGB | 68,4 % limité | 60,3 % limité |
| Le Roi Lion - La Formidable Aventure de Simba (Frankreich, Rev, 1) | CGB | 99,2 % très bien | 83,8 % jouable |
| Legend (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Legend of Prince Valiant, The (Europa) | DMG | 100,5 % très bien | 98,4 % très bien |
| Legend of the River King (Deutschland) | CGB | 98,8 % très bien | 98,0 % très bien |
| Legend of the River King 2 (Europa) | CGB | 98,8 % très bien | 95,9 % bien |
| Legend of the River King GB (Europa) | CGB | 98,8 % très bien | 98,0 % très bien |
| Legend of the River King GB (SGB Enhanced) (A) | SGB | 99,8 % très bien | 99,0 % très bien |
| Legend of the River King GB (USA) | SGB | 99,8 % très bien | 99,0 % très bien |
| The Legend of Zelda - Links Awakening DX (Deutschland) | CGB | 101,0 % très bien | 100,7 % très bien |
| The Legend of Zelda - Links Awakening DX (Frankreich) | CGB | 101,0 % très bien | 100,7 % très bien |
| The Legend of Zelda - Links Awakening DX (Rev, 1, Deutschland) | CGB | 101,0 % très bien | 100,7 % très bien |
| The Legend of Zelda - Links Awakening DX (Rev, 1, Frankreich) | CGB | 101,0 % très bien | 100,7 % très bien |
| The Legend of Zelda - Oracle of Ages (Europa) | CGB | 99,3 % très bien | 98,9 % très bien |
| The Legend of Zelda - Oracle of Seasons (Europa) | CGB | 99,5 % très bien | 93,8 % bien |
| Legend of Zelda, The - Link's Awakening (C) | DMG | 100,2 % très bien | 100,2 % très bien |
| Legend of Zelda, The - Link's Awakening (Deutschland) | DMG | 100,2 % très bien | 100,2 % très bien |
| Legend of Zelda, The - Link's Awakening (Frankreich) | DMG | 100,2 % très bien | 100,2 % très bien |
| Legend of Zelda, The - Link's Awakening (Rev 1) (USA/Europa) | DMG | 100,2 % très bien | 100,2 % très bien |
| Legend of Zelda, The - Link's Awakening (Rev 2) (USA/Europa) | DMG | 100,2 % très bien | 100,2 % très bien |
| Legend of Zelda, The - Link's Awakening (USA/Europa) | DMG | 100,2 % très bien | 100,2 % très bien |
| LEGO Alpha Team (Europa) | CGB | 100,0 % très bien | 100,0 % très bien |
| LEGO Island 2 - The Brickster's Revenge (Europa) | CGB | 99,9 % très bien | 86,9 % jouable |
| LEGO Racers Europe EnFrDeEsItNlPtSvNoDa | CGB | 95,0 % bien | 93,8 % bien |
| LEGO Stunt Rally (Europa) | CGB | 89,1 % jouable | 79,1 % limité |
| Lemmings (Europa) | DMG | 100,0 % très bien | 96,5 % bien |
| Lemmings (Japan) | DMG | 100,0 % très bien | 96,5 % bien |
| Lemmings (Rev 1) (Europa) | DMG | 100,0 % très bien | 96,5 % bien |
| Lemmings (USA) | DMG | 100,0 % très bien | 96,5 % bien |
| Lemmings 2 - The Tribes (USA) | DMG | 100,1 % très bien | 97,5 % bien |
| Les aventures de Buzz lEclair (Frankreich) | CGB | 97,1 % bien | 97,7 % bien |
| Les Aventures De TinTin - Le Temple du Soleil (Europa) | CGB | 99,9 % très bien | 97,1 % bien |
| Les Aventures De TinTin - Le Temple du Soleil (Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Les Razmoket - 100 Angelica (Frankreich) | CGB | 99,2 % très bien | 98,9 % très bien |
| Les Razmoket - Voyages dans le Temps (Frankreich) | CGB | 99,3 % très bien | 82,1 % jouable |
| Les Razmoket a Paris - Le Film (Frankreich) | CGB | 96,1 % bien | 95,1 % bien |
| Les Roi Lion - Les Adventures de Simba (Frankreich) | CGB | 99,2 % très bien | 83,8 % jouable |
| Les Visiteurs (Frankreich) | CGB | 99,6 % très bien | 98,2 % très bien |
| Lethal Weapon (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Lingo (Europa) | DMG | 100,1 % très bien | 97,1 % bien |
| Lion King, The (Europa) | DMG | 100,0 % très bien | 86,6 % jouable |
| Lion King, The (USA) | DMG | 100,0 % très bien | 86,1 % jouable |
| Lion King, The (Welt) (Disney Classic Games) | DMG | 100,0 % très bien | 86,1 % jouable |
| Litti's Summer Sports (Deutschland) | DMG | 100,0 % très bien | 89,2 % jouable |
| Little Indian in Big City (USA) | SGB | 100,0 % très bien | 97,6 % bien |
| Little Master (Japan) | DMG | 100,8 % très bien | 100,7 % très bien |
| Little Master 2 (Japan) | DMG | 99,8 % très bien | 97,1 % bien |
| Little Mermaid II, The - Pinball Frenzy (Europa) | CGB | 98,6 % très bien | 95,3 % bien |
| Little Mermaid, The (Europa) | DMG | 100,0 % très bien | 99,0 % très bien |
| Little Mermaid, The (USA) | DMG | 100,0 % très bien | 99,0 % très bien |
| LNF Stars 2001 (Frankreich) | CGB | 99,9 % très bien | 99,8 % très bien |
| Lock n' Chase ~ Lock 'n' Chase (Welt) | DMG | 100,0 % très bien | 100,0 % très bien |
| Logical (USA) (THQ) | CGB | 94,0 % bien | 73,6 % limité |
| Lolo no Daibouken (Japan) | DMG | 100,8 % très bien | 100,7 % très bien |
| Looney Tunes (GB Compatible) (Europa) | CGB | 100,0 % très bien | 100,0 % très bien |
| Looney Tunes (Japan) | DMG | 100,0 % très bien | 99,2 % très bien |
| Looney Tunes (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Looney Tunes Collector - Martian Alert (Europa) | CGB | 99,5 % très bien | 96,9 % bien |
| Looney Tunes Collector - Martian Revenge (Europa) | CGB | 89,8 % jouable | 88,3 % jouable |
| Looney Tunes Racing (Europa) | CGB | 1717,5 % très bien | 99,9 % très bien |
| Loopz (USA) | DMG | 100,0 % très bien | 99,4 % très bien |
| Lucky Luke (Europa) | CGB | 99,9 % très bien | 99,0 % très bien |
| Lucky Luke (Europa) | DMG | 100,0 % très bien | 99,8 % très bien |
| Lucky Luke - Desperado Train (Europa) | CGB | 94,9 % bien | 90,8 % jouable |
| Lucky Monkey (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Lucle (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Lufia - The Legend Returns (Europa) | CGB | 98,3 % très bien | 93,6 % bien |
| Lunar Lander (Japan) | DMG | 100,1 % très bien | 94,0 % bien |
| M&M's Minis Madness (Europa) | CGB | 99,6 % très bien | 99,0 % très bien |
| Mach Go Go Go (Japan) | SGB | 99,9 % très bien | 99,6 % très bien |
| Madden '95 (USA/Europa) | SGB | 98,6 % très bien | 95,0 % bien |
| Madden '96 (USA) | SGB | 99,9 % très bien | 99,8 % très bien |
| Madden '97 (USA) | SGB | 99,9 % très bien | 99,7 % très bien |
| Magic Ball (Unl) | DMG | 100,1 % très bien | 100,0 % très bien |
| Magic Maze (Sachen) | DMG | 100,0 % très bien | 99,1 % très bien |
| Magical Drop (Europa) | CGB | 67,8 % limité | 57,4 % à peine jouable |
| Magical Talulutokun - Raiba Zone Panic (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Magical Tetris Challenge (Europa) | CGB | 100,0 % très bien | 99,4 % très bien |
| Magical Tetris Challenge (Rev 1) (Europa) | CGB | 100,0 % très bien | 99,4 % très bien |
| Magical Tower (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % très bien | 99,2 % très bien |
| Magnetic Soccer (USA) | DMG | 100,1 % très bien | 92,9 % bien |
| Mahou Kishi Rayearth (Japan) | SGB | 99,9 % très bien | 98,6 % très bien |
| Mahou Kishi Rayearth 2nd - The Missing Colors (Japan) | SGB | 100,0 % très bien | 97,5 % bien |
| Mahoujin Guru Guru (Japan) | SGB | 99,9 % très bien | 98,2 % très bien |
| Makai Toushi Sa-Ga (Rev 1) (Japan) | DMG | 100,0 % très bien | 97,2 % bien |
| Makai Toushi Sa-Ga (Welt) (Ja) (Rev 1) (Collection of SaGa) | DMG | 100,0 % très bien | 97,2 % bien |
| Makai Toushi SaGa (Japan) | DMG | 100,0 % très bien | 94,8 % bien |
| Makai-Mura Gaiden (Japan) | DMG | 100,0 % très bien | 99,5 % très bien |
| Malibu Beach Volleyball (USA) | DMG | 100,1 % très bien | 100,0 % très bien |
| Mani 4 in 1 - Bubble Bobble + Elevator Action + Chase H.Q. + Sagaia (C) | DMG | 100,0 % très bien | 99,5 % très bien |
| Mani 4 in 1 - Genki Bakuhatsu Gambaruger + Zettai Muteki Raijin-Oh + Zoids Densetsu + Miracle Adventure of Esparks - Ushinawareta Seiseki Perivron (C) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mani 4 in 1 - R-Type II + Saigo no Nindou + Ganso!! Yancha Maru + Shisenshou - Match-Mania (C) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mani 4 in 1 - Takahashi Meijin no Bouken-jima II + GB Genjin + Bomber Boy + Milon no Meikyuu Kumikyoku (C) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mani 4 in 1 - Tetris + Alleyway + Yakuman + Tennis (C) | SGB | 99,5 % très bien | 99,2 % très bien |
| Mani 4-in-1 (Unl) | SGB | 99,5 % très bien | 99,2 % très bien |
| Marble Madness (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mario & Yoshi (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mario Golf (Europa) | CGB | 93,8 % bien | 92,5 % bien |
| Mario Tennis (Europa) | CGB | 99,4 % très bien | 97,5 % bien |
| Mario's Picross (Japan) | SGB | 99,9 % très bien | 99,8 % très bien |
| Mario's Picross (USA/Europa) | SGB | 99,9 % très bien | 99,7 % très bien |
| Mario's Picross 2 (Japan) | SGB | 100,1 % très bien | 98,9 % très bien |
| Marmalade Boy (Japan) | SGB | 99,1 % très bien | 98,5 % très bien |
| Maru's Mission (USA) | DMG | 100,1 % très bien | 100,0 % très bien |
| Masakari Densetsu Kintarou ACG (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Masakari Densetsu Kintarou RPG Hen (Japan) | SGB | 100,0 % très bien | 99,3 % très bien |
| Mask of Zorro, The (Europa) | CGB | 99,8 % très bien | 99,6 % très bien |
| Maskrider SD (Japan) | DMG | 100,6 % très bien | 98,2 % très bien |
| Master Karateka (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Matthias Sammer Soccer (Deutschland) | SGB | 99,5 % très bien | 92,9 % bien |
| Maus, Die (Europa) | CGB | 99,9 % très bien | 80,3 % jouable |
| Maus, Die (Europa) | DMG | 100,1 % très bien | 88,2 % jouable |
| Max (Europa) | DMG | 100,0 % très bien | 99,4 % très bien |
| Maya the Bee & Her Friends (Europa) | CGB | 100,0 % très bien | 99,0 % très bien |
| Maya the Bee - Garden Adventures (Europa) | CGB | 99,9 % très bien | 81,6 % jouable |
| Mazekko Monster (Japan) | SGB | 100,8 % très bien | 99,2 % très bien |
| Mazekko Monster 2 (Japan) | SGB | 99,8 % très bien | 97,4 % bien |
| McDonaldland (USA) | DMG | 100,0 % très bien | 98,4 % très bien |
| Medarot - Kabuto Version (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Medarot - Kuwagata Version (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Medarot Kabuto (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Medarot Kuwagata (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Mega Man - Dr. Wily's Revenge (Europa) | DMG | 100,0 % très bien | 99,8 % très bien |
| Mega Man - Dr. Wily's Revenge (USA) | DMG | 100,0 % très bien | 99,8 % très bien |
| Mega Man II (Europa) | DMG | 100,1 % très bien | 99,9 % très bien |
| Mega Man II (USA) | DMG | 100,1 % très bien | 100,0 % très bien |
| Mega Man III (Europa) | DMG | 100,1 % très bien | 94,6 % bien |
| Mega Man III (USA) | DMG | 100,1 % très bien | 94,6 % bien |
| Mega Man IV (Europa) | DMG | 100,0 % très bien | 98,0 % très bien |
| Mega Man IV (USA) | DMG | 100,0 % très bien | 98,0 % très bien |
| Mega Man V (Europa) | SGB | 100,0 % très bien | 96,0 % bien |
| Mega Man V (USA) | SGB | 100,0 % très bien | 96,0 % bien |
| Megalit (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Megalit (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| MegaMemory V1.0 by Interact (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Megami Tensei Gaiden - Last Bible (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Megami Tensei Gaiden - Last Bible II (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Meitantei Conan (Japan) | SGB | 100,0 % très bien | 95,0 % bien |
| Meitantei Conan 2 (Japan) | SGB | 100,1 % très bien | 100,0 % très bien |
| Men In Black 2 - The Series (Europa) | CGB | 98,4 % très bien | 96,9 % bien |
| Meng Huan Zhi Xing (Phantasy Star) (Unl) | DMG | 100,0 % très bien | 98,6 % très bien |
| Mercenary Force (USA/Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Merlin (Europa) | CGB | 99,0 % très bien | 84,0 % jouable |
| Metal Gear Solid (Europa) | CGB | 97,9 % bien | 86,5 % jouable |
| Metal Jack (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Metal Masters (USA) | DMG | 100,0 % très bien | 82,5 % jouable |
| Metroid II - Return of Samus (Welt) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mi Tu De Lu (Puzzle Path) (Unl) | DMG | 100,0 % très bien | 99,9 % très bien |
| Mickey Mouse (Europa) | DMG | 101,6 % très bien | 100,8 % très bien |
| Mickey Mouse (Japan) | DMG | 100,1 % très bien | 98,6 % très bien |
| Mickey Mouse - Magic Wand (USA) | SGB | 100,9 % très bien | 100,2 % très bien |
| Mickey Mouse - Tokyo Disneyland (Japan) | SGB | 100,0 % très bien | 92,8 % bien |
| Mickey Mouse II (Japan) | DMG | 101,6 % très bien | 100,8 % très bien |
| Mickey Mouse IV (Japan) | DMG | 100,2 % très bien | 99,4 % très bien |
| Mickey Mouse V (Japan) | DMG | 100,8 % très bien | 100,5 % très bien |
| Mickey Mouse V (Japan) (Rev 1) | DMG | 100,9 % très bien | 100,4 % très bien |
| Mickey's Dangerous Chase (Europa) | DMG | 100,2 % très bien | 99,0 % très bien |
| Mickey's Dangerous Chase (Japan) | DMG | 100,2 % très bien | 99,0 % très bien |
| Mickey's Dangerous Chase (USA) | DMG | 100,2 % très bien | 99,0 % très bien |
| Mickey's Ultimate Challenge (USA) | DMG | 100,0 % très bien | 99,6 % très bien |
| Mickeys Racing Adventure USA Europe EnFrDeEsIt | CGB | 99,6 % très bien | 90,4 % jouable |
| Micro Machines (Europa) | DMG | 100,0 % très bien | 97,5 % bien |
| Micro Machines 2 (USA) | DMG | 100,0 % très bien | 87,8 % jouable |
| Micro Maniacs (Europa) | CGB | 99,9 % très bien | 99,3 % très bien |
| Microsoft Entertainment Pack (Europa) | CGB | 74,9 % limité | 77,8 % limité |
| Microsoft Pinball Arcade (Europa) | CGB | 83,6 % jouable | 84,3 % jouable |
| Microsoft Puzzle Collection (Europa) | CGB | 99,6 % très bien | 97,5 % bien |
| Midori no Makibaoo (Japan) | SGB | 100,1 % très bien | 100,0 % très bien |
| Mighty Morphin Power Rangers (USA) | SGB | 100,0 % très bien | 99,9 % très bien |
| Mighty Morphin Power Rangers - The Movie (USA) | SGB | 99,7 % très bien | 98,7 % très bien |
| Migrain (Japan) | DMG | 100,0 % très bien | 99,5 % très bien |
| Mikeneko Holmes (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Millipede - Centipede (USA/Europa) | SGB | 100,0 % très bien | 100,0 % très bien |
| Milon no Meikyuu Kumikyoku (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Milon's Secret Castle (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Miner 2049er (USA) | DMG | 100,5 % très bien | 99,3 % très bien |
| Minesweeper (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mini 4 Boy (Japan) [512-Byte-Kopierer-Header entfernt] | DMG | 99,9 % très bien | 97,9 % bien |
| Mini 4 Boy II - Final Evolution (Japan) | SGB | 99,9 % très bien | 99,4 % très bien |
| Mini Putt (Japan) | DMG | 100,3 % très bien | 97,9 % bien |
| Minolta Camera Test Cart 2420 (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Miracle Adventure of Esparks (Japan) | DMG | 100,1 % très bien | 99,5 % très bien |
| Missile Command (Europa) | CGB | 88,5 % jouable | 90,7 % jouable |
| Missile Command (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Mission Impossible (Europa) | CGB | 99,8 % très bien | 97,6 % bien |
| MMs Minis Madness (Deutschland) | CGB | 99,6 % très bien | 99,0 % très bien |
| Mobile Police Patlabor (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mogu Mogu Gombo (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Mogu Mogu Q (Japan) | SGB | 99,3 % très bien | 98,9 % très bien |
| Mogura De Pon! (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Moguranya (Japan) | SGB | 99,5 % très bien | 98,7 % très bien |
| Mole Mania (USA) | SGB | 99,5 % très bien | 98,7 % très bien |
| Momotarou Collection (Japan) | SGB | 99,9 % très bien | 95,8 % bien |
| Momotarou Collection 2 (SGB Enhanced) (Japan) | SGB | 99,8 % très bien | 99,5 % très bien |
| Momotarou Dengeki (Japan) | DMG | 100,0 % très bien | 97,6 % bien |
| Momotarou Dengeki 2 (Japan) | SGB | 99,8 % très bien | 97,3 % bien |
| Momotarou Densetsu Gaiden (Japan) | DMG | 100,0 % très bien | 97,0 % bien |
| Momotetsu Jr. (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Monde Perdu, Le - Jurassic Park (Frankreich) (SGB Enhanced) | SGB | 100,0 % très bien | 96,3 % bien |
| Monkey Puncher (Europa) | CGB | 99,9 % très bien | 99,2 % très bien |
| Monopoly (Europa) | DMG | 100,1 % très bien | 100,0 % très bien |
| Monopoly (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Monopoly (USA) | DMG | 100,1 % très bien | 100,0 % très bien |
| Monster Maker (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Monster Maker - Barcode Saga (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Monster Maker 2 (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Monster Max (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| Monster Race (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 97,7 % bien |
| Monster Race Other (Japan) | SGB | 100,0 % très bien | 96,3 % bien |
| Monster Truck (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Monster Truck Wars (USA) | DMG | 100,5 % très bien | 100,1 % très bien |
| Monsters, Inc. (En/Es/Nl) (Europa) | CGB | 99,4 % très bien | 89,5 % jouable |
| Monsters, Inc. (En/Fr/It) (Europa) | CGB | 99,4 % très bien | 89,5 % jouable |
| Monsters, Inc. (Rev 1) (Europa) | CGB | 99,4 % très bien | 89,4 % jouable |
| Montezuma's Return (Europa) | DMG | 100,1 % très bien | 99,1 % très bien |
| Montezumas Return (Europa) | CGB | 96,8 % bien | 96,1 % bien |
| Moomin's Tale (USA) | CGB | 99,0 % très bien | 98,5 % très bien |
| Moorhuhn 2 - Die Jagd geht weiter (Deutschland) | CGB | 97,5 % bien | 86,2 % jouable |
| Moorhuhn 3 - ...Es Gibt Huhn! (Europa) | CGB | 99,0 % très bien | 84,8 % jouable |
| Mortal Kombat & Mortal Kombat II (USA/Europa) | DMG | 100,0 % très bien | 92,8 % bien |
| Mortal Kombat (Japan) | DMG | 100,0 % très bien | 89,6 % jouable |
| Mortal Kombat (USA) | DMG | 100,0 % très bien | 85,2 % jouable |
| Mortal Kombat 3 (Europa) | DMG | 100,2 % très bien | 91,8 % jouable |
| Mortal Kombat 3 (USA) | DMG | 100,2 % très bien | 91,3 % jouable |
| Mortal Kombat 4 (Deutschland) | CGB | 100,1 % très bien | 92,0 % bien |
| Mortal Kombat 4 (USA/Europa) | CGB | 100,1 % très bien | 92,4 % bien |
| Mortal Kombat I & II (Japan) | DMG | 100,0 % très bien | 92,8 % bien |
| Mortal Kombat II (Japan) | DMG | 100,1 % très bien | 98,6 % très bien |
| Mortal Kombat II (USA) | DMG | 100,1 % très bien | 98,6 % très bien |
| Motocross Maniacs (Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Motocross Maniacs (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Motocross Maniacs (Rev 1) (Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Motocross Maniacs (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Mousetrap Hotel (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mr Nutz (Europa) | CGB | 97,6 % bien | 94,1 % bien |
| Mr Nutz (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mr. Do! (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mr. Do! (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mr. Driller (Europa) | CGB | 89,9 % jouable | 86,5 % jouable |
| Mr. Gono no Baken Tekichu Jyutsu (Japan) | DMG | 101,7 % très bien | 101,7 % très bien |
| Ms. Pac-Man (Europa) | DMG | 100,3 % très bien | 97,6 % bien |
| Ms. Pac-Man (USA) | DMG | 100,3 % très bien | 97,6 % bien |
| Ms. Pac-Man - Special Colour Edition (GB Compatible) (Europa) | CGB | 97,9 % bien | 96,0 % bien |
| Muhammad Ali's Boxing (USA) | DMG | 100,0 % très bien | 85,5 % jouable |
| Mulan (USA) (SGB Enhanced) | SGB | 100,0 % très bien | 92,5 % bien |
| Mummy Returns, The (Europa) | CGB | 100,0 % très bien | 99,2 % très bien |
| Mummy, The (Europa) | CGB | 99,1 % très bien | 97,3 % bien |
| The Muppets (Europa) | CGB | 98,1 % très bien | 95,0 % bien |
| Musashi Road (Japan) | DMG | 100,0 % très bien | 97,6 % bien |
| Mysterium (Japan) | DMG | 102,3 % très bien | 100,7 % très bien |
| Mysterium (USA) | DMG | 102,2 % très bien | 100,8 % très bien |
| Mystic Quest (Deutschland) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mystic Quest (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mystic Quest (Frankreich) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mystic Quest (Welt) (Collection of Mana) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mystic Quest (Welt) (De) (Collection of Mana) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mystic Quest (Welt) (Fr) (Collection of Mana) | DMG | 100,0 % très bien | 100,0 % très bien |
| Mystical Ninja (USA) | SGB | 100,0 % très bien | 99,4 % très bien |
| Mystical Ninja Starring Goemon (SGB Enhanced) (Europa) | SGB | 100,0 % très bien | 99,4 % très bien |
| Nada Asatarou no Powerful Mahjong - Tsugi no Itte 100 Dai (Japan) | DMG | 101,7 % très bien | 101,6 % très bien |
| Nail'N Scale (USA) | DMG | 100,0 % très bien | 99,9 % très bien |
| Namco Classics (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Namco Gallery Vol.1 (Japan) | SGB | 100,0 % très bien | 96,5 % bien |
| Namco Gallery Vol.2 (Japan) | SGB | 100,5 % très bien | 99,9 % très bien |
| Namco Gallery Vol.3 (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| NanoLoop Music Generator (Europa) | DMG | 100,0 % très bien | 98,6 % très bien |
| Nanonote (Japan) | DMG | 101,8 % très bien | 101,8 % très bien |
| Nations, The - Land of Legends (Europa) | CGB | 75,0 % limité | 66,4 % limité |
| Navy Blue (Japan) | DMG | 102,0 % très bien | 98,7 % très bien |
| Navy Blue 90 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Navy Blue 98 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Navy Seals (USA) | DMG | 100,0 % très bien | 100,0 % très bien |
| NBA All Star Challenge (USA) | DMG | 100,1 % très bien | 96,0 % bien |
| NBA All Star Challenge 2 (Japan) | DMG | 100,0 % très bien | 94,4 % bien |
| NBA All Star Challenge 2 (USA) | DMG | 100,0 % très bien | 94,4 % bien |
| NBA In The Zone 2000 (Europa) | CGB | 99,6 % très bien | 85,9 % jouable |
| NBA Jam (USA) | DMG | 100,1 % très bien | 99,1 % très bien |
| NBA Jam - Tournament Edition (Japan) | DMG | 100,1 % très bien | 91,4 % jouable |
| NBA Jam - Tournament Edition (USA/Europa) | DMG | 100,1 % très bien | 91,5 % jouable |
| NBA Live 96 (USA) | SGB | 100,0 % très bien | 99,3 % très bien |
| NBA Pro '99 (Europa) | CGB | 99,4 % très bien | 84,4 % jouable |
| Nectaris GB (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Nekketsu Kouha Kunio-Kun - Bangai Rantou-Hen (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Nekojara (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Nemesis (Europa) | DMG | 100,3 % très bien | 98,6 % très bien |
| Nemesis (Japan) | DMG | 100,3 % très bien | 98,7 % très bien |
| Nemesis II (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Nemesis II - The Return of the Hero (Europa) | DMG | 100,0 % très bien | 99,3 % très bien |
| Net de Get - Minigame @ 100 (Japan) | CGB | 99,6 % très bien | 97,4 % bien |
| Nettou Garou 2 (Japan) | SGB | 100,3 % très bien | 90,9 % jouable |
| Nettou King of Fighters '95 (Japan) | SGB | 100,0 % très bien | 99,0 % très bien |
| Nettou King of Fighters '96 (Japan) | SGB | 100,2 % très bien | 99,2 % très bien |
| Nettou Samurai Spirits (Japan) | SGB | 101,9 % très bien | 101,8 % très bien |
| Nettou Samurai Spirits (Rev 1) (SGB Enhanced) (Japan) | SGB | 101,9 % très bien | 101,8 % très bien |
| Nettou Toushinden (Rev 1) (SGB Enhanced) (Japan) | SGB | 99,9 % très bien | 95,6 % bien |
| Nettou World Heroes 2 Jet (Japan) | SGB | 99,9 % très bien | 95,7 % bien |
| Nettou World Heroes 2 Jet (Japan) (Rev 1) (SGB Enhanced) | SGB | 99,9 % très bien | 96,4 % bien |
| The New Addams Family Series (Europa) | CGB | 58,9 % à peine jouable | 46,0 % à peine jouable |
| New Batman Adventures, The - Chaos in Gotham (Europa) | CGB | 99,5 % très bien | 96,2 % bien |
| New Chessmaster, The (Japan) | DMG | 100,8 % très bien | 100,5 % très bien |
| New SD Gundam (Japan) | SGB | 99,8 % très bien | 98,0 % très bien |
| NFL Football (USA) | DMG | 100,0 % très bien | 99,7 % très bien |
| NFL Quarterback Club (Japan) | DMG | 101,0 % très bien | 96,7 % bien |
| NFL Quarterback Club (USA) | DMG | 101,5 % très bien | 101,4 % très bien |
| NFL Quarterback Club 2 (USA) | DMG | 101,0 % très bien | 96,7 % bien |
| NFL Quarterback Club 96 (USA) | DMG | 101,3 % très bien | 98,5 % très bien |
| NHL Hockey '95 (USA) | SGB | 100,0 % très bien | 99,8 % très bien |
| NHL Hockey '96 (USA) | SGB | 100,0 % très bien | 88,5 % jouable |
| Nichibutsu Mahjong - Yoshimoto Gekijou (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Nigel Mansell's World Championship '92 (Europa) | DMG | 100,0 % très bien | 99,6 % très bien |
| Nihon Daiyou Soccer (Japan) | SGB | 99,5 % très bien | 92,9 % bien |
| Nihonshi Target 201 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Ninja Ryuukenden (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Ninja Spirit (Japan) | DMG | 100,0 % très bien | 99,7 % très bien |
| Ninku (Japan) | SGB | 99,7 % très bien | 93,7 % bien |
| Ninku Dai 2 - Ninku Sensou Hen (Japan) | SGB | 99,6 % très bien | 96,8 % bien |
| Nintama Eawase (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Nintama Rantarou - Ninjutsu Gakuen ni Nyuugakushou no Dan (Japan) | SGB | 100,2 % très bien | 100,1 % très bien |
| NIV Bible & the 20 Lost Levels of Joshua (USA) (Unl) | DMG | 100,0 % très bien | 100,0 % très bien |
| No Fear - Downhill Mountain Biking (Europa) | CGB | 89,9 % jouable | 76,0 % limité |
| Nobunaga no Yabou (Japan) | DMG | 101,6 % très bien | 101,6 % très bien |
| Noddy and the Birthday Party (Europa) | CGB | 96,7 % bien | 79,3 % limité |
| Nontan to Issho - Kurukuru Puzzle (Japan) | DMG | 100,0 % très bien | 98,8 % très bien |
| Noobow (Japan) | DMG | 100,3 % très bien | 100,3 % très bien |
| NYR - N.Y. Race (Europa) | CGB | 84,9 % jouable | 70,1 % limité |
| O'Leary Manager 2000 (Europa) | CGB | 94,1 % bien | 92,5 % bien |
| Obelix (Europa) | CGB | 99,9 % très bien | 96,1 % bien |
| Obelix (Europa) | SGB | 99,9 % très bien | 99,7 % très bien |
| Oddworld Adventures (USA/Europa) | DMG | 100,3 % très bien | 100,3 % très bien |
| Oddworld Adventures 2 (GB Compatible) (Europa) | CGB | 99,3 % très bien | 98,2 % très bien |
| Oira Jajamaru! Sekai Daibouken (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Olympic Summer Games (USA) | SGB | 100,0 % très bien | 98,8 % très bien |
| On the Tiles - Franky, Joe & Dirk (Europa) | DMG | 100,2 % très bien | 99,9 % très bien |
| Oni (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Oni 2 - Innin Densetsu (Japan) | DMG | 100,0 % très bien | 97,1 % bien |
| Oni 3 - Kuro no Hakaishin (Japan) | DMG | 99,5 % très bien | 97,1 % bien |
| Oni 4 - Kishin no Ketsuzoku (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Oni 5 - Innin wo Tsugumono (Japan) | SGB | 100,0 % très bien | 98,9 % très bien |
| Onigashima Pachinko Ten (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Operation C (Welt) (Contra Anniversary Collection) | DMG | 100,1 % très bien | 100,0 % très bien |
| Osawagase Penguin Boy (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Othello (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Othello (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Othello World (Japan) | SGB | 101,4 % très bien | 98,9 % très bien |
| Otogi Banasi Tai (Japan) | SGB | 100,1 % très bien | 100,1 % très bien |
| Otoko Jyuku (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Ottifanten - Kommando Stoertebeker (Deutschland) | CGB | 69,1 % limité | 59,8 % à peine jouable |
| Otto's Ottifanten (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Out Burst (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Pac-in-Time (Japan) | SGB | 94,2 % bien | 94,0 % bien |
| Pac-In-Time (SGB Enhanced) (Europa) | SGB | 94,3 % bien | 94,1 % bien |
| Pac-Man (Europa) | DMG | 100,0 % très bien | 99,3 % très bien |
| Pac-Man (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Pac-Man - Special Colour Edition (GB Compatible) (Europa) | CGB | 100,0 % très bien | 99,7 % très bien |
| Pac-Panic (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Pac-Panic (SGB Enhanced) (Europa) | SGB | 100,0 % très bien | 100,0 % très bien |
| Pachi-Slot Hisshou Guide GB (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pachi-Slot Kids (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Pachi-Slot Kids 2 (Japan) | DMG | 100,8 % très bien | 100,8 % très bien |
| Pachi-Slot Kids 3 (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Pachi-Slot World Cup '94 (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Pachinko CR Daiku no Gen San GB (Japan) | SGB | 100,0 % très bien | 98,5 % très bien |
| Pachinko Data Card - Chou Ataru Kun (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Pachinko Gaiden (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Pachinko Saiyuuki (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Pachinko Time (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Pachio Kun (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Pachio Kun - Game Gallery (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Pachio Kun - Puzzle Castle (Japan) | DMG | 97,0 % bien | 92,6 % bien |
| Pachio Kun 2 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Pachio Kun 3 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Painter Momo Pie (Japan) | DMG | 100,6 % très bien | 98,4 % très bien |
| Palamedes (Europa) | DMG | 97,0 % bien | 97,0 % bien |
| Palamedes (Japan) | DMG | 96,5 % bien | 96,5 % bien |
| Pang (Europa) | DMG | 100,1 % très bien | 90,6 % jouable |
| Papuwakunn (Japan) | DMG | 100,2 % très bien | 99,6 % très bien |
| Papyrus (Europa) | CGB | 100,0 % très bien | 99,4 % très bien |
| Parasol Stars (Europa) | DMG | 100,0 % très bien | 99,7 % très bien |
| Parasoru Hembei (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Parodius (Europa) | DMG | 100,0 % très bien | 99,8 % très bien |
| Parodius Da! (Japan) | DMG | 100,1 % très bien | 99,7 % très bien |
| Parts Collection - Medarot Kuma (Japan) | SGB | 100,0 % très bien | 98,8 % très bien |
| Parts Collection 2 (Japan) | SGB | 100,0 % très bien | 99,3 % très bien |
| Peetan (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Penguin Kun Wars VS (Japan) | DMG | 100,1 % très bien | 99,9 % très bien |
| Penguin Land (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Penta Dragon (Japan) | DMG | 96,8 % bien | 87,9 % jouable |
| PGA Tour '96 (USA) | SGB | 100,0 % très bien | 96,9 % bien |
| Phantasm (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Phantom Air Mission (Europa) | DMG | 100,0 % très bien | 99,3 % très bien |
| Pierre le Chef is... Out to Lunch (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Pinball - 66hiki no Wani Daikoushin! (Japan) | DMG | 100,3 % très bien | 99,9 % très bien |
| Pinball Dreams (USA/Europa) | DMG | 100,1 % très bien | 92,4 % bien |
| Pinball Party (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Pingu - Sekai de 1ban Genki na Penguin (Japan) | DMG | 100,2 % très bien | 100,0 % très bien |
| Pinocchio (Europa) | DMG | 100,0 % très bien | 93,5 % bien |
| Pipe Dream (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Pitman (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Planet of the Apes (Europa) | CGB | 99,7 % très bien | 90,2 % jouable |
| Player Manager 2001 (Europa) | CGB | 90,4 % jouable | 86,2 % jouable |
| Pocket Bass Fishing (Japan) | DMG | 100,5 % très bien | 98,2 % très bien |
| Pocket Battle (Japan) | DMG | 100,0 % très bien | 98,6 % très bien |
| Pocket Bomberman (Japan) | SGB | 99,9 % très bien | 98,2 % très bien |
| Pocket Camera (Japan) – **non pris en charge** | SGB | 73,1 % limité | 75,6 % limité |
| Pocket Densha (Japan) | SGB | 100,0 % très bien | 99,3 % très bien |
| Pocket Family (Japan) | SGB | 100,8 % très bien | 99,7 % très bien |
| Pocket Golf (Japan) | DMG | 100,2 % très bien | 98,3 % très bien |
| Pocket GT 2005 (Unl) | CGB | 100,0 % très bien | 97,4 % bien |
| Pocket Jockey (Japan) | SGB | 100,0 % très bien | 99,7 % très bien |
| Pocket Kyoro-chan (Japan) | SGB | 99,3 % très bien | 99,2 % très bien |
| Pocket Love (Japan) | SGB | 100,0 % très bien | 99,4 % très bien |
| Pocket Love 2 (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pocket Mahjong (Japan) | DMG | 100,3 % très bien | 99,8 % très bien |
| Pocket Monsters - Aka (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Pocket Monsters - Aka (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Pocket Monsters - Ao (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pocket Monsters - Crystal Version (Japan) | CGB | 100,5 % très bien | 100,3 % très bien |
| Pocket Monsters - Midori (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pocket Monsters - Midori (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pocket Monsters - Pikachu (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Pocket Monsters - Pikachu (Rev 2) (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Pocket Monsters - Pikachu (Rev 3) (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Pocket Monsters - Pikachu (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Pocket Music (Europa) | CGB | 97,5 % bien | 78,1 % limité |
| Pocket Puyo Puyo 2 Tsuu (Japan) | SGB | 100,1 % très bien | 99,7 % très bien |
| Pocket Puyo Puyo Tsuu (Rev 1) (SGB Enhanced) (NP) (Japan) | SGB | 100,1 % très bien | 99,7 % très bien |
| Pocket Racing (Europa) | CGB | 100,0 % très bien | 97,2 % bien |
| Pocket Shougi (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pocket Soccer (USA) | CGB | 68,5 % limité | 59,4 % à peine jouable |
| Pocket Sonar (Japan) | DMG | 100,7 % très bien | 97,4 % bien |
| Pocket Stadium (Japan) | DMG | 101,4 % très bien | 101,0 % très bien |
| Pocket Voice Multi-ROM Menu V2.0 (Unl) | DMG | 100,0 % très bien | 100,0 % très bien |
| Pokemon - Blaue Edition (Deutschland) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pokemon - Blue Version (USA/Europa) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pokemon - Edicion Amarilla - Edicion Especial Pikachu (CGB+SGB Enhanced) (S) | CGB | 100,0 % très bien | 100,0 % très bien |
| Pokemon - Edicion Azul (SGB Enhanced) (S) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pokemon - Edicion Roja (SGB Enhanced) (S) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pokemon - Gelbe Edition - Special Pikachu Edition CGBSGB (Deutschland) | CGB | 100,0 % très bien | 100,0 % très bien |
| Pokemon - Gold Version (USA, Europa) | CGB | 100,0 % très bien | 99,3 % très bien |
| Pokemon - Kristall-Edition (Deutschland) | CGB | 100,0 % très bien | 99,6 % très bien |
| Pokemon - Prisma | CGB | 99,3 % très bien | 97,3 % bien |
| Pokemon - Rote Edition (Deutschland) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pokemon - Silberne Edition (Deutschland) | CGB | 100,0 % très bien | 99,6 % très bien |
| Pokemon - Version Argent (Frankreich) | CGB | 100,0 % très bien | 99,4 % très bien |
| Pokemon - Version Bleue (SGB Enhanced) (Frankreich) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pokemon - Version Cristal (Frankreich) | CGB | 100,0 % très bien | 99,4 % très bien |
| Pokemon - Version Jaune - Edition Speciale Pikachu (CGB+SGB Enhanced) (Frankreich) | CGB | 100,0 % très bien | 100,0 % très bien |
| Pokemon - Version Or (Frankreich) | CGB | 100,0 % très bien | 99,4 % très bien |
| Pokemon - Version Rouge (SGB Enhanced) (Frankreich) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pokemon - Versione Blu (SGB Enhanced) (I) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pokemon - Versione Gialla - Speciale Edizione Pikachu (CGB+SGB Enhanced) (I) | CGB | 100,0 % très bien | 100,0 % très bien |
| Pokemon - Versione Rossa (SGB Enhanced) (I) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pokemon - Yellow Version - Special Pikachu Edition (GBC, SGB Enhanced) (USA/Europa) | CGB | 100,0 % très bien | 100,0 % très bien |
| Pokemon Blue Full Color Hack (gen2) | CGB | 96,9 % bien | 96,9 % bien |
| Pokemon Blue Full Color Hack (vanilla) | CGB | 96,9 % bien | 96,9 % bien |
| Pokemon Green (USA) | SGB | 100,0 % très bien | 100,0 % très bien |
| Pokemon Pinball (Europa) | CGB | 100,4 % très bien | 95,8 % bien |
| Pokemon Puzzle Challenge (Europa) | CGB | 97,0 % bien | 88,4 % jouable |
| Pokemon Red (USA/Europa) | SGB | 100,0 % très bien | 99,9 % très bien |
| Pokemon Red Full Color Hack (gen2) | CGB | 96,9 % bien | 96,9 % bien |
| Pokemon Red Full Color Hack (vanilla) | CGB | 96,9 % bien | 96,9 % bien |
| Pokemon Red-Blue 2-in-1 (Unl) [S] | SGB | 100,6 % très bien | 100,6 % très bien |
| Pokemon Trading Card Game (Europa) | CGB | 98,4 % très bien | 95,4 % bien |
| Pokemon Trading Card Game E EnEsIt (Rev, 1) | CGB | 98,4 % très bien | 95,4 % bien |
| Pokemon Trading Card Game E EnFrDe | CGB | 98,4 % très bien | 95,3 % bien |
| Pokemon Trading Card Game E EnFrDe (Rev, 1) | CGB | 98,4 % très bien | 95,3 % bien |
| Pokonyan! - Yume no Daibouken (Japan) | SGB | 99,9 % très bien | 95,2 % bien |
| polishedcrystal-3.2.3 | CGB | 98,9 % très bien | 97,8 % bien |
| Ponta to Hinako no Chindouchuu - Yuutou Hen (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Pooh and Tiggers Hunny Safari (Europa) | CGB | 97,4 % bien | 91,0 % jouable |
| Pop 'N TwinBee (Europa) | DMG | 100,0 % très bien | 99,6 % très bien |
| Pop'n Pop (Europa) | CGB | 85,0 % jouable | 70,9 % limité |
| Popeye (Japan) | DMG | 100,0 % très bien | 99,5 % très bien |
| Popeye 2 (Europa) | DMG | 100,1 % très bien | 99,6 % très bien |
| Popeye 2 (Japan) | DMG | 100,1 % très bien | 99,6 % très bien |
| Popeye 2 (Japan) (Rev 1) | DMG | 100,1 % très bien | 99,7 % très bien |
| Populous (Europa) | DMG | 98,6 % très bien | 91,4 % jouable |
| Populous (Japan) | DMG | 98,6 % très bien | 91,1 % jouable |
| Power Mission (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Power Mission (Rev 1) (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Power Pro GB (Japan) | SGB | 100,0 % très bien | 95,0 % bien |
| Power Pro GB (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 94,6 % bien |
| Power Quest (Europa) | CGB | 99,8 % très bien | 98,3 % très bien |
| Power Quest - Gekitou Power Modeler (Japan) | SGB | 100,2 % très bien | 95,6 % bien |
| Power Racer (Europa) | DMG | 100,5 % très bien | 100,5 % très bien |
| The Powerpuff Girls - Bad Mojo Jojo (Europa) | CGB | 99,7 % très bien | 92,2 % bien |
| The Powerpuff Girls - Battle Him (Europa) | CGB | 98,9 % très bien | 95,7 % bien |
| The Powerpuff Girls - Bulle Contre Lui (Frankreich) | CGB | 97,5 % bien | 85,5 % jouable |
| The Powerpuff Girls - LAffreux Mojo Jojo (Frankreich) | CGB | 99,6 % très bien | 91,7 % jouable |
| The Powerpuff Girls - Paint the Townsville Green (Europa) | CGB | 99,6 % très bien | 87,8 % jouable |
| The Powerpuff Girls - Panique A Townsville (Frankreich) | CGB | 99,4 % très bien | 90,1 % jouable |
| Prehistorik Man (Japan) | DMG | 94,5 % bien | 86,7 % jouable |
| Pri Pri - Primitive Princess! (Japan) | DMG | 100,0 % très bien | 98,8 % très bien |
| Prince Naseem Boxing (Europa) | CGB | 99,1 % très bien | 84,4 % jouable |
| Prince of Persia (Europa) | DMG | 100,0 % très bien | 99,6 % très bien |
| Prince of Persia (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Prince YehRude (Unl) | DMG | 100,0 % très bien | 100,0 % très bien |
| Pro Foot (Frankreich) | CGB | 72,9 % limité | 63,3 % limité |
| Pro Mahjong Kiwame GB (Japan) | SGB | 99,9 % très bien | 99,9 % très bien |
| Pro Pool (Europa) | CGB | 62,1 % limité | 61,1 % limité |
| Pro Soccer (Japan) | DMG | 100,1 % très bien | 96,3 % bien |
| Pro Wrestling (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Probotector (Europa) | DMG | 100,1 % très bien | 99,9 % très bien |
| Probotector (Welt) (Contra Anniversary Collection) | DMG | 100,1 % très bien | 100,1 % très bien |
| Probotector 2 (Europa) | SGB | 100,1 % très bien | 97,0 % bien |
| Prophecy - The Viking Child (Europa) | DMG | 100,0 % très bien | 99,6 % très bien |
| Puchi Carat (Europa) | CGB | 100,1 % très bien | 99,8 % très bien |
| Purikura Pocket - Fukanzen Joshikousei Manual (Japan) | SGB | 100,0 % très bien | 98,1 % très bien |
| Purikura Pocket - Fukanzen Joshikousei Manual (Japan) (Rev 1) (NP) | SGB | 100,0 % très bien | 98,1 % très bien |
| Purikura Pocket 2 - Kareshi Kaizou Daisakusen (Japan) | SGB | 99,9 % très bien | 98,7 % très bien |
| Purikura Pocket 3 - Talent Debut Daisakusen (Japan) | SGB | 99,9 % très bien | 99,7 % très bien |
| Puyo Puyo (Japan) | SGB | 100,0 % très bien | 98,1 % très bien |
| Puyo Puyo (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 98,7 % très bien |
| Puzzle Bobble GB (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Puzzle Boy (Japan) | DMG | 100,1 % très bien | 97,4 % bien |
| Puzzle Boy II (Japan) | DMG | 100,0 % très bien | 99,2 % très bien |
| Puzzle Nintama Rantarou (Japan) | SGB | 100,0 % très bien | 99,8 % très bien |
| Puzzle Road (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Puzzled (Europa) | CGB | 99,5 % très bien | 93,5 % bien |
| Puzznic (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Q Billion (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Q-bert II (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Q-bert II (USA/Europa) | DMG | 100,1 % très bien | 100,1 % très bien |
| QIX (Welt) | DMG | 100,0 % très bien | 99,8 % très bien |
| Qix Adventure (Europa) | CGB | 74,4 % limité | 74,1 % limité |
| Quarth (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Quest for Camelot (Europa) | CGB | 100,1 % très bien | 99,9 % très bien |
| Quiz Nihon Mukashibanashi - Athena no Hatena (Japan) | DMG | 100,8 % très bien | 100,8 % très bien |
| Quiz Sekai ha Show by Shoubai!! (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| R-Type (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| R-Type II (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Racing Mini 4WD (Japan) | SGB | 99,9 % très bien | 97,1 % bien |
| Racing Mini 4WD - Let's Go!! MAX (Japan) | SGB | 100,0 % très bien | 97,3 % bien |
| Racing Tamashii (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Radar Mission (USA/Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Radikal Bikers E Prototype | CGB | 82,3 % jouable | 74,3 % limité |
| Raging Fighter (USA/Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Railway (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % très bien | 100,0 % très bien |
| Rainbow Islands (Europa) | CGB | 99,6 % très bien | 99,1 % très bien |
| Rainbow Prince (Unl) | DMG | 100,0 % très bien | 97,4 % bien |
| Rampart (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Ranma Nibun no Ichi (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Ranma Nibun no Ichi - Kakugeki!! (Japan) | DMG | 100,1 % très bien | 99,1 % très bien |
| Ranma Nibun no Ichi - Part 2 (Japan) | DMG | 100,0 % très bien | 99,7 % très bien |
| Ray-Thunder (Japan) | DMG | 100,0 % très bien | 95,5 % bien |
| Rayman (Europa) | CGB | 97,2 % bien | 92,7 % bien |
| Rayman 2 - The Great Escape Europe EnFrDeEsIt | CGB | 90,8 % jouable | 85,7 % jouable |
| Ready 2 Rumble Boxing (Europa) | CGB | 93,4 % bien | 89,4 % jouable |
| Real Bout Special (Japan) | SGB | 100,1 % très bien | 99,0 % très bien |
| Red Arremer - Makai-Mura Gaiden (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Rekishi Masters 512 (Japan) | DMG | 101,4 % très bien | 97,1 % bien |
| Rekishi Nendai Anki Point 240 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Renju Club (Japan) | SGB | 99,9 % très bien | 98,1 % très bien |
| Rentaiou (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Reservoir Rat (Europa) | DMG | 100,1 % très bien | 97,3 % bien |
| Reservoir Rat (Europa) | CGB | 95,6 % bien | 88,3 % jouable |
| Resident Evil Gaiden (Europa) | CGB | 99,8 % très bien | 97,9 % bien |
| Retrieve (Japan) | SGB | 99,9 % très bien | 99,7 % très bien |
| Return of the Ninja (Europa) | CGB | 73,2 % limité | 74,9 % limité |
| Riddick Bowe Boxing (Europa) | DMG | 100,0 % très bien | 99,8 % très bien |
| Ring Rage (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Rip-Tide Racer (Europa) | CGB | 100,0 % très bien | 99,2 % très bien |
| Roadster (Japan) | DMG | 100,1 % très bien | 93,9 % bien |
| Roadsters Trophy (Europa) | CGB | 100,0 % très bien | 100,0 % très bien |
| Robin Hood (Europa) | CGB | 99,5 % très bien | 96,8 % bien |
| Robin Hood - Prince of Thieves (Deutschland) | DMG | 100,0 % très bien | 97,1 % bien |
| Robin Hood - Prince of Thieves (Europa) | DMG | 100,0 % très bien | 97,1 % bien |
| Robin Hood - Prince of Thieves (Frankreich) | DMG | 100,0 % très bien | 97,0 % bien |
| Robin Hood - Prince of Thieves (S) | DMG | 100,0 % très bien | 96,9 % bien |
| Robocop (Japan) | DMG | 100,0 % très bien | 98,0 % très bien |
| RoboCop (Rev 1) (USA/Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Robocop (USA) | CGB | 82,0 % jouable | 81,7 % jouable |
| Robocop 2 (Japan) | DMG | 100,0 % très bien | 95,8 % bien |
| RoboCop versus The Terminator (Europa) | DMG | 100,0 % très bien | 99,3 % très bien |
| Robot Wars - Metal Mayhem (Europa) | CGB | 91,5 % jouable | 84,8 % jouable |
| Rock'n Monster!! (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Rocket Racer - La glisse De Lextreme (Frankreich) | CGB | 89,5 % jouable | 74,7 % limité |
| Rockman World (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Rockman World 2 (Japan) | DMG | 100,1 % très bien | 99,9 % très bien |
| Rockman World 3 (Japan) | DMG | 100,1 % très bien | 89,4 % jouable |
| Rockman World 4 (Japan) | DMG | 100,0 % très bien | 98,0 % très bien |
| Rockman World 5 (Japan) | SGB | 100,0 % très bien | 96,1 % bien |
| Rodland (Europa) | DMG | 100,1 % très bien | 99,9 % très bien |
| Rodland (Japan) | DMG | 100,1 % très bien | 99,9 % très bien |
| Roger Clemens MVP Baseball (Japan) | DMG | 100,0 % très bien | 98,3 % très bien |
| Roland Garros French Open (Europa) | CGB | 99,9 % très bien | 99,3 % très bien |
| Ronaldo V.Football (Europa) | CGB | 98,1 % très bien | 97,7 % bien |
| Roswell Conspiracies - Aliens, Myths & Legends (Europa) | CGB | 84,5 % jouable | 76,2 % limité |
| Rubble Saver (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Rubble Saver II (Japan) | DMG | 100,0 % très bien | 99,4 % très bien |
| Rugrats - Typisch Angelica (Deutschland) | CGB | 99,2 % très bien | 98,9 % très bien |
| Rugrats Movie, The (USA) | CGB | 98,9 % très bien | 98,1 % très bien |
| Sa-Ga 2 - Hihou Densetsu (Rev 1) (Japan) | DMG | 100,0 % très bien | 98,4 % très bien |
| Sa-Ga 2 - Hihou Densetsu (Welt) (Ja) (Rev 1) (Collection of SaGa) | DMG | 100,0 % très bien | 98,4 % très bien |
| Sa-Ga 3 - Jikuu no Hasha (Welt) (Ja) (Collection of SaGa) | DMG | 100,0 % très bien | 98,3 % très bien |
| Sabrina - The Animated Series - Zapped (Europa) | CGB | 98,7 % très bien | 94,6 % bien |
| SaGa 2 - Hihou Densetsu (Japan) | DMG | 100,0 % très bien | 98,4 % très bien |
| SaGa 3 - Jikuu no Hasha (Japan) | DMG | 100,0 % très bien | 98,3 % très bien |
| Sagaia (Japan) | DMG | 100,0 % très bien | 99,5 % très bien |
| Same Game (Japan) | SGB | 99,8 % très bien | 97,5 % bien |
| Sangokushi - GameBoy Han (Japan) | DMG | 100,9 % très bien | 97,9 % bien |
| Sanrio Carnival (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Sanrio Carnival 2 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Sanrio Uranai Party (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Sanrio Uranai Party (Rev 1) (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Santa Claus Junior (Europa) | CGB | 93,8 % bien | 83,4 % jouable |
| Satoru Nakajima - F-1 Hero '91 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Satoru Nakajima - F-1 Hero - The Graded Driver '92 (Japan) | DMG | 100,0 % très bien | 97,2 % bien |
| Schiffe Versenken (Deutschland) | DMG | 100,4 % très bien | 100,4 % très bien |
| Scotland Yard (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Scrabble (Europa) | CGB | 88,7 % jouable | 85,9 % jouable |
| SD Command Gundam - G-Arms (Deutschland) | DMG | 100,0 % très bien | 100,0 % très bien |
| SD Gundam Gaiden - Lacroan' Heroes (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| SD Hiryuu no Ken Gaiden (Japan) | SGB | 100,1 % très bien | 99,6 % très bien |
| SD Hiryuu no Ken Gaiden 2 (Japan) (SGB Enhanced) | SGB | 100,1 % très bien | 99,8 % très bien |
| SD Lupin III - Kinko Yaburi Daisakusen (Japan) | DMG | 100,3 % très bien | 95,9 % bien |
| SD Saint Seiya Paradise (Japan) | DMG | 100,0 % très bien | 99,0 % très bien |
| SD Sengokuden - Kunitori Monogatari (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| SD Sengokuden 2 - Tenka Touitsu Hen (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| SD Sengokuden 3 - Chijou Saikyou Hen (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Sea Battle (Europa) | DMG | 100,3 % très bien | 100,3 % très bien |
| Seaside Volley (Japan) | DMG | 100,1 % très bien | 99,9 % très bien |
| Seiken Densetsu (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Seiken Densetsu - Final Fantasy Gaiden (Japan) (Seiken Densetsu Collection) | DMG | 100,0 % très bien | 100,0 % très bien |
| Selection - Erabareshi Mono (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Selection I & II (Japan) | SGB | 100,1 % très bien | 100,1 % très bien |
| Selection II (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Sengoku Ninja-kun - Ninja Taro (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Sensible Soccer - European Champions (Europa) | DMG | 100,0 % très bien | 99,5 % très bien |
| Serpent (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Sesame Street - Elmo's 123s (GB Compatible) (Europa) | CGB | 100,2 % très bien | 99,3 % très bien |
| Sesame Street - Elmo's ABCs (GB Compatible) (Europa) | CGB | 100,2 % très bien | 98,1 % très bien |
| Sesame Street Sports (Europa) | CGB | 86,5 % jouable | 88,9 % jouable |
| Sewing Machine Operation Software (Europa) (En/Fr/De/It) (GB Compatible) | CGB | 100,0 % très bien | 96,6 % bien |
| Shadow Warriors (Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Shanghai (Activision) (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Shanghai (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Shanghai Pocket (Japan) | SGB | 100,1 % très bien | 99,2 % très bien |
| Shantae (USA) | CGB | 92,0 % bien | 73,4 % limité |
| Shelly Club (Europa) (En/Fr/De/Es/It) | CGB | 99,9 % très bien | 98,5 % très bien |
| Shikakui Atama wo Maruku Suru (Japan) | DMG | 101,3 % très bien | 100,9 % très bien |
| Shikakui Atama wo Maruku Suru - Nanmon no Shou (Japan) | DMG | 100,0 % très bien | 90,6 % jouable |
| Shikinjou (Japan) | DMG | 100,7 % très bien | 100,1 % très bien |
| Shin Nihon Pro Wrestling Tokon Sanjushi (Japan) | DMG | 100,1 % très bien | 97,7 % bien |
| Shinri Game 2, The - Daihan Hen (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Shinri Game, The (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Shippo de Bun! (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Shisenshou - Match-Mania (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Shonen Ashibe - Yuuenchi Panic (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Shou Hyper Fish (Japan) | SGB | 100,3 % très bien | 98,9 % très bien |
| Shougi (Japan) | DMG | 99,3 % très bien | 99,3 % très bien |
| Shougi Saikyou (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Shougi Saikyou (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Shuyaku Sentai Irem Fighter (Japan) | DMG | 100,0 % très bien | 97,6 % bien |
| Simpsons, The - Bart & the Beanstalk (Japan) | DMG | 100,7 % très bien | 92,1 % bien |
| Skate or Die - Bad 'N Rad (Europa) | DMG | 100,2 % très bien | 99,8 % très bien |
| Sky Ace (Sachen 4-in-1 Vol. 7) (Unl) | DMG | 100,1 % très bien | 86,6 % jouable |
| SMARTCOM (Europa) (Unl) | CGB | injouable | injouable |
| Smurfs 2, The (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Smurfs 3, The (Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Smurfs Nightmare, The (Europa) | CGB | 100,0 % très bien | 93,7 % bien |
| Smurfs, The (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Smurfs, The (Rev 1) (SGB Enhanced) (USA/Europa) | SGB | 100,0 % très bien | 98,2 % très bien |
| Sneaky Snakes (USA/Europa) | DMG | 100,2 % très bien | 100,2 % très bien |
| Snoopy - Magic Show (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Snoopy no Hajimete no Otsukai (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Snoopy Tennis (Europa) | CGB | 88,0 % jouable | 77,6 % limité |
| Snow Bros Jr. (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Snow Brothers (Europa) | DMG | 100,0 % très bien | 99,8 % très bien |
| Snow White and the Seven Dwarfs (Europa) (M9) | CGB | 99,7 % très bien | 96,7 % bien |
| SnowCross (Europa) | CGB | 91,3 % jouable | 90,4 % jouable |
| Soccer (EA) | SGB | 100,1 % très bien | 91,4 % jouable |
| Soccer (Japan) | DMG | 100,5 % très bien | 90,5 % jouable |
| Soccer Boy (Japan) | DMG | 100,2 % très bien | 99,0 % très bien |
| Soccer Manager (Europa) | CGB | 67,2 % limité | 68,4 % limité |
| SolarStriker (Welt) | DMG | 100,0 % très bien | 100,0 % très bien |
| Soldam (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Solitaire (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Solomon's Club (Europa) | DMG | 100,1 % très bien | 100,0 % très bien |
| Solomon's Club (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Sonic 3D Blast 5 (Unl) | DMG | 111,1 % très bien | 111,1 % très bien |
| Sonic 6 (Unl) | DMG | 100,0 % très bien | 96,6 % bien |
| Soreyuke! Speedy Gonzales (Japan) | DMG | 100,0 % très bien | 99,4 % très bien |
| Soreyuke!! Kid (Japan) | DMG | 100,2 % très bien | 98,8 % très bien |
| Soukoban (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Soukoban 2 (Japan) | DMG | 100,1 % très bien | 99,9 % très bien |
| Space Invaders (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Spacestation Silicon Valley (Europa) | CGB | 98,5 % très bien | 90,6 % jouable |
| Spanky's Quest (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Spartan X (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Speedball 2 - Brutal Deluxe (USA/Europa) | DMG | 100,0 % très bien | 99,3 % très bien |
| Spider-Man (Frankreich) | CGB | 99,2 % très bien | 94,9 % bien |
| Spirit of F-1, The (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Spiritual Warfare (USA) (Unl) | DMG | 117,7 % très bien | 100,2 % très bien |
| Spirou - La Panque Mecanique (Europa) | CGB | 99,9 % très bien | 92,1 % bien |
| Splitz (Europa) | DMG | 100,0 % très bien | 99,6 % très bien |
| Splitz (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Sports Collection (Japan) | DMG | 100,3 % très bien | 98,9 % très bien |
| Spot (Japan) | DMG | 100,2 % très bien | 100,1 % très bien |
| Spot - The Cool Adventure (Japan) | DMG | 100,0 % très bien | 97,0 % bien |
| Spot - The Video Game (Europa) | DMG | 100,2 % très bien | 100,1 % très bien |
| Spy vs. Spy (Europa) | CGB | 98,7 % très bien | 98,6 % très bien |
| SS Spinner - Yo for it (Japan) | SGB | 100,1 % très bien | 94,9 % bien |
| Star Sweep (Japan) | SGB | 100,1 % très bien | 99,8 % très bien |
| Star Trek - Generations - Beyond the Nexus (Europa) | SGB | 100,0 % très bien | 100,0 % très bien |
| Star Trek - The Next Generation (Deutschland) | DMG | 100,4 % très bien | 100,0 % très bien |
| Star Trek - The Next Generation (S) | DMG | 100,4 % très bien | 100,0 % très bien |
| Star Wars (Europa) | DMG | 100,0 % très bien | 98,3 % très bien |
| Star Wars (Rev 1) (USA/Europa) | DMG | 100,0 % très bien | 98,2 % très bien |
| Star Wars - The Empire Strikes Back (USA/Europa) | DMG | 100,0 % très bien | 91,9 % jouable |
| Star Wars Episode I - Obi-Wan's Adventures (Europa) | CGB | 87,8 % jouable | 77,9 % limité |
| Stranded Kids (Europa) | CGB | 98,7 % très bien | 96,0 % bien |
| Street Fighter Alpha - Warriors' Dreams (Europa) | CGB | 99,2 % très bien | 93,7 % bien |
| Street Fighter II (Japan) | SGB | 100,0 % très bien | 99,8 % très bien |
| Street Fighter II (USA/Europa) | SGB | 100,0 % très bien | 99,9 % très bien |
| Street Racer (Japan) | DMG | 100,2 % très bien | 99,8 % très bien |
| Street Rider (Sachen 4-in-1 Vol. 1) (Unl) | DMG | 100,0 % très bien | 89,1 % jouable |
| Stuart Little - The Journey Home (Fr/De) (Europa) | CGB | 99,2 % très bien | 92,3 % bien |
| Sumou Fighter - Toukaidou Basho (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Super Ayanami Discovery SlideShow V1.1 (Unl) | DMG | 100,0 % très bien | 98,6 % très bien |
| Super B-Daman - Fighting Phoenix (SGB Enhanced) (Japan) | SGB | 100,2 % très bien | 98,1 % très bien |
| Super Battletank (Europa) | DMG | 100,2 % très bien | 99,3 % très bien |
| Super Bikkuriman - Densetsu no Sekiban (Japan) | DMG | 100,0 % très bien | 98,1 % très bien |
| Super Black Bass Pocket (Japan) | SGB | 100,1 % très bien | 98,4 % très bien |
| Super Black Bass Pocket 2 (Japan) | SGB | 98,6 % très bien | 97,8 % bien |
| Super Bombliss (Japan) | SGB | 100,2 % très bien | 98,2 % très bien |
| Super Breakout! (Europa) | CGB | 100,0 % très bien | 100,0 % très bien |
| Super Chase H.Q. (USA/Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Super Chinese Fighter GB (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Super Chinese Land (Japan) | DMG | 100,2 % très bien | 100,0 % très bien |
| Super Chinese Land 1.2.3.Dash (Japan) | SGB | 100,2 % très bien | 100,1 % très bien |
| Super Chinese Land 2 (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Super Chinese Land 3 (Japan) | SGB | 100,1 % très bien | 100,0 % très bien |
| Super Donkey Kong GB (SGB Enhanced) (Japan) | SGB | 100,0 % très bien | 92,4 % bien |
| Super Hunchback (Europa) | DMG | 100,0 % très bien | 99,0 % très bien |
| Super Hunchback (Japan) | DMG | 100,0 % très bien | 99,0 % très bien |
| Super James Pond (Europa) | DMG | 100,1 % très bien | 99,6 % très bien |
| Super Mario 4 (Unl) [p1] | DMG | 100,1 % très bien | 99,0 % très bien |
| Super Mario Bros. Deluxe (USA/Europa) | CGB | 99,8 % très bien | 98,8 % très bien |
| Super Mario Land (Welt) | DMG | 100,1 % très bien | 100,0 % très bien |
| Super Mario Land (Welt) (Rev 1) | DMG | 100,1 % très bien | 100,0 % très bien |
| Super Mario Land 2 - 6 Golden Coins (Rev 1) (USA/Europa) | DMG | 100,1 % très bien | 99,6 % très bien |
| Super Mario Land 2 - 6 Golden Coins (USA/Europa) | DMG | 100,1 % très bien | 99,6 % très bien |
| Super Mario Land 2 - 6 Golden Coins Rev 2 (USA/Europa) | DMG | 100,1 % très bien | 99,6 % très bien |
| Super Mario Land 2 - 6-tsu no Kinka (Japan) | DMG | 100,1 % très bien | 99,6 % très bien |
| Super Mario Land 2 - 6-tsu no Kinka (Rev 1) (Japan) | DMG | 100,1 % très bien | 99,6 % très bien |
| Super Mario Land 2 - 6-tsu no Kinka (Rev 2) (Japan) | DMG | 100,1 % très bien | 99,6 % très bien |
| Super Momotarou Dentetsu (Japan) | DMG | 100,2 % très bien | 97,0 % bien |
| Super Momotarou Dentetsu II (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Super Pachinko Taisen (Japan) | SGB | 100,0 % très bien | 99,4 % très bien |
| Super R.C. Pro-Am (USA/Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Super Robot Taisen (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Super Snakey (Japan) | SGB | 99,9 % très bien | 99,8 % très bien |
| Super Street Basketball (Japan) | DMG | 100,2 % très bien | 98,8 % très bien |
| Super Street Basketball 2 (Japan) | SGB | 100,2 % très bien | 82,0 % jouable |
| Supercross Freestyle (Europa) | CGB | 96,9 % bien | 86,1 % jouable |
| Supreme Snowboarding (Europa) | CGB | 91,3 % jouable | 70,1 % limité |
| Suske en Wiske - De Tijdtemmers ~ Bob et Bobette - Les Dompteurs du Temps (Fr/Nl) (Europa) | CGB | 100,0 % très bien | 96,6 % bien |
| Suzuki Alstare Extreme Racing (Europa) | CGB | 99,5 % très bien | 79,2 % limité |
| Swing (Deutschland) | CGB | 96,5 % bien | 97,3 % bien |
| SWIV (Europa) | CGB | 96,4 % bien | 95,8 % bien |
| Sword of Hope, The (Deutschland) | DMG | 100,0 % très bien | 100,0 % très bien |
| Sword of Hope, The (S) | DMG | 100,0 % très bien | 100,0 % très bien |
| Sword of Hope, The (Sw) | DMG | 100,0 % très bien | 100,0 % très bien |
| Sword of Su Zi, The - Trial Version (Unl) (V1.1) | DMG | 100,0 % très bien | 99,9 % très bien |
| Sylvester and Tweety (Europa) | CGB | 100,0 % très bien | 99,8 % très bien |
| T2 - The Arcade Game (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Taachiyan (Japan) | SGB | 100,0 % très bien | 98,5 % très bien |
| Tabaluga (Deutschland) | CGB | 100,0 % très bien | 99,8 % très bien |
| Taikyoku Renju (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Taito Variety Pack (Japan) | DMG | 100,0 % très bien | 99,5 % très bien |
| Taiyou no Tenshi Marlowe - Ohanabatake ha Dai-Panic (Japan) | DMG | 100,1 % très bien | 99,7 % très bien |
| Taiyou no Yuusha - Fighbird GB (Japan) | DMG | 100,1 % très bien | 99,2 % très bien |
| Takahashi Meijin no Bouken Shima II (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Takahashi Meijin no Bouken Shima III (Japan) | DMG | 100,2 % très bien | 100,1 % très bien |
| Tale Spin (Europa) | DMG | 100,2 % très bien | 99,8 % très bien |
| Tamagotchi (Frankreich) | SGB | 98,0 % très bien | 90,6 % jouable |
| Tamagotchi (Japan) | SGB | 97,6 % bien | 89,9 % jouable |
| Tamagotchi (USA/Europa) | SGB | 97,9 % bien | 90,4 % jouable |
| Tamagotchi 2 (Japan) | SGB | 99,3 % très bien | 98,7 % très bien |
| Tamagotchi 3 (Japan) | SGB | 100,3 % très bien | 100,0 % très bien |
| Taruru-To 2 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Tarzan (Frankreich) | CGB | 98,6 % très bien | 89,7 % jouable |
| Tasmania Story (Japan) | DMG | 100,0 % très bien | 83,3 % jouable |
| Tatsujin Techou (Japan) | DMG | 101,1 % très bien | 101,1 % très bien |
| Taxi 2 (Frankreich) | CGB | 90,4 % jouable | 75,1 % limité |
| Taxi 3 (Frankreich) | CGB | 79,5 % limité | 65,2 % limité |
| Taz-Mania (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Tazmanian Devil - Munching Madness (Europa) | CGB | 100,0 % très bien | 86,4 % jouable |
| TDL Fantasy Tour (Japan) | SGB | 100,1 % très bien | 94,2 % bien |
| Tecmo Bowl (Japan) | DMG | 100,3 % très bien | 88,8 % jouable |
| Teenage Mutant Hero Turtles - Back from the Sewers (Europa) | DMG | 100,1 % très bien | 100,1 % très bien |
| Teenage Mutant Hero Turtles - Fall of the Foot Clan (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Teenage Mutant Hero Turtles III - Radical Rescue (Europa) | DMG | 100,0 % très bien | 96,1 % bien |
| Teenage Mutant Ninja Turtles (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Teenage Mutant Ninja Turtles 2 (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Teenage Mutant Ninja Turtles 3 - Turtles Kiki Ippatsu (Japan) | DMG | 100,0 % très bien | 94,7 % bien |
| Tekichuu Rush (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Tekkyu Fight! - The Great Battle Gaiden (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| Tenchi Wo Kurau (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Tenjin Kaisen - Mercenary Force (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Tenjin Kaisen 2 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Tennis (Welt) | DMG | 100,1 % très bien | 99,0 % très bien |
| Tensai Bakabon (Japan) | DMG | 100,0 % très bien | 99,2 % très bien |
| Terminator 2 - Judgment Day (USA/Europa) | DMG | 100,0 % très bien | 95,6 % bien |
| Tesserae (Europa) | DMG | 100,4 % très bien | 100,4 % très bien |
| Test Drive 6 (Europa) | CGB | 100,1 % très bien | 90,1 % jouable |
| Test Drive 6 (GB Compatible) (Europa) | CGB | 100,1 % très bien | 90,1 % jouable |
| Tetris (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Tetris (Welt, Rev, A) | DMG | 101,2 % très bien | 101,2 % très bien |
| Tetris 2 (USA/Europa) | SGB | 99,6 % très bien | 98,8 % très bien |
| Tetris 2 (USA/Europa) (Rev 1) (SGB Enhanced) | SGB | 99,6 % très bien | 98,8 % très bien |
| Tetris Flash (Japan) | SGB | 99,6 % très bien | 98,8 % très bien |
| Tetris Plus (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| TG Rally 2 (Europa) | CGB | 63,2 % limité | 56,1 % à peine jouable |
| Three Lions (USA) | CGB | 72,4 % limité | 62,6 % limité |
| Thunderbirds (Europa) | CGB | 99,0 % très bien | 88,5 % jouable |
| Thunderbirds (Europa, En/Fr/De/Es/It) | CGB | 99,0 % très bien | 88,5 % jouable |
| Thunderbirds (Japan) | DMG | 100,0 % très bien | 96,9 % bien |
| Tiger A Dragon (Unl) | CGB | 97,7 % bien | 95,8 % bien |
| Tintin in Tibet (Europa) | CGB | 98,5 % très bien | 97,4 % bien |
| Tintin in Tibet (Europa) (En/Es/It/Sv) (SGB Enhanced) | SGB | 99,8 % très bien | 97,8 % bien |
| Tintin in Tibet (SGB Enhanced) (Europa) | SGB | 99,8 % très bien | 98,4 % très bien |
| Tiny One Gameboy (Japan) | DMG | 100,0 % très bien | 99,3 % très bien |
| Tiny One Gameboy Special Use - 5-3 Bright Season (Japan) | DMG | 100,0 % très bien | 99,3 % très bien |
| Tiny Toon Advantures - Dizzy's Candy Quest (Europa) | CGB | 93,0 % bien | 91,0 % jouable |
| Tiny Toon Adventures - Babs' Big Break (Japan) | DMG | 100,0 % très bien | 98,4 % très bien |
| Tiny Toon Adventures - Babs' Big Break (USA/Europa) | DMG | 100,0 % très bien | 98,4 % très bien |
| Tiny Toon Adventures - Buster Saves the Day (Europa) | CGB | 98,4 % très bien | 87,5 % jouable |
| Tiny Toon Adventures - Wacky Sports (Europa) | DMG | 100,0 % très bien | 99,5 % très bien |
| Tiny Toon Adventures 2 (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Tiny Toon Adventures 3 (Japan) | DMG | 100,0 % très bien | 99,2 % très bien |
| Tip Off (Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Titi - Le Tour du Monde en 80 Chats (Frankreich) | CGB | 99,4 % très bien | 93,8 % bien |
| Titus the Fox (Europa) | CGB | 100,0 % très bien | 99,8 % très bien |
| To-Heart Columns (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Tokio Senki (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Tokoro Jr. (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Tom and Jerry (Japan) | DMG | 100,1 % très bien | 97,6 % bien |
| Tom and Jerry - Mouse Hunt (Europa) | CGB | 87,9 % jouable | 89,4 % jouable |
| Tom and Jerry - Mousehunt (Europa) (En/Fr/De/Es/It) (Rev 1) | CGB | 88,0 % jouable | 89,5 % jouable |
| Tom and Jerry in Mouse Attacks (Europa) | CGB | 89,2 % jouable | 74,9 % limité |
| Tom and Jerry Part 2 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Tomb Raider (USA/Europa) | CGB | 94,1 % bien | 90,6 % jouable |
| Tomb Raider - Curse of the Sword (USA/Europa) | CGB | 95,7 % bien | 92,7 % bien |
| Tomb Raider 2 Unl C | CGB | 95,5 % bien | 96,7 % bien |
| Tomb Raider Unl C | CGB | 94,8 % bien | 89,1 % jouable |
| Tonic Trouble (Europa) | CGB | 99,9 % très bien | 99,9 % très bien |
| Tonka Raceway (Europa) | CGB | 86,6 % jouable | 74,5 % limité |
| Toonsylvania (Europa) | CGB | 99,8 % très bien | 95,5 % bien |
| Tootuff (Europa) | CGB | 98,8 % très bien | 93,7 % bien |
| Top Gear Rally (Europa) | CGB | 73,7 % limité | 69,8 % limité |
| Top Gear Rally 2 (Europa) | CGB | 63,2 % limité | 56,1 % à peine jouable |
| Top Gun - Guts & Glory (USA/Europa) | DMG | 100,0 % très bien | 90,0 % jouable |
| Torpedo Range (Japan) | DMG | 100,0 % très bien | 99,0 % très bien |
| Total Carnage (USA/Europa) | DMG | 100,0 % très bien | 99,8 % très bien |
| Total Soccer 2000 (Europa) | CGB | 98,7 % très bien | 88,0 % jouable |
| Totsugeki Valations (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Totsugeki! Ponkotsu Tank (Japan) | DMG | 100,0 % très bien | 99,5 % très bien |
| Tottemo! Luckyman (Japan) | SGB | 100,1 % très bien | 98,6 % très bien |
| Tower of Druaga, The (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Toy Story (SGB Enhanced) (Europa) | SGB | 99,9 % très bien | 83,9 % jouable |
| Toy Story Racer (Europa) | CGB | 97,0 % bien | 91,4 % jouable |
| Track Meet (Japan) | DMG | 100,0 % très bien | 88,9 % jouable |
| Trap & Turn (Sachen) | DMG | 100,0 % très bien | 97,6 % bien |
| Trappers Tengoku - Spy vs Spy (Japan) | DMG | 100,3 % très bien | 100,2 % très bien |
| Trick Boarder (Europa) | CGB | 78,2 % limité | 79,9 % limité |
| Trip World (Europa) | DMG | 100,0 % très bien | 96,5 % bien |
| Trip World (Japan) | DMG | 100,0 % très bien | 96,5 % bien |
| Trump Boy (Japan) | DMG | 99,8 % très bien | 99,8 % très bien |
| Trump Boy II (Japan) | DMG | 99,8 % très bien | 99,8 % très bien |
| Trump Collection GB (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Tsume Go Series 1 - Fujisawa Hideyuki Meiyo Kisei (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Tsume Shougi - Hyakuban Shoubu (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Tsume Shougi - Kamiki Godan (Japan) | SGB | 100,0 % très bien | 99,5 % très bien |
| Tsume Shougi - Mondai Teikyou Shougi Sekai (Japan) | DMG | 100,2 % très bien | 99,4 % très bien |
| Tsumego (Japan) | DMG | 100,0 % très bien | 99,9 % très bien |
| Tsuri Sensei (Japan) | SGB | 100,0 % très bien | 90,7 % jouable |
| Tumble Pop (Japan) | DMG | 100,0 % très bien | 99,0 % très bien |
| Turok - Battle of the Bionosaurs (Japan) | DMG | 100,0 % très bien | 99,7 % très bien |
| Turok - Battle of the Bionosaurs (USA/Europa) | DMG | 100,0 % très bien | 99,8 % très bien |
| Turok 3 - Shadow of Oblivion (Europa) | CGB | 99,7 % très bien | 63,0 % injouable |
| Turrican (USA/Europa) | DMG | 100,0 % très bien | 98,3 % très bien |
| TV Champion (Japan) | SGB | 100,1 % très bien | 99,5 % très bien |
| Tweenies - Doodles' Bones (En/De/Es/It) (Europa) | CGB | 99,1 % très bien | 86,7 % jouable |
| Tweenies - Doodles' Bones (Europa) | CGB | 99,0 % très bien | 86,4 % jouable |
| Tweety's High-Flying Adventure (En/Es/It) (Europa) | CGB | 99,4 % très bien | 94,0 % bien |
| Tweety's High-Flying Adventures (En/Fr/De) (Europa) | CGB | 99,4 % très bien | 94,0 % bien |
| Twin (Japan) | DMG | 100,0 % très bien | 97,4 % bien |
| Twin (Japan) | DMG | 100,0 % très bien | 97,2 % bien |
| TwinBee da!! (Japan) | DMG | 100,0 % très bien | 99,6 % très bien |
| Uchuu no Kishi Tekkaman Blade (Japan) | DMG | 100,0 % très bien | 99,2 % très bien |
| Uchuu Senkan Yamato (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| UEFA 2000 (Europa) | CGB | 97,3 % bien | 97,0 % bien |
| Ultima - Runes of Virtue (Japan) | DMG | 100,3 % très bien | 100,1 % très bien |
| Ultima - Runes of Virtue II (Japan) | DMG | 100,0 % très bien | 99,3 % très bien |
| Ultimate Fighting Championship (Europa) | CGB | 91,2 % jouable | 79,1 % limité |
| Ultimate Surfing (Europa) | CGB | 82,8 % jouable | 74,8 % limité |
| Ultraman (Japan) | DMG | 100,0 % très bien | 98,9 % très bien |
| Ultraman Ball (Japan) | SGB | 100,0 % très bien | 99,6 % très bien |
| Ultraman Chou Toushi Gekiden (Japan) | SGB | 100,1 % très bien | 99,8 % très bien |
| Ultraman Club (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Umaban Club (Japan) | DMG | 100,9 % très bien | 100,8 % très bien |
| Umi no Nushi Tsuri 2 (Japan) | SGB | 99,7 % très bien | 88,5 % jouable |
| Undercover Cops Gaiden - Hakaishin Garumaa (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Undoukai (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Uno (Europa) | CGB | 99,9 % très bien | 99,3 % très bien |
| Uno - Small World (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Uno 2 - Small World (Japan) | SGB | 100,0 % très bien | 100,0 % très bien |
| Uoozu (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Urusei Yatsura - Miss Tomobiki wo Saguse! (Japan) | DMG | 100,0 % très bien | 99,7 % très bien |
| V-Rally - Championship Edition (Europa) | CGB | 75,7 % limité | 61,9 % limité |
| Vattle Giuce (Japan) | DMG | 100,0 % très bien | 99,2 % très bien |
| Vegas Games (Europa) | CGB | 100,0 % très bien | 99,7 % très bien |
| Velious - Roland no Majuu (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Velious II - Fukushuu no Jashin (Japan) | DMG | 100,2 % très bien | 98,8 % très bien |
| Versus Hero - Kakutou Ou heno Michi (Japan) | DMG | 100,1 % très bien | 99,9 % très bien |
| Vex Block (Sachen) | DMG | 100,0 % très bien | 100,0 % très bien |
| VIP (Europa) | CGB | 99,5 % très bien | 97,0 % bien |
| Virtual Wars (Japan) | DMG | 92,1 % bien | 87,7 % jouable |
| Vitamina Oukoku Monogatari (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Volley Fire (Japan) | DMG | 100,0 % très bien | 98,8 % très bien |
| VS Battler (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Wacky Races (Europa) | CGB | 94,1 % bien | 90,7 % jouable |
| Walt Disney World Quest - Magical Racing Tour (Europa) | CGB | 99,7 % très bien | 96,6 % bien |
| Wapiko no Waku Waku Stamp Ralley! - Kingyo Chuuihou! (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Wario Blast featuring Bomberman! (SGB Enhanced) (USA/Europa) | SGB | 100,2 % très bien | 100,1 % très bien |
| Wario Land - Super Mario Land 3 (Welt) | DMG | 100,0 % très bien | 100,0 % très bien |
| Wario Land 3 (Welt) | CGB | 99,6 % très bien | 99,3 % très bien |
| Wario Land II (SGB Enhanced) (USA/Europa) | SGB | 100,1 % très bien | 99,1 % très bien |
| Warrior (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Water World (Europa) | DMG | 100,1 % très bien | 97,8 % bien |
| Wave Race (USA/Europa) | DMG | 100,0 % très bien | 99,7 % très bien |
| Wedding Peach - Jamapii Panic (Japan) | SGB | 100,0 % très bien | 95,7 % bien |
| Welcome Nakayoshi Park (Japan) | DMG | 100,2 % très bien | 99,1 % très bien |
| Wendy - Der Traum von Arizona (Deutschland) | CGB | 99,7 % très bien | 96,6 % bien |
| Wetrix GB (Europa) | CGB | 100,1 % très bien | 100,0 % très bien |
| Wheel of Fortune (Deutschland) | DMG | 100,1 % très bien | 99,9 % très bien |
| Who Framed Roger Rabbit (Europa) | DMG | 100,2 % très bien | 100,1 % très bien |
| Who Framed Roger Rabbit (S) | DMG | 100,2 % très bien | 100,1 % très bien |
| Wings of Fury (Europa) | CGB | 100,0 % très bien | 96,9 % bien |
| Winner's Horse (Japan) | DMG | 100,0 % très bien | 98,8 % très bien |
| Winnie the Pooh - Adventures in the 100 Acre Wood (Europa) | CGB | 100,0 % très bien | 98,0 % très bien |
| Wizardry Gaiden 1 - Suffering of the Queen (Japan) | DMG | 100,6 % très bien | 97,3 % bien |
| Wizardry Gaiden 2 - Curse of the Ancient Emperor (Japan) | DMG | 101,2 % très bien | 97,9 % bien |
| Wizardry Gaiden 3 - Scripture of the Dark (Japan) | DMG | 101,1 % très bien | 98,2 % très bien |
| Wizards & Warriors Chapter X - The Fortress of Fear (USA/Europa) | DMG | 100,0 % très bien | 99,9 % très bien |
| Woody Woodpecker (Europa) | CGB | 100,3 % très bien | 99,9 % très bien |
| Woody Woodpecker Racing (USA) | CGB | 67,6 % limité | 61,0 % limité |
| World Beach Volley - 1992 GB Cup (Europa) | DMG | 101,5 % très bien | 101,5 % très bien |
| World Beach Volleyball 1991 GB Cup (Japan) | DMG | 101,5 % très bien | 101,5 % très bien |
| World Bowling (Japan) | DMG | 100,0 % très bien | 98,5 % très bien |
| World Cup '98 (Europa) | SGB | 100,0 % très bien | 98,7 % très bien |
| World Cup (Japan) | DMG | 100,1 % très bien | 87,6 % jouable |
| World Cup Striker (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| World Cup USA '94 (Europa) | DMG | 100,0 % très bien | 97,0 % bien |
| World Cup USA '94 (Japan) | DMG | 100,0 % très bien | 97,0 % bien |
| World Ice Hockey (Japan) | DMG | 100,2 % très bien | 97,4 % bien |
| World Soccer GB (Japan) | SGB | 100,0 % très bien | 87,8 % jouable |
| Worm Visitor (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % très bien | 99,9 % très bien |
| Worms Armageddon (Europa) | CGB | 96,4 % bien | 97,7 % bien |
| WWF King of the Ring (Japan) | DMG | 100,0 % très bien | 99,8 % très bien |
| WWF Superstars (Japan) | DMG | 100,1 % très bien | 98,2 % très bien |
| WWF Superstars (USA/Europa) | DMG | 100,0 % très bien | 98,1 % très bien |
| WWF Superstars 2 (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| WWF Superstars 2 (USA/Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| X - Xekkusu (Japan) | DMG | 100,2 % très bien | 86,2 % jouable |
| X-Men - Wolverine's Rage (Europa) | CGB | 100,0 % très bien | 99,7 % très bien |
| Xenon 2 - Megablast (Japan) | DMG | 100,0 % très bien | 99,4 % très bien |
| Xtreme Wheels (Europa) | CGB | 99,6 % très bien | 92,4 % bien |
| Yaiba (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Yaka Sekaishi (Japan) | DMG | 101,3 % très bien | 101,0 % très bien |
| Yakuman (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Yakyuuman (Japan) | DMG | 100,1 % très bien | 100,0 % très bien |
| Yamakawa Nihon (Japan) | DMG | 101,4 % très bien | 101,2 % très bien |
| Yannick Noah Tennis (Frankreich) | DMG | 100,0 % très bien | 98,0 % très bien |
| Yie Ar Kung Fu (V1.1) (Unl) | DMG | 100,0 % très bien | 99,0 % très bien |
| Yogi Bear in Yogi Bear's Goldrush (Europa) | DMG | 100,0 % très bien | 100,0 % très bien |
| Yojijukugo 288 (Japan) | DMG | 102,2 % très bien | 101,7 % très bien |
| Yoku Tsukawareru Eiken 2 Kyuu Level no Kaiwa Hyougen 333 (Japan) | DMG | 100,8 % très bien | 100,4 % très bien |
| Yoshi no Cookie (Japan) | DMG | 100,0 % très bien | 98,9 % très bien |
| Yoshi no Panepon (Japan) | SGB | 100,2 % très bien | 97,6 % bien |
| Yoshi no Tamago (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Yu Yu Hakusho Dai-3-dan - Makai no Tobira Hen (Japan) | DMG | 100,0 % très bien | 96,3 % bien |
| Yu-Gi-Oh - Dark Duel Stories (Europa) | CGB | 99,9 % très bien | 99,9 % très bien |
| Yu-Gi-Oh - Das Dunkle Duell (Deutschland) | CGB | 99,9 % très bien | 99,9 % très bien |
| Yu-Gi-Oh - Duel des Tenebres (Frankreich) | CGB | 99,9 % très bien | 99,9 % très bien |
| Yu-Gi-Oh! Duel Monsters (Japan) | SGB | 100,2 % très bien | 99,9 % très bien |
| Yuu Yuu Hakusho (Japan) | DMG | 100,4 % très bien | 90,9 % jouable |
| Yuu Yuu Hakusho - Ankoku Bujutsu Kai (Japan) | DMG | 100,0 % très bien | 98,4 % très bien |
| Yuu Yuu Hakusho - Makai Touitsu (Japan) | SGB | 99,8 % très bien | 99,1 % très bien |
| Z - The Miracle of the Zone (Japan) | SGB | 100,0 % très bien | 99,9 % très bien |
| Z Kai - Chuga Kueitango 1132 Translator (Japan) | DMG | 102,0 % très bien | 102,0 % très bien |
| Z Kai - Eigo Kobun 285 Translator (Japan) | DMG | 102,0 % très bien | 102,0 % très bien |
| Z Kai - Etan 1500 Translator (Japan) | DMG | 102,0 % très bien | 101,9 % très bien |
| Z Kai - Jukugo 1017 Translator (Japan) | DMG | 102,4 % très bien | 102,4 % très bien |
| Z Kai - Kyukyoku no Kobun Tango (Japan) | DMG | 100,9 % très bien | 100,9 % très bien |
| Zankurou Musouken (Japan) | SGB | 99,9 % très bien | 99,4 % très bien |
| ZAS (Japan) | DMG | 100,0 % très bien | 99,2 % très bien |
| Zelda no Densetsu - Yume o Miru Shima (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Zelda no Densetsu - Yume o Miru Shima (Rev 1) (Japan) | DMG | 100,2 % très bien | 100,2 % très bien |
| Zen - Intergalactic Ninja (Europa) | DMG | 100,0 % très bien | 99,3 % très bien |
| Zen-Nippon Pro Wrestling Jet (Japan) | SGB | 100,1 % très bien | 99,9 % très bien |
| Zerd no Densetsu (Japan) | DMG | 100,1 % très bien | 100,1 % très bien |
| Zerd no Densetsu 2 - Xerd!! Gishin no Ryouiki (Japan) | DMG | 100,7 % très bien | 99,5 % très bien |
| Zettai Muteki Raijinou (Japan) | DMG | 100,6 % très bien | 100,3 % très bien |
| Zidane Football Generation (Europa) | CGB | 71,1 % limité | 60,3 % limité |
| Zipball (Sachen 4-in-1 Vol. 9) (Unl) | DMG | 100,0 % très bien | 100,0 % très bien |
| Zoids Densetsu (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |
| Zoo Block (Sachen) | DMG | 100,0 % très bien | 99,7 % très bien |
| Zool (Europa) | DMG | 100,0 % très bien | 99,2 % très bien |
| Zoop (Japan) | DMG | 100,0 % très bien | 100,0 % très bien |

</details>

### Non pris en charge

- **Game Boy Camera / Pocket Camera** (type de cartouche $FC) : la caméra garde ses 30 photos dans 128 Ko de RAM
  de cartouche, quatre fois ce que Satoru a pour la RAM de cartouche, et la GBA n'a pas de caméra. Les trois
  ROM de la caméra démarrent (leur vitesse dans la liste ci-dessus est mesurée), mais prendre et garder des
  photos ne fonctionne pas.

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
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | EverDrive GBA | horloge supposée |
| `make VARIANT=rumble` | `satoru_rumble.gba` | cartouches avec vibration sur GPIO | vibration aussi sur la broche GPIO 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | cartouches repro avec SRAM mais sans pile | la sauvegarde est aussi gardée dans la flash ROM (voir Sauvegarde) ; seul ce build contient ce code |
| `make VARIANT=superchis` | `satoru_superchis.gba` | SuperChis / SuperCard avec SuperFW | **build de test** : comme le build standard (horloge détectée), mais *Acces ROM* reste toujours sur *Normal* : la mémoire de la SuperCard est trop lente pour les cycles d'attente rapides |

L'en-tête de la ROM a le titre `SATORU` et, dans tous les builds, le code de jeu `SATR` (jusqu'à v0.9-rc1 :
`GMBC`, le code de Goomba Color, et `RTCX` dans le build EverDrive).

`make GAMECODE=XXXX` définit un autre code de jeu (4 caractères ; la sortie s'appelle alors `satoru_XXXX.gba`).
Les linkers et émulateurs peuvent choisir le type de sauvegarde d'après le code de jeu, et la ROM n'a pas
d'autre marqueur de type de sauvegarde permettant de le reconnaître. Testez donc d'abord votre propre code
sur vos propres cartouches (sauvegarder, éteindre, rallumer ; aussi avec un jeu à 32 Ko de RAM de
cartouche et Pokémon Cristal japonais) et choisissez un code qu'aucun jeu GBA commercial n'utilise.

### Créer une ROM jouable

Une ROM jouable est l'émulateur suivi d'une ROM Game Boy :

    cat satoru.gba game.gbc > game.gba

Sous Windows : `copy /b satoru.gba + game.gbc game.gba`.

Sans ligne de commande : Satoru-Multi-Patcher, le programme qui s'appelait ROM builder (Windows avec fenêtre, Linux et macOS ; dans les téléchargements
de chaque version) crée la ROM, aussi avec plusieurs jeux et des noms avec espaces. Il patche aussi les ROM (IPS, EBP, BPS, UPS, xdelta, BDF, APS, RUP, PPF, Star Rod ; un second patch
par-dessus, p. ex. la traduction d'un hack) et convertit les sauvegardes entre Satoru et d'autres émulateurs, linkers
et lecteurs de cartouches. Détails : [tools/multipatcher/README.md](tools/multipatcher/README.md).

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
"SRAM 64kB (bootlegs only)", ou dans `~/.config/mgba/config.ini` (`[override.GMBC]` pour les builds jusqu'à
v0.9-rc1) :

    [override.SATR]
    savetype=SRAM512

### Transférer des sauvegardes

    python3 tools/satorusave.py list   SATORU.sav [GAME.gbc ...]
    python3 tools/satorusave.py export SATORU.sav GAME.gbc GAME.sav
    python3 tools/satorusave.py import SATORU.sav GAME.gbc GAME.sav [--delete-states]

L'outil a besoin de la ROM du jeu et crée `SATORU.sav.bak` lors de l'import (avec `--out NOUVEAU.sav`, il
écrit plutôt un nouveau fichier). Pour les cartouches avec horloge, l'export écrit aussi le bloc d'horloge,
et l'import le reprend (`--no-clock` désactive cela).

Sans Python : l'onglet *Saves* de Satoru-Multi-Patcher fait de même.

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

Satoru s'appuie sur des projets antérieurs (cités ci-dessous) : Goomba, Goomba Color, Jagoomba Color et
MiGoomba. Leur code n'a pas de licence : tous les droits sur ce code restent à ses auteurs (FluBBa, Dwedit,
Jaga et les contributeurs de Jagoomba Color, Michele Primavera). Satoru ne place pas ce code sous licence, et
la GPL ci-dessous ne le couvre pas. Satoru contient aussi du code flash du fork de Goomba Color de Lesserkuma
(build batteryless), utilisé avec permission ; la GPL ci-dessous ne le couvre pas non plus.

Les modifications propres d'Excalica sont Copyright (C) 2026 Excalica. Ce sont des logiciels libres : vous
pouvez les redistribuer et/ou les modifier selon les termes de la GNU General Public License publiée par la
Free Software Foundation, soit la version 2 de la licence, soit (à votre choix) toute version ultérieure
(GPL-2.0-or-later). Elles sont distribuées SANS AUCUNE GARANTIE ; voir [LICENSE](LICENSE) pour les détails
(texte original en anglais, seul à faire foi).

miniLZO est sous GPL (`src/minilzo.107/COPYING`) ; les autres éléments tiers cités ci-dessous conservent
leurs propres licences.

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
