<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<h1 align="center">Satoru</h1>
<p align="center">
  <b>Émulateur Game Boy et Game Boy Color pour la Game Boy Advance</b><br>
  Version 2.0a · tourne sur du vrai matériel depuis n'importe quel linker
</p>
<p align="center">
  <a href="https://github.com/Excalica/Satoru/releases/latest"><b>Téléchargement</b></a> ·
  <a href="https://satoru-emu.org/fr/">Site web</a> ·
  <a href="https://satoru-emu.org/fr/games/">Liste des jeux</a> ·
  <a href="RELEASE_NOTES.md#français">Notes de version</a> ·
  <a href="https://youtu.be/r56jp-irHPw">Vidéo de la v2.0 (YouTube, 26 min)</a>
</p>
<p align="center">
  <a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <a href="README.es.md">Español</a> · <b>Français</b> · <a href="README.it.md">Italiano</a>
</p>

> [!CAUTION]
> **Satoru-Multi-Patcher v2.0a va avec Satoru v2.0a.** Les deux ont toujours le même numéro de version, et une correction porte une lettre en plus. Pour v2.0, gardez Multi-Patcher 2.0, pour v1.26 XMas le 1.61, pour v1.20 et avant le 1.51. Le traducteur n'accepte que les fichiers de l'émulateur de la v2.0a, créez donc de nouveau vos jeux traduits. Leurs noms se terminent maintenant par `-tl`, par exemple `Jeu-tl.gba`. Donnez aussi le nouveau nom à la sauvegarde (`Jeu-tl.sav`).

> [!CAUTION]
> **EverDrive GBA Pro :** n'activez Tilt pour Satoru dans l'EverDrive qu'avec le build expérimental `satoru_v2.0a_everdrive_pro_tilt_experimental.gba`. Avec tout autre build, cela endommagerait les sauvegardes. Ce build est expérimental. À n'utiliser que dans le Satoru Multi-Patcher, et seulement pour les jeux avec capteur d'inclinaison : Kirby Tilt 'n' Tumble (USA), Koro Koro Kirby (Japon) et Command Master (Japon).

> [!CAUTION]
> **SuperChis et SuperCard (SuperFW) : cette version n'a été testée que brièvement sur du vrai matériel (SuperChis Prime).** Faites d'abord une copie de votre carte SD, s'il vous plaît, et [dites-nous](https://github.com/Excalica/Satoru/issues) ce qui marche bien et ce qui ne marche pas.
>
> **SuperChis et SuperCard (SuperFW) : avant de changer de carte SD ou d'en modifier les fichiers sur le PC, allumez la console une fois et attendez que la liste des fichiers de SuperFW s'affiche.** Sans *DirectSave*, votre dernière sauvegarde n'est dans le `.sav` qu'à ce moment-là.
>
> **SuperChis et SuperCard (SuperFW) : vous remplacez un ancien fichier Satoru par un fichier du même nom ?** Ouvrez-le dans SuperFW sans le lancer, appuyez deux fois sur R (*Options de correctifs*) et lancez *PatchEngine*. Sinon, SuperFW met les anciens correctifs dans le nouveau fichier et l'écran reste blanc. Cela vaut aussi pour un jeu que vous avez recréé. Avec un nouveau nom de fichier, SuperFW pose lui-même la question des correctifs : répondez **Oui**.
>
> **Vous jouiez déjà avec Satoru, et il n'y a pas encore de `.sav` de ce nom sur la carte SD ?** Alors vos sauvegardes ne sont que dans la mémoire à pile de la cartouche, et SuperFW l'efface au premier démarrage normal. Mettez-les d'abord sur la carte SD, avec chacun de vos fichiers Satoru, avant d'en lancer un comme d'habitude :
> 1. Après *PatchEngine* (ou **Oui**), mettez dans *Options de correctifs* le *Mode Sauvegarde* sur *SRAM*. Appuyez sur L (*Options de chargement*) et mettez *Chargement sauv.* sur *Manuel*. Il peut y être écrit *Effacer*, et cela efface vos sauvegardes. Mettez *Écriture sauv.* sur *Démarrage*.
> 2. Appuyez encore sur L, choisissez *Charger la ROM pour GBA*, puis quittez Satoru avec *Quitter*. SuperFW écrit le `.sav`.
> 3. Dès le démarrage suivant (*Mode Sauvegarde : DirectSave*), chaque sauvegarde va d'elle-même sur la carte SD.

