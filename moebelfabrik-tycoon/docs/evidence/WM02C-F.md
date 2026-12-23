# WM-02C bis F · Studio und Blender am 21.12.2026

Privater Place 79033653140107. Ausgangsstände 169 und 175. Änderungen im Editor gespeichert. Kein Publish des Spiels. Prüfdaten ausschließlich in Studio. Der Code unter tools/studio/wm02-* ist die Integrationsfassung.

## WM-02C · T02

Beim Aufsteigen blockierten zwei verankerte Hüllkörper in einem Unterordner das Quad. Die Parklogik bearbeitet jetzt auch diese Körper. W, S, F und Abspringen im Einzelspieler geprüft. Einmal kippte das Quad an der Marktausfahrt im parallelen Testbetrieb. Steigung, Lenkung und Kollision mit Gegenverkehr sind als Ursache nicht getrennt. Bergung bei besetztem Sitz abgewiesen. Nach Absteigen von (−280,59 / −50,88) auf (−267 / −55) aufgerichtet, großes Paket vorhanden und 40 $ unverändert. Kein Rücktransport zum Hof.

[Wegpunkte](../../tools/studio/wm02-routes.py) und [Physiktest](../../tools/studio/wm02-test-routes.luau) für sechs separat gelenkte Quads. Ziel jeweils Bucht 2. Die Tabelle enthält eine erfolgreiche Messreihe in Sekunden. Parallel fahrende unbesetzte Testquads mit Serverphysik und denselben Achsen und Motoren wie im Spiel. Beim Händlerlauf standen alle 21 Bauteilgruppen auf jedem Hof. Der spätere Ausbau mit vier Hallen existiert noch nicht. Summe der beiden Hinfahrten, ohne Be- und Entladezeit.

| Hof | Baumarkt | Möbelhandel | Summe |
| --- | ---: | ---: | ---: |
| West | 40,6 | 94,9 | 135,5 |
| Heide | 73,1 | 65,6 | 138,7 |
| Hang | 97,4 | 51,7 | 149,1 |
| Au | 47,7 | 100,1 | 147,8 |
| Mühle | 57,1 | 84,5 | 141,6 |
| Süd | 84,3 | 56,5 | 140,8 |

Erster Durchgang zum Markt von Heide, Hang, Au und Süd in 71,1 / 87,1 / 47,6 / 90,5 s. Mühle stoppte vor dem Ziel, während auch das Spielerquad an der Bucht stand. Beim Händler 65,5 / 51,5 / 100,3 / 56,6 s und Mühle 84,4 s. Ein früherer Spieler-Lauf von West mit vereinfachtem Kauf direkt an der Bucht ergab 39,4 s zum Markt und 106,3 s von der Werkbank zum Händler, Kontostand 100 → 40 → 125 $. Doppelter Kauf und Verkauf brachten keinen Vorteil. Beim Herausfahren wurde die Reservierung frei.

Mehrere Einzelwege überschreiten den Richtwert von 40–60 s. Die sechs Standorte bleiben für Vergleiche erhalten. Noch offen sind belastbare Vergleichsläufe mit echten Spielern, konkurrierende Reservierungen, Gerätevergleich und spätere Zufahrten im Endausbau.

[Ladebildschirm](../../tools/studio/wm02-loading.client.luau) in ReplicatedFirst. Die Fortschrittsanzeige bildet fünf Bereitschaftsstufen ab. Ein Klick auf Überspringen entfernte die Oberfläche im verlängerten Clienttest. Normaler Einstieg mit HUD geprüft. Der Test umfasst keine Messung auf einem echten Mobilgerät.

[Aufnahme des Ladebildschirms](WM02-Loading.jpg). Für die Aufnahme war die Anzeige im Test verlängert. Die gespeicherte Mindestzeit beträgt 1,6 Sekunden.

[Simulierter Reservierungstest](../../tools/studio/wm02-test-claims.luau) im Edit-Modus mit extrahierten Serverfunktionen und isolierten Lua-Tabellen. Sechs unterschiedliche Höfe, Ablehnung der siebten Anfrage, Wiedervergabe, konkurrierende Quadbelegung, kein Direktkauf bei besetztem Fahrersitz und Freigabe nach Verlassen oder Trennung bestanden. Der Server löscht zunächst alle veralteten Reservierungen, damit der Wechsel von Bucht 4 zu 1 die neue Anzeige behält. Studio startete nach einem Hänger der Play-Schnittstelle über die normale Testschaltfläche. Einzelspieler-Einstieg erneut geprüft, Edit-Modus wiederhergestellt.

