# Satoru – KI-Nutzung / AI usage

**Deutsch** · [English](#english) · [Español](#español) · [Français](#français) · [Italiano](#italiano)

---

## Deutsch

### Nutzung KI-gestützter Entwicklungswerkzeuge bei Satoru

Satoru ist ein Game-Boy- und Game-Boy-Color-Emulator für den Game Boy Advance, der auf Goomba, Goomba Color, Jagoomba Color und MiGoomba aufbaut und diese um eigene Funktionen, Fehlerbehebungen und Optimierungen erweitert.

Bei der Weiterentwicklung kommen KI-gestützte Werkzeuge – insbesondere Claude Code – gezielt als Analyse-, Review- und Entwicklungswerkzeuge zum Einsatz. Satoru ist kein autonom oder vollständig KI-generiertes Projekt. Die technische Leitung, die Architekturentscheidungen, die Definition der Anforderungen und die Verantwortung für die Integration und Freigabe von Änderungen liegen beim Entwickler.

1. Iterativer Entwicklungs- und Review-Prozess

Der Entwickler konzipiert technische Lösungen, definiert die Anforderungen an die Emulation und schreibt selbst Quellcode. Claude Code unterstützt ergänzend bei der Analyse, Überprüfung und Umsetzung von Änderungen.

Dazu gehören insbesondere:

- Analyse von bestehendem und neuem Code auf Fehler, Seiteneffekte und Wartbarkeit
- Untersuchung komplexer Zusammenhänge innerhalb der Emulationslogik
- Vorschläge zur Implementierung neuer Funktionen und zur Optimierung bestehender Routinen
- Unterstützung bei der Umsetzung und Überarbeitung von Code
- Erstellung und Pflege von Dokumentationen, mehrsprachigen README-Dateien, Changelogs und Release Notes

KI-generierte Vorschläge werden vom Entwickler bewertet, gegebenenfalls angepasst und erst nach eigener Prüfung in das Projekt übernommen.

2. Technische Schwerpunkte auf dem GBA

Ein zentrales Ziel von Satoru ist eine möglichst präzise und performante Emulation innerhalb der engen Hardware-Grenzen des Game Boy Advance. KI-gestützte Analysen und Code-Reviews unterstützen insbesondere in folgenden Bereichen:

- CPU-Emulation und ARM7TDMI-Assembler-Routinen
- PPU-Verhalten, Scanline-Verarbeitung und Bildausgabe
- Speicherverwaltung, Memory-Banking und Mapper-Besonderheiten einzelner Spiele
- DMA-Übertragungen, Timer-Verhalten und Echtzeituhr (RTC)
- Performance-Analysen und Optimierung von Frame-Zeiten

3. Automatisierte Tests und Referenzvergleiche

Technische Änderungen und Optimierungsvorschläge werden nach Möglichkeit anhand reproduzierbarer Tests und Messwerte bewertet. Dafür nutzt Satoru die Test- und Analyseinfrastruktur unter "tools/gbtest", die teilweise aus MiGoomba übernommen und erweitert wurde. Dazu gehört unter anderem eine Headless-Testumgebung auf Basis von libmgba.

Die Infrastruktur ermöglicht unter anderem:

- Automatisierte Ausführung und Analyse von Test-ROMs
- Referenzvergleiche gegen den GB-Emulationskern von libmgba, einschließlich der Erkennung visueller Regressionen
- Messung des GBA-Zyklusverbrauchs
- Vergleich verschiedener Builds und Darstellungsmodi (Normal- und Vollbildmodus)

4. Qualitätssicherung, Hardware-Tests und Verantwortung

Kein KI-Vorschlag wird ungeprüft übernommen. Referenzvergleiche mit libmgba liefern wichtige Hinweise auf Abweichungen und Regressionen, stellen jedoch keinen vollständigen Nachweis für das Verhalten auf echter GBA-Hardware dar.

Deshalb bleibt die Validierung auf einem realen Game Boy Advance ein wichtiger Bestandteil der Qualitätssicherung. Sie erfolgt durch eigene Tests des Entwicklers auf realer Hardware sowie durch Rückmeldungen aus der Community zum Verhalten auf tatsächlichen Geräten.

Die Bewertung, Anpassung, Integration und Freigabe aller Änderungen liegt in der Verantwortung des Entwicklers.

5. Herkunft und Nachvollziehbarkeit der Codebasis

Die übernommenen Bestandteile aus den Vorgängerprojekten Goomba, Goomba Color, Jagoomba Color und MiGoomba sind innerhalb der Codebasis nachvollziehbar abgegrenzt. Die Herkunft und Entwicklung von Änderungen lassen sich anhand der Git-Historie und der jeweiligen Copyright- und Lizenzhinweise nachvollziehen. Eigene Erweiterungen und Änderungen werden davon getrennt dokumentiert.

---

## English

### Use of AI-assisted development tools in Satoru

Satoru is a Game Boy and Game Boy Color emulator for the Game Boy Advance. It builds on Goomba, Goomba Color, Jagoomba Color and MiGoomba and extends them with its own features, fixes and optimisations.

AI-assisted tools – in particular Claude Code – are used selectively as tools for analysis, review and development. Satoru is not an autonomous or fully AI-generated project. Technical direction, architectural decisions, the definition of requirements and the responsibility for integrating and releasing changes lie with the developer.

1. Iterative development and review process

The developer designs technical solutions, defines the requirements for the emulation and writes source code himself. Claude Code assists with the analysis, review and implementation of changes.

This includes in particular:

- Analysing existing and new code for bugs, side effects and maintainability
- Investigating complex interactions within the emulation logic
- Suggesting implementations of new features and optimisations of existing routines
- Assisting with the implementation and revision of code
- Writing and maintaining documentation, multilingual README files, changelogs and release notes

AI-generated suggestions are assessed by the developer, adapted where necessary and only taken into the project after his own review.

2. Technical focus on the GBA

A central goal of Satoru is emulation that is as accurate and fast as possible within the tight hardware limits of the Game Boy Advance. AI-assisted analysis and code reviews help in particular in these areas:

- CPU emulation and ARM7TDMI assembler routines
- PPU behaviour, scanline processing and picture output
- Memory management, memory banking and the mapper peculiarities of individual games
- DMA transfers, timer behaviour and the real-time clock (RTC)
- Performance analysis and optimisation of frame times

3. Automated tests and reference comparisons

Technical changes and optimisation proposals are, wherever possible, assessed by reproducible tests and measurements. For this Satoru uses the test and analysis infrastructure in "tools/gbtest", partly taken over from MiGoomba and extended. It includes a headless test environment based on libmgba.

Among other things, the infrastructure allows:

- Automated running and analysis of test ROMs
- Reference comparisons against libmgba's GB emulation core, including the detection of visual regressions
- Measurement of GBA cycle use
- Comparison of different builds and display modes (normal and full screen)

4. Quality assurance, hardware tests and responsibility

No AI suggestion is taken over unchecked. Reference comparisons with libmgba give important hints at deviations and regressions, but they are no complete proof of the behaviour on real GBA hardware.

Validation on a real Game Boy Advance therefore remains an important part of quality assurance. It is done through the developer's own tests on real hardware and through feedback from the community on the behaviour on actual devices.

Assessing, adapting, integrating and releasing all changes is the responsibility of the developer.

5. Origin and traceability of the code base

The parts taken over from the predecessor projects Goomba, Goomba Color, Jagoomba Color and MiGoomba are traceably delimited within the code base. The origin and development of changes can be followed through the Git history and the respective copyright and licence notices. Satoru's own extensions and changes are documented separately from them.

---

## Español

### Uso de herramientas de desarrollo asistidas por IA en Satoru

Satoru es un emulador de Game Boy y Game Boy Color para Game Boy Advance que parte de Goomba, Goomba Color, Jagoomba Color y MiGoomba y los amplía con funciones, correcciones y optimizaciones propias.

En su desarrollo se emplean de forma selectiva herramientas asistidas por IA – en particular Claude Code – como herramientas de análisis, revisión y desarrollo. Satoru no es un proyecto autónomo ni generado por completo con IA. La dirección técnica, las decisiones de arquitectura, la definición de los requisitos y la responsabilidad de integrar y publicar los cambios corresponden al desarrollador.

1. Proceso iterativo de desarrollo y revisión

El desarrollador concibe las soluciones técnicas, define los requisitos de la emulación y escribe él mismo código fuente. Claude Code ayuda además en el análisis, la revisión y la implementación de cambios.

Esto incluye en particular:

- Análisis del código existente y nuevo en busca de errores, efectos secundarios y mantenibilidad
- Estudio de relaciones complejas dentro de la lógica de emulación
- Propuestas para implementar nuevas funciones y optimizar rutinas existentes
- Ayuda en la implementación y revisión del código
- Redacción y mantenimiento de documentación, archivos README en varios idiomas, registros de cambios y notas de versión

Las propuestas generadas por IA las evalúa el desarrollador, las adapta si es necesario y solo las incorpora al proyecto tras revisarlas él mismo.

2. Prioridades técnicas en la GBA

Un objetivo central de Satoru es una emulación lo más precisa y rápida posible dentro de los estrechos límites de hardware de la Game Boy Advance. Los análisis y revisiones de código asistidos por IA ayudan especialmente en estas áreas:

- Emulación de la CPU y rutinas en ensamblador ARM7TDMI
- Comportamiento de la PPU, procesamiento por líneas y salida de imagen
- Gestión de memoria, cambio de bancos y particularidades de los mappers de juegos concretos
- Transferencias DMA, comportamiento de los temporizadores y reloj de tiempo real (RTC)
- Análisis de rendimiento y optimización de los tiempos por fotograma

3. Pruebas automatizadas y comparaciones de referencia

Siempre que es posible, los cambios técnicos y las propuestas de optimización se evalúan mediante pruebas y mediciones reproducibles. Para ello Satoru usa la infraestructura de pruebas y análisis de "tools/gbtest", tomada en parte de MiGoomba y ampliada. Incluye, entre otras cosas, un entorno de pruebas sin interfaz basado en libmgba.

La infraestructura permite, entre otras cosas:

- Ejecución y análisis automatizados de ROMs de prueba
- Comparaciones de referencia con el núcleo de emulación de GB de libmgba, incluida la detección de regresiones visuales
- Medición del consumo de ciclos de la GBA
- Comparación de distintas compilaciones y modos de imagen (normal y pantalla completa)

4. Control de calidad, pruebas en hardware y responsabilidad

Ninguna propuesta de la IA se adopta sin revisarla. Las comparaciones con libmgba dan indicios importantes de desviaciones y regresiones, pero no son una prueba completa del comportamiento en una GBA real.

Por eso la validación en una Game Boy Advance real sigue siendo una parte importante del control de calidad. Se hace con pruebas propias del desarrollador en hardware real y con los comentarios de la comunidad sobre el comportamiento en consolas reales.

La evaluación, adaptación, integración y publicación de todos los cambios es responsabilidad del desarrollador.

5. Origen y trazabilidad del código

Las partes tomadas de los proyectos anteriores Goomba, Goomba Color, Jagoomba Color y MiGoomba están delimitadas de forma trazable dentro del código. El origen y la evolución de los cambios pueden seguirse mediante el historial de Git y los avisos de copyright y licencia correspondientes. Las ampliaciones y cambios propios se documentan por separado.

---

## Français

### Utilisation d'outils de développement assistés par IA dans Satoru

Satoru est un émulateur Game Boy et Game Boy Color pour la Game Boy Advance qui s'appuie sur Goomba, Goomba Color, Jagoomba Color et MiGoomba et les enrichit de fonctions, corrections et optimisations propres.

Pour son développement, des outils assistés par IA – en particulier Claude Code – sont utilisés de manière ciblée comme outils d'analyse, de revue et de développement. Satoru n'est pas un projet autonome ni entièrement généré par IA. La direction technique, les choix d'architecture, la définition des exigences et la responsabilité de l'intégration et de la publication des modifications incombent au développeur.

1. Processus itératif de développement et de revue

Le développeur conçoit les solutions techniques, définit les exigences de l'émulation et écrit lui-même du code source. Claude Code l'assiste en complément pour l'analyse, la vérification et la mise en œuvre des modifications.

Cela comprend notamment :

- L'analyse du code existant et nouveau à la recherche d'erreurs, d'effets de bord et de problèmes de maintenabilité
- L'étude d'interactions complexes au sein de la logique d'émulation
- Des propositions pour implémenter de nouvelles fonctions et optimiser des routines existantes
- L'aide à la mise en œuvre et à la révision du code
- La rédaction et la mise à jour de la documentation, des README multilingues, des journaux de modifications et des notes de version

Les propositions générées par IA sont évaluées par le développeur, adaptées si nécessaire et n'entrent dans le projet qu'après sa propre vérification.

2. Priorités techniques sur la GBA

Un objectif central de Satoru est une émulation aussi précise et rapide que possible dans les limites matérielles étroites de la Game Boy Advance. Les analyses et revues de code assistées par IA aident en particulier dans ces domaines :

- Émulation du CPU et routines en assembleur ARM7TDMI
- Comportement du PPU, traitement par ligne et sortie de l'image
- Gestion de la mémoire, changement de banques et particularités des mappers de certains jeux
- Transferts DMA, comportement des timers et horloge temps réel (RTC)
- Analyses de performance et optimisation des temps par image

3. Tests automatisés et comparaisons de référence

Dans la mesure du possible, les modifications techniques et les propositions d'optimisation sont évaluées par des tests et des mesures reproductibles. Satoru utilise pour cela l'infrastructure de test et d'analyse de « tools/gbtest », reprise en partie de MiGoomba et étendue. Elle comprend notamment un environnement de test sans interface basé sur libmgba.

Cette infrastructure permet entre autres :

- L'exécution et l'analyse automatisées de ROM de test
- Des comparaisons de référence avec le cœur d'émulation GB de libmgba, y compris la détection de régressions visuelles
- La mesure de la consommation de cycles de la GBA
- La comparaison de différentes versions et modes d'affichage (normal et plein écran)

4. Assurance qualité, tests sur matériel et responsabilité

Aucune proposition de l'IA n'est reprise sans vérification. Les comparaisons avec libmgba donnent des indices importants d'écarts et de régressions, mais ne constituent pas une preuve complète du comportement sur une vraie GBA.

La validation sur une vraie Game Boy Advance reste donc une partie importante de l'assurance qualité. Elle repose sur les propres tests du développeur sur du matériel réel et sur les retours de la communauté concernant le comportement sur de vraies consoles.

L'évaluation, l'adaptation, l'intégration et la publication de toutes les modifications relèvent de la responsabilité du développeur.

5. Origine et traçabilité du code

Les parties reprises des projets précédents Goomba, Goomba Color, Jagoomba Color et MiGoomba sont délimitées de façon traçable dans le code. L'origine et l'évolution des modifications se suivent dans l'historique Git et dans les mentions de copyright et de licence correspondantes. Les extensions et modifications propres sont documentées séparément.

---

## Italiano

### Uso di strumenti di sviluppo assistiti dall'IA in Satoru

Satoru è un emulatore di Game Boy e Game Boy Color per Game Boy Advance che si basa su Goomba, Goomba Color, Jagoomba Color e MiGoomba e li estende con funzioni, correzioni e ottimizzazioni proprie.

Nello sviluppo vengono impiegati in modo mirato strumenti assistiti dall'IA – in particolare Claude Code – come strumenti di analisi, revisione e sviluppo. Satoru non è un progetto autonomo né interamente generato dall'IA. La direzione tecnica, le scelte architetturali, la definizione dei requisiti e la responsabilità dell'integrazione e del rilascio delle modifiche spettano allo sviluppatore.

1. Processo iterativo di sviluppo e revisione

Lo sviluppatore progetta le soluzioni tecniche, definisce i requisiti dell'emulazione e scrive egli stesso codice sorgente. Claude Code lo affianca nell'analisi, nella verifica e nell'implementazione delle modifiche.

Ciò comprende in particolare:

- Analisi del codice esistente e nuovo alla ricerca di errori, effetti collaterali e problemi di manutenibilità
- Studio di interazioni complesse all'interno della logica di emulazione
- Proposte per implementare nuove funzioni e ottimizzare routine esistenti
- Supporto nell'implementazione e nella revisione del codice
- Stesura e aggiornamento della documentazione, dei README multilingue, dei changelog e delle note di rilascio

Le proposte generate dall'IA vengono valutate dallo sviluppatore, adattate se necessario e integrate nel progetto solo dopo una sua verifica.

2. Priorità tecniche sul GBA

Un obiettivo centrale di Satoru è un'emulazione il più possibile precisa e veloce entro gli stretti limiti hardware del Game Boy Advance. Le analisi e le revisioni del codice assistite dall'IA aiutano in particolare in questi ambiti:

- Emulazione della CPU e routine in assembler ARM7TDMI
- Comportamento della PPU, elaborazione per riga e uscita dell'immagine
- Gestione della memoria, cambio di banco e particolarità dei mapper dei singoli giochi
- Trasferimenti DMA, comportamento dei timer e orologio in tempo reale (RTC)
- Analisi delle prestazioni e ottimizzazione dei tempi per fotogramma

3. Test automatizzati e confronti di riferimento

Per quanto possibile, le modifiche tecniche e le proposte di ottimizzazione vengono valutate con test e misurazioni riproducibili. A questo scopo Satoru usa l'infrastruttura di test e analisi in "tools/gbtest", ripresa in parte da MiGoomba ed estesa. Comprende tra l'altro un ambiente di test senza interfaccia basato su libmgba.

L'infrastruttura permette tra l'altro:

- Esecuzione e analisi automatizzate di ROM di test
- Confronti di riferimento con il nucleo di emulazione GB di libmgba, inclusa l'individuazione di regressioni visive
- Misurazione del consumo di cicli del GBA
- Confronto di build e modalità di visualizzazione diverse (normale e schermo intero)

4. Controllo qualità, test su hardware e responsabilità

Nessuna proposta dell'IA viene adottata senza verifica. I confronti con libmgba danno indicazioni importanti su differenze e regressioni, ma non sono una prova completa del comportamento su un vero GBA.

Per questo la verifica su un vero Game Boy Advance resta una parte importante del controllo qualità. Avviene tramite i test dello sviluppatore su hardware reale e tramite i riscontri della comunità sul comportamento su dispositivi reali.

La valutazione, l'adattamento, l'integrazione e il rilascio di tutte le modifiche sono responsabilità dello sviluppatore.

5. Origine e tracciabilità del codice

Le parti riprese dai progetti precedenti Goomba, Goomba Color, Jagoomba Color e MiGoomba sono delimitate in modo tracciabile all'interno del codice. L'origine e l'evoluzione delle modifiche si possono seguire tramite la cronologia Git e le relative note di copyright e licenza. Le estensioni e modifiche proprie sono documentate separatamente.
