# F12 · Konzepte für Oberfläche und Ladebildschirm

Stand 27.12.2026. Jonas: „die ui im game ist so eintönig man erkennt nirgents einen unterschied“. Das stimmt: Alle Fenster sind dunkelblau, alle Karten gleich, fast alle Knöpfe blau. 

**Entschieden am 27.12.2026:** Konzept 3 Möbelkatalog, dazu der Ladebildschirm Kino. Jonas: „baumarkt ui aufbau so wie im bild und style 3.“ und „loading screen will ich kino“. Gebaut, siehe [Beleg](../evidence/F12.md). Unten stehen die Entwürfe, aus denen er gewählt hat.

![Vergleich](ui/uebersicht.png)

| | Idee | Stark | Schwach | Aufwand |
|---|---|---|---|---|
| [1 Farbwelten](ui/1-farbwelten.png) | Jeder Bereich hat eine Farbe, der Menüknopf hat dieselbe | Schnell zu verstehen, nah an heute | Am wenigsten eigen | klein |
| [2 Werkstatt](ui/2-werkstatt.png) | Regal, Pinnwand und Kreidetafel statt Fenster | Passt am besten zum Spiel, jedes Fenster ist sofort erkennbar | Handschrift ist klein schwerer zu lesen | groß |
| [3 Möbelkatalog](ui/3-katalog.png) | Hell, eine Ware groß im Bild | Sehr ruhig, große Knöpfe | Ein Tipp mehr beim Einkaufen | mittel |
| [4 Cartoon](ui/4-cartoon.png) | Dicke Ränder, knallige Kacheln | Fällt auf, viele Roblox-Spieler kennen den Stil | Sieht aus wie viele andere Spiele, lange Wörter werden eng | mittel |
| [5 Leitstand](ui/5-leitstand.png) | Bildschirm einer Fabrik, Fenster am Rand | Spiel bleibt sichtbar, viel Platz für Zahlen | Wirkt technisch, für Jüngere trockener | mittel |

## Empfehlung vor der Wahl

**2 Werkstatt.** Es ist das einzige Konzept, das nur zu diesem Spiel passt, und man erkennt jedes Fenster ohne Überschrift. Lange Texte bekommen eine klare Schrift, die Handschrift bleibt für Überschriften und Zettel. Wenn es schnell gehen soll, ist 1 der kleinste Umbau.

Mischen geht auch, zum Beispiel Werkstatt mit den farbigen Menüknöpfen aus 1.

## Fünf Ladebildschirme

Jonas: „loading screen auch 5 konzepte“. Links zu Beginn, rechts kurz vor Schluss.

![Ladebildschirme](ui/ladebildschirme.png)

| | Idee | Passt zu UI | Stark | Schwach |
|---|---|---|---|---|
| 1 Fließband | Holz läuft durch fünf Maschinen und wird ein Hocker | 1, 5 | Erklärt nebenbei das Spiel | Viele Icons auf einmal |
| 2 Auftragszettel | Jeder Ladeschritt ist ein Zettel mit Stempel | 2 | Man sieht genau, was fertig ist | Ruhiges Bild |
| 3 Kino | Große Bilder aus dem Spiel wechseln | 3 | Macht am meisten Lust aufs Spiel | Bilder müssen selbst erst laden, schlecht bei langsamem Netz |
| 4 Lieferfahrt | Das Quad fährt den Balken entlang | 4 | Lustig, viel Bewegung | Sagt wenig über die Fabrik |
| 5 Bauplan | Die Halle baut sich Stück für Stück auf | 1, 5 | Braucht gar keine Bilder, also sofort da | Wirkt ruhiger |

**Empfehlung: 2 Auftragszettel**, zusammen mit der UI „Werkstatt“. Wer etwas anderes für die UI wählt: 5 Bauplan ist auf schwachen Handys am sichersten.

Alle fünf zeigen den echten Fortschritt aus [F11](../evidence/F11.md). „Überspringen“ nach 20 Sekunden bleibt, ist in den Bildern aber nicht gezeichnet.

## Gilt für alle fünf UI-Konzepte

- Kaufbar, zu teuer, abholbereit, läuft und gehört dir sehen verschieden aus, nicht nur durch die Farbe.
- Gezeichnet in 800 × 360, dem Format des Galaxy A06. Joystick, Sprungknopf und die Leiste von Roblox bleiben frei.
- Icons und Hintergrund sind aus dem Spiel. Beträge und Ziele sind Beispiele.
- Gebaut aus Flächen, Rändern, Verläufen und Bildern, das kann Roblox auch.

## Noch nicht gelöst

- Die Umschaltung „In die Hand“ und „Quad“ im Baumarkt, die Rangliste und der Hinweis „auch ohne Robux“ fehlen in den Entwürfen teilweise und kommen beim Bauen dazu.
- Ob jede Schrift in Roblox alle Zeichen für Polnisch hat, ist nicht geprüft.
- Die anderen Fenster (Neustart, Büro, Fahrzeugkauf, Möbelmarkt) sind noch nicht gezeichnet.

## Nach der Wahl

1. Das gewählte Konzept für alle Fenster zeichnen.
2. Gemeinsame Bausteine in `wm02-hud.client.luau` umbauen, dann Fenster für Fenster.
3. Auf dem A06 im Simulator in allen sieben Sprachen prüfen.

Neu rendern: `bash docs/plan/ui/render.sh`