## WM-02D · Markt und Transport

[Verkaufsraum mit zurückgesetzter Dachkante](WM02-StoreFront.jpg)

Verkaufsraum 100894851761383 mit 36 Meshes und 25 unsichtbaren Kollisionskörpern. Drei Strahlproben über die Eingangsbreite waren frei. Die Kasse deaktiviert die Fahrzeugoption ohne geparktes eigenes Quad. Separater Test mit 500 $ und Baukäufen bis 349 $. Zwei normale Pakete in der Hand, ein großes auf dem Quad, drei unterschiedliche Chargen, Saldo 229 $. Alle weiteren Bestelloptionen gesperrt. [160 Aktionen im isolierten Profiltest](../../tools/studio/wm02-test-economy.luau) bestanden. Startwert anschließend 100 $.

Erneuter Lauf mit dem neuen Laden und regulärem Startguthaben. Spieler auf West, F zum Aufsteigen, Skript lenkte das besetzte Quad über die physische Fahrzeugsteuerung. Kein Versetzen des Quads. 40,8 s bis Bucht 2, zu Fuß per Humanoid.MoveTo durch den Eingang, E und Mausklick an der Kasse. Großes Holzpaket in der Hand, 40 $ Rest. Zu Fuß zurück, auf das Quad geladen, rückwärts ausgeparkt, 42,9 s Fahrt zur Werkbank. Zuschnitt, Entnahme und manuelles Umladen. Nach 97,5 s an Händlerbucht 2 angekommen. Verkauf für 85 $, Saldo 125 $, beide Ablagen leer, erneuter Verkauf abgewiesen. Die erste Positionierung neben dem Quad wurde im Test gesetzt. Die Fahrt und die Wege am Laden erfolgten ohne Teleport.

[An der Kasse](WM02-StoreTill.jpg) · [Kaufoptionen mit Parkplatz](WM02-StoreOpen.jpg) · [Bretter unterwegs](WM02-RoadRun.jpg)

## WM-02E und F · Tor und Geometrie

[Geöffnetes Tor](WM02-Doorway.jpg) · [Fenster und Oberlichter von innen](WM02-Interior.jpg). Für diese Aufnahmen wurden die 21 Gruppen in einer temporären Vorschau angezeigt. Keine Freischaltung im Startprofil. Die obere Kante der Holzblende liegt jetzt bei 5,06 m, unterhalb der blauen Fassade.

Alle 26 zum Prüfzeitpunkt vorhandenen Projektdateien mit Endung .blend und das Referenz-GLB aus IN-01 sind mit Einzelprotokollen erfasst. Zur Wiederholung extract.py in Blender im Hintergrund ausführen, anschließend audit.py mit NumPy und Shapely 2. Die Rohgeometrie liegt im temporären Verzeichnis WM02F.

Modell 88326557099533 mit 16 Meshes. Acht bewegliche Sektionen, echte Öffnungen hinter den Frontscheiben und Oberlichtern. Seitenscheiben und Rückseite ebenfalls transparent. Schließen und Öffnen per E geprüft, Kollisionskörper schaltet um. Ein Quad unter dem Tor verhindert das Schließen. [Studio-Aufnahme](WM02-GateClosed.jpg)

Die [statische Prüfung](../../assets/wm02/audit/) durchsucht triangulierte Meshes nach gleichgerichteten, flächengleichen Überdeckungen. Auch verdeckte Unterseiten, Materialkontakte und historische Varianten sind enthalten. Treffer sind Verdachtsfälle. Kein vollständiger Beweis für alle Kamera- und Animationszustände. Die [Nacharbeit](../../assets/wm02/finish/) 137758576763219 korrigiert Ladenrahmen, Hallenseiten und Hofschild. Das Vordach wurde in Studio mitsamt Kollisionskörper hinter die Vorderseite des Marktlogos zurückgesetzt. Die [Tanne](../../assets/wm02/fir/) 94570471644278 wurde 1,5 m nach Süden versetzt. Der zugehörige äußere Kartenbereich hatte keinen Stammkollider. In Studio werden die Korrekturen über den WM-01-Bestand gelegt.

Die Prüfung der Platzierung fand bei 68 Skylinehäusern und 94 Nachbargebäuden keine weiteren bestätigten Gebäudekonflikte. Lampen über der Fahrbahn haben mindestens 6,4 m Abstand. Kontakte zwischen Pflanzen und Steinen sowie weitere Kandidaten aus dem Flächentest sind nicht vollständig visuell beurteilt. Die separate Prüfung der vier korrigierten Baum-Meshes ergab keine koplanaren Treffer.