> [!CAUTION]
> **Mise à jour depuis v1.1 ou antérieure : sauvegardez d'abord votre fichier de sauvegarde GBA (.sav).** Depuis v1.11, Satoru range la sauvegarde de chaque jeu sous une nouvelle clé, pour que les jeux aux 16 premiers Ko identiques (Pokémon Or/Argent, Rouge/Bleu, Medarot Kabuto/Kuwagata …) aient chacun leur sauvegarde. Une sauvegarde existante est reprise au premier lancement de son jeu. Si deux de ces jeux partageaient une sauvegarde en v1.1 (multi-ROM ou Pogoshell), elle va au jeu dont le titre y est enregistré ; l'autre démarre sans sauvegarde. Après le premier lancement de v1.11 ou plus récente, v1.1 ou antérieure ne retrouve plus ces sauvegardes : ne revenez pas en arrière. Pour importer ou exporter des sauvegardes, utilisez Satoru-Multi-Patcher 1.4 ou plus récent (1.3 ne trouve pas les sauvegardes de v1.11 et suivantes).

L'objectif est une compatibilité élevée sans ralentir la GBA : chaque modification est mesurée en temps CPU.
Un rendu parfait au pixel près n'est pas un objectif. Satoru repose sur Goomba, Goomba Color, Jagoomba Color et MiGoomba
(voir [Crédits](#crédits-et-licence)) ; la page [Famille Goomba](https://satoru-emu.org/fr/goomba-family/) compare les cinq.

**Sommaire :** [Démarrage rapide](#démarrage-rapide) · [Points forts](#points-forts) · [Commandes et menu](#commandes-et-menu) · [Sauvegarde](#sauvegarde) · [Fonctions](#fonctions-en-détail) · [Compatibilité](#compatibilité) · [Compilation](#compilation) · [Crédits et licence](#crédits-et-licence)

<p align="center">
  <a href="https://youtu.be/r56jp-irHPw"><img src="docs/satoru_v2.0_video.jpg" alt="La vidéo de Satoru v2.0 (26 minutes) : à voir sur YouTube" width="480"></a>
</p>

## Démarrage rapide

1. **Téléchargez** le build pour votre linker depuis la [dernière version](https://github.com/Excalica/Satoru/releases/latest) :

   | Fichier | Pour |
   |---|---|
   | `satoru_v2.0a.gba` | tous les linkers |
   | `satoru_v2.0a_everdrive.gba` | EverDrive GBA |
   | `satoru_v2.0a_everdrive_pro_tilt_experimental.gba` | EverDrive GBA Pro avec son capteur d'inclinaison pour Kirby Tilt 'n' Tumble et Command Master, **expérimental** : non testé sur le matériel |
   | `satoru_v2.0a_ezo.gba` | EZ-Flash Omega |
   | `satoru_v2.0a_ezode.gba` | EZ-Flash Omega Definitive Edition (vibration via la cartouche) |
   | `satoru_v2.0a_ezo_plugin.gba`, `satoru_v2.0a_ezode_plugin.gba` | EZ-Flash Omega et Omega Definitive Edition, **uniquement comme plugin** dans le menu de la cartouche, voir sous le tableau |
   | `satoru_v2.0a_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |
   | `satoru_v2.0a_batteryless_carts.gba` | cartouches repro avec SRAM mais sans pile |
   | `satoru_v2.0a_superchis.gba` | SuperChis / SuperCard (SuperFW) |
   | `superfw-0.24-satoru-edition-chis.fw` | **uniquement** SuperChis (ChisCart) : son firmware SuperFW avec Satoru intégré, voir [plus bas](#superfw-satoru-edition) |
   | `satoru-multi-patcher_2.0a_windows.zip`, `…_linux_x64`, `…_linux_arm64`, `…_macos_arm`, `…_macos_intel` (`.tar.gz`) | Satoru-Multi-Patcher pour Windows, Linux et macOS, **pour v2.0a** |
   | `Translator_Games.txt` | les 440 jeux traduits, avec leur vitesse avant et après (en anglais, mesurée avec v2.0) |
   | `Save_Times.txt` | le temps que met la sauvegarde de chaque jeu pour être sur la cartouche (en anglais et en allemand, mesuré avec v2.0) |

   **Satoru comme plugin sur l'EZ-Flash Omega ou l'Omega DE :** un jeu de 4 Mo comme Shantae y affiche un écran blanc ? Utilisez alors comme plugin `satoru_v2.0a_ezo_plugin.gba` (Omega) ou `satoru_v2.0a_ezode_plugin.gba` (Omega DE). Les deux ne servent qu'à cela, pas au Multi-Patcher. Copiez le fichier dans `/SYSTEM/PLUG` sur la carte SD, sous le nom `gbc.gba` pour les jeux `.gbc` et une seconde fois sous le nom `gb.gba` pour les jeux `.gb`. Cela ne marche qu'avec le kernel *SimpleLight*. Toutes les étapes : [guide (en anglais)](docs/EZ-Flash_Plugin.md). [Dites-nous](https://github.com/Excalica/Satoru/issues), s'il vous plaît, si cela marche chez vous. Ne lancez Pokémon Cristal (Japon) qu'en `.gba`, pas comme plugin : avec le même fichier de sauvegarde, le plugin écrase la sauvegarde de la `.gba`.

2. **Ajoutez votre jeu.** Satoru-Multi-Patcher (Windows, Linux, macOS ; dans les téléchargements de la version) crée la
   ROM jouable, aussi avec plusieurs jeux et un menu de sélection avec les noms de votre choix. D'un dossier entier avec tous
   ses sous-dossiers, il fait une ROM à part pour chaque jeu. Ou ajoutez le jeu vous-même :
   `copy /b satoru.gba + game.gbc game.gba` (Windows) ou `cat satoru.gba game.gbc > game.gba`. Seul le Multi-Patcher peut ajouter une [traduction](docs/Translator_Games.txt) qui accélère un jeu. Le nom d'une telle ROM se termine par `-tl`.
3. **Jouez.** L+R ouvre le menu. Sauvegardez dans le jeu comme d'habitude, et lisez [Sauvegarde](#sauvegarde) avant d'éteindre pour la première fois.

<p align="center">
  <img src="docs/multipatcher_build.png" alt="Satoru-Multi-Patcher : créer la ROM" width="200">
  <img src="docs/multipatcher_folder.png" alt="Satoru-Multi-Patcher : un dossier entier" width="200">
  <img src="docs/multipatcher_patch.png" alt="Satoru-Multi-Patcher : patcher une ROM" width="200">
  <img src="docs/multipatcher_saves.png" alt="Satoru-Multi-Patcher : sauvegardes" width="200">
</p>

### SuperFW Satoru Edition

`superfw-0.24-satoru-edition-chis.fw` est une version non officielle de [SuperFW](https://superfw.davidgf.net/) 0.24, le firmware de la
SuperChis, avec Satoru v2.0a intégré : choisissez dans SuperFW un fichier `.gb` ou `.gbc`, il démarre alors dans Satoru.

- **Uniquement pour la SuperChis (ChisCart).** Ne l'installez sur aucune autre cartouche, pas non plus sur une SuperCard SD ou Lite.
- **Testée seulement brièvement sur du vrai matériel.** Faites d'abord une copie de votre carte SD, s'il vous plaît, et [dites-nous](https://github.com/Excalica/Satoru/issues) ce qui marche bien et ce qui ne marche pas.
- Code source (GPL) : [github.com/Excalica/superfw](https://github.com/Excalica/superfw/tree/satoru), branche `satoru`.

## Points forts

- **Traducteur** : Satoru-Multi-Patcher convertit en instructions GBA les parties d'un jeu qui s'exécutent le plus souvent, à partir de votre propre ROM.
  [440 jeux](docs/Translator_Games.txt) sont pris en charge ; en moyenne ils passent de 87 à 97 % en plein écran et de 92 à 99 % en image normale.
  SuperChis et SuperCard lisent un peu plus lentement : en moyenne, les jeux traduits y tournent 1 à 2 points de pourcentage moins vite qu'avec la version standard, et 8 jeux au lieu de 4 ne sont traduits que pour le plein écran.
- **Plein écran** en trois formats (240x160, 4:3, 10:9), en double tampon, en ne dessinant que les lignes qui ont changé.
- **Couleurs automatiques** pour les jeux Game Boy, choisies par jeu comme sur un Super Game Boy ; toutes les palettes SGB,
  les palettes de jeux de la GBC et trois palettes perso avec un éditeur.
- **Super Game Boy** : bordures et zones de couleur ; trois bordures Satoru dans chaque design du menu pour les jeux qui n'en ont pas.
- **Les sauvegardes survivent à l'extinction** : Satoru les met de lui-même sur la cartouche ([en combien de temps](#sauvegarde)) ; états de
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
| Sauver, Charger | états de sauvegarde (plusieurs par jeu, dans la sauvegarde GBA). Satoru demande avant qu'un état remplace une sauvegarde qui n'est pas la sienne, et avant de supprimer ou de remplacer un état |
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
| Bordure Satoru : NON / 1 / 2 / 3 | une des trois bordures pour les jeux sans bordure SGB (écran normal), dessinée pour chaque design du menu |
| Design | les couleurs du menu : Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic, Christmas (avec de la neige) |

| Config | Rôle |
|---|---|
| VSync : OUI / NON / RALENTI | attendre l'image de la GBA, tourner sans frein ou au ralenti |
| Compteur FPS | images par seconde à l'écran |
| Veille auto : 5min / 10min / 30min / NON | veille après ce délai sans action (NON par défaut ; à laisser sur NON avec un écran IPS ou une modification LED) |
| Charger etat auto | charger le dernier état de sauvegarde au démarrage du jeu |
| Demander au chargement : OUI / NON | demander avant qu'un état chargé dans le menu ou avec R+Start remplace une sauvegarde qui n'est pas la sienne. Au démarrage avec *Charger etat auto*, Satoru demande toujours |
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
  <img src="docs/satoru_designs.png" alt="Les onze designs du menu de Satoru" width="800">
</p>

<p align="center">
  <img src="docs/satoru_languages.png" alt="Menu de Satoru en anglais, allemand, espagnol, français et italien" width="720">
</p>

</details>

## Sauvegarde

> [!IMPORTANT]
> **Satoru sauvegarde tout seul, vous n'avez pas besoin du menu pour cela.** Sauvegardez dans le jeu comme d'habitude. Là où il y a de la place, Satoru écrit directement sur la cartouche. Sinon, c'est la *Sauvegarde auto* (*Config*, activée par défaut) qui s'en charge, avec un délai dans certains jeux.
>
> **Si vous voulez éteindre tout de suite ou si vous n'êtes pas sûr, attendez que le jeu ait fini de sauvegarder, puis ouvrez une fois le menu de Satoru (L+R).** Dès que vous voyez les tuiles, la sauvegarde est sur la cartouche. S'il n'y a pas assez de place, Satoru vous pose la question.

Le temps qu'il faut pour qu'une sauvegarde soit sur la cartouche dépend du jeu et de la place :

| Jeu | Cartouche de 64 Ko, moins de 28 Ko occupés | Cartouche de 64 Ko à partir de 28 Ko et toute cartouche de 32 Ko, Sauvegarde auto **activée** | les mêmes cartouches, Sauvegarde auto **désactivée** |
|---|---|---|---|
| Sauvegarde jusqu'à 8 Ko (la plupart des jeux) | aussitôt | aussitôt | aussitôt |
| Versions de Pokémon et Trading Card Game | aussitôt | après 0,5 seconde au plus | pareil |
| 151 jeux avec un délai, en haut de [`Save_Times.txt`](docs/Save_Times.txt) | aussitôt | le plus souvent après 5 secondes environ, **attendez 30 secondes** | **seulement par le menu** |
| Tous les autres avec une sauvegarde de 32 Ko | aussitôt | en moins d'une seconde | **seulement par le menu** |

- **[`Save_Times.txt`](docs/Save_Times.txt) répertorie chaque jeu de la collection testée :** avec son temps mesuré, comme sauvegardé aussitôt ou sans sauvegarde propre.
- **Occupé** veut dire : toutes les sauvegardes et tous les états ensemble. On atteint les 28 Ko avec quatre états environ. Au-delà, il manque la place pour écrire 32 Ko directement. Supprimer des états en libère.
- **Menu ouvert trop tôt ?** Si le jeu était encore en train de sauvegarder, laissez-le finir et ouvrez le menu encore une fois.
- **Ne vous fiez pas au message du jeu.** Survival Kids et Wario Land 3 annoncent que la partie est sauvegardée avant qu'elle soit sur la cartouche.
- **L'EverDrive GBA Pro avec le capteur d'inclinaison activé** compte comme une cartouche de 32 Ko.
- **Les états** sont sur la cartouche dès que le menu a fini de les enregistrer.

<details>
<summary><b>Exceptions, et cartouches qui demandent encore une étape</b></summary>

**Exceptions**

- **Jeux qui utilisent leur mémoire en permanence :** Arle no Bouken, Bakuten Shoot Beyblade, Data-Navi Pro Yakyuu, Hunter X Hunter - Hunter no Keifu, Power Pro GB (Rev 1), Robot Ponkottsu - Sun Version, Sangokushi 2, Yu-Gi-Oh! Monster Capsule GB et Zhong Zhuan Qi Bing. Ici, la sauvegarde peut arriver quelques secondes plus tard malgré le menu. Fermez le menu, jouez encore dix secondes et rouvrez-le avant d'éteindre.
- Arle no Bouken : sans le menu, cela peut prendre plus d'une minute. Bakuten Shoot Beyblade et Sangokushi 2 ont besoin de presque 30 secondes dans le pire des cas.
- Pokémon Rouge, Vert et Bleu (Japon) sur cartouches de 32 Ko ainsi que sur SuperChis et SuperCard, et Pokémon Vert (États-Unis) sur cartouches de 32 et 64 Ko ainsi que sur SuperChis et SuperCard : n'éteignez que lorsque le message de sauvegarde a **disparu**.
- Pokémon Puzzle Challenge et Pokémon de Panepon : une partie interrompue est sur la cartouche après une seconde environ, même avec la Sauvegarde auto désactivée.
- Pokémon Cristal (Japon) a besoin d'une cartouche de 64 Ko pour lui tout seul et n'a pas d'états.
- Game Boy Wars 3 : la sauvegarde est perdue après le premier tour de l'ennemi. Le menu n'y change rien.
- Chou Gals! : un message enregistré dans le jeu efface des parties de votre profil.

**Votre cartouche demande encore une étape ?**

- EZ-Flash Omega DE : attendez encore dix secondes avant d'éteindre.
- SuperChis et SuperCard (SuperFW) : répondez **Oui** à la question de SuperFW *Aucun correctif n'a été trouvé pour cette ROM, voulez-vous les générer ?* Satoru écrit alors chaque sauvegarde directement sur la carte SD (*DirectSave*) pendant que vous continuez à jouer. Avant d'éteindre, ouvrez un instant le menu de Satoru : dès que vous voyez les tuiles, la sauvegarde est sur la carte SD. Ou attendez une minute après avoir sauvegardé.
  - Les jeux de rôle Pokémon s'arrêtent un instant quand ils sauvegardent, le plus souvent moins d'une seconde. En contrepartie, la sauvegarde est déjà sur la carte SD quand le jeu dit qu'il a sauvegardé. Exception : les éditions citées plus haut, Rouge, Vert et Bleu (Japon) et Vert (États-Unis).
  - Certains jeux tournent un peu moins vite pendant quelques secondes après la sauvegarde.
  - Avec **Non**, la sauvegarde arrive sur la carte SD quand vous quittez Satoru avec *Quitter*, ou la prochaine fois que vous allumez la console avec la même carte.
  - Avec *DirectSave*, le menu de SuperFW (L+R+Start) ne s'ouvre pas dans Satoru. Utilisez les états de Satoru.
  - Si Satoru affiche *Non sauvegarde !*, n'éteignez pas la console : choisissez deux fois *Quitter*, puis le fichier `.sav` dans SuperFW et *Écrire SRAM dans sav*.
- Cartouches repro sans pile : Satoru demande s'il doit sauvegarder à l'ouverture et à la fermeture du menu. Répondez avec A.

</details>

## Fonctions en détail

<details>
<summary><b>Affichage</b></summary>

- **Plein écran** (*Plein ecran*, *Plein ecr. 4:3*, *Plein ecr. 10:9*) est dessiné par logiciel dans un bitmap, en double
  tampon (avec la fréquence automatique, presque pas d'images déchirées) ; seules les lignes qui ont changé sont redessinées. Vitesse par jeu :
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
<summary><b>Comment fonctionne la sauvegarde</b></summary>

- **Les sauvegardes survivent à l'extinction** : la RAM de cartouche du jeu en cours est écrite directement dans la SRAM de
  la GBA (toujours jusqu'à 8 Ko, 32 Ko avec 64 Ko de SRAM GBA). Sinon, une sauvegarde automatique compresse la sauvegarde
  dès que le jeu désactive sa RAM de cartouche après l'écriture, comme le fait Pokémon après avoir sauvegardé. Un jeu
  qui écrit sans arrêt (Telefang sur sa carte) ou ne la désactive jamais (Survival Kids) est sauvegardé aussi, le
  plus souvent après 5 secondes environ ; les données qui ne cessent de changer, toutes les 30 à 60 secondes. Ce que cela
  veut dire pour vous : [Sauvegarde](#sauvegarde).
- Tout est conservé dans la sauvegarde GBA : les états de sauvegarde et la RAM de cartouche de chaque jeu, compressés avec
  LZO et retrouvés grâce à une somme de contrôle des 16 premiers Ko de la ROM et de son titre dans l'en-tête : les jeux
  qui ne diffèrent que plus loin (Pokémon Or et Argent) gardent chacun leurs sauvegardes. Les menus de sauvegarde
  affichent chaque entrée sous le nom du jeu dans la liste des jeux (sinon son titre dans l'en-tête) et marquent d'un
  `*` celles du jeu en cours.

  | RAM de cartouche du jeu | SRAM GBA de 64 Ko | SRAM GBA de 32 Ko |
  |---|---|---|
  | jusqu'à 8 Ko | écrite directement | écrite directement |
  | 32 Ko | écrite directement, tant que les états et les sauvegardes n'occupent pas ensemble plus de 28 Ko environ ; sinon par la sauvegarde automatique | compressée à l'ouverture du menu et par la sauvegarde automatique |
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
mGBA) : **214/916** avec v2.0a, comme avec v2.0. Blargg cpu_instrs et halt_bug réussissent ; la plupart des autres tests demandent une
synchronisation exacte au cycle près à l'intérieur d'une ligne, que Satoru laisse de côté au profit de la vitesse.


<details>
<summary>Résultats par collection</summary>

| Collection | réussis |
|---|--:|
| Blargg | 2/9 |
| Mooneye | 48/112 |
| Mooneye (wilbertpol) | 17/116 |
| GBMicrotest | 138/513 |
| SameSuite | 5/78 |
| AGE | 1/47 |
| Mealybug | 1/35 |
| acid2 | 0/2 |
| MBC3 tester | 1/1 |
| rtc3test | 1/3 |

</details>

### Problèmes connus

<details>
<summary><b>Tous les défauts connus de la v2.0a</b></summary>

- *Sauvegarde* : dans 151 jeux, il faut quelques secondes pour qu'une sauvegarde soit sur la cartouche, comme en v1.26. Ce que vous pouvez faire et les exceptions se trouvent plus haut, sous [Sauvegarde](#sauvegarde), et le temps de chaque jeu dans `Save_Times.txt`.
- *Plein écran* : certains jeux montrent encore des images déchirées dans les mouvements rapides, plus souvent avec la fréquence fixée à 60 qu'avec la fréquence automatique. Dans NBA Hoopz, des sprites qui clignotent manquent encore par moments. Dans Lucky Luke, le héros est en morceaux un instant après un coup, et dans Alien vs Predator le Predator quand il change de posture. Dracula Densetsu II et Puyo Wars ne montrent certaines parties du fond (les montagnes, les cartes bleues) qu'une image sur deux : avec la fréquence automatique elles manquent, avec la fréquence fixée à 60 elles sont là.
- *Image normale* : Cross Country Racing et It's a World Rally : la route a des bandes (en plein écran, elle est juste). V-Rally : la voiture est rarement déchirée pendant une ou deux images. Dans quelques jeux, dont Iron Man / X-O Manowar in Heavy Metal, certaines lignes ont de temps en temps de mauvaises couleurs pendant une seule image quand les couleurs changent, comme dans la v2.0.
- *Super Game Boy en image normale* : les zones de couleur peuvent être décalées de sept pixels au plus pendant que l'image défile (en plein écran, elles sont justes). Cela se voit surtout dans Animaniacs (une ligne verte en bas du niveau), Captain Tsubasa, Real Bout Special, Nintama Rantarou, Super Chinese Land 1.2.3 Dash, Super Chinese Land 3, Slam Dunk 2 et sur le logo de FIFA International Soccer.
- *Autres couleurs* : Taz-Mania en plein écran : le personnage sous la ligne d'eau. Logical : des couleurs qui changent au cours de l'image.
- *Son* : Kirby Tilt 'n' Tumble : la voix est hachée.
- *Blocages* : Space Invasion (Rocket Games, aussi dans les deux cartouches doubles) s'arrête sur « GET READY! » avant le niveau 1, comme en v1.20 et v1.26.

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
| `make VARIANT=ezo_plugin`, `ezode_plugin` | `satoru_ezo_plugin.gba`, `satoru_ezode_plugin.gba` | comme *ezo* et *ezode*, uniquement comme plugin dans le menu d'une EZ-Flash Omega |
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | horloge supposée |
| `make VARIANT=everdrive_tilt` | `satoru_everdrive_tilt.gba` | horloge supposée ; capteur d'inclinaison de l'EverDrive GBA Pro pour les jeux MBC7 (expérimental) |
| `make VARIANT=rumble` | `satoru_rumble.gba` | vibration aussi sur la broche GPIO 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | la sauvegarde est aussi gardée dans la flash ROM |
| `make VARIANT=superchis` | `satoru_superchis.gba` | *Acces ROM* reste toujours sur *Normal* (la mémoire de la SuperCard est trop lente) |

`make game.gbc [OUT=name.gba]` crée une ROM jouable, `make game1.gbc game2.gb ...` une compilation avec un
menu de sélection. Chaque ROM est complétée ou tronquée à la taille indiquée dans son en-tête (l'en-tête de 512 octets
d'un copieur est reconnu) ; le résultat doit tenir dans 32 Mo.

Les fichiers de la v2.0a peuvent être compilés à l'octet près sans devkitPro : `sh tools/toolchain/build_release.sh out`, voir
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

ChisCart a offert des cartouches pour tester Satoru. Merci !

<p align="center">
  <a href="https://buymeacoffee.com/excalica" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="180"></a>
</p>

<sub>Satoru est développé avec l'aide d'outils d'IA sous la direction et la vérification du développeur – voir [utilisation de l'IA](AI_USAGE.md#français).</sub>
