# F9 · Konzept für den Robux-Shop

Stand 27.12.2026, von Jonas angenommen. Schritt 1 ist [eingebaut](../evidence/F9.md), Schritt 2 und 3 noch nicht. Alle Preise sind Startwerte zum Testen.

## Idee

Wer zahlt, spart Zeit oder sieht besser aus. Wer nicht zahlt, kann trotzdem alles erreichen. Viele kleine Sachen ab 5 Robux, dazu wenige große für 199 bis 499.

## Dauerhaft (Game Pass)

| Was | Wirkung | Robux |
|---|---|---|
| Doppelter Verkauf | Jeder Verkauf bringt das Doppelte | 299 |
| Großer Gepäckträger | Quad trägt 4 kleine oder 2 große Pakete statt 2 oder 1 | 99 |
| Fleißiges Team | Mitarbeiter arbeiten 25 % schneller | 199 |
| Chef-Paket | Goldenes Quad, goldenes Firmenschild, Titel „Chef“ über dem Kopf, 10 % mehr beim Verkauf | 499 |
| Lackiererei | Alle Farben und Muster für alle Fahrzeuge | 149 |

## Immer wieder kaufbar

| Was | Wirkung | Robux |
|---|---|---|
| Geld klein, mittel, groß | 10 %, 35 % oder 100 % des Geldes, das der aktuelle Lauf für den Neustart verlangt | 25 / 75 / 179 |
| Edelsteine | 5, 15 oder 40 Stück für dauerhafte Vorteile | 49 / 129 / 299 |
| Großauftrag | 15 Minuten lang doppelter Verkauf, nur für dich | 29 |
| Stadtfest | 15 Minuten lang 50 % mehr Verkauf für alle auf dem Server, dein Name steht dabei | 59 |
| Eillieferung | Die bestellte Lieferung kommt sofort | 9 |
| Feuerwerk über der Fabrik | Nur Spaß, alle sehen es | 5 |
| Kaffee für Ida | Ida bedankt sich und tanzt | 5 |

**Beispiel Geld:** Im ersten Lauf sind das 250, 875 oder 2.500 $, im fünften 150.000, 525.000 oder 1.500.000 $. So bleibt ein Paket immer gleich viel wert, und niemand überspringt mit einem Kauf das ganze Spiel. Die Pflichtkäufe und verkauften Möbel verlangt der Neustart weiterhin.

## Regeln

- **Keine Glückskisten.** Zufall gegen Robux muss alle Chancen offenlegen und ist nicht für jeden Spieler erlaubt. Deshalb verkaufen wir auch keine höhere Chance auf Meisterstücke.
- **Kein Druck.** Kein Fenster, das von selbst aufgeht, kein Countdown, nichts im Tutorial. Der Shop-Knopf erscheint nach dem ersten verkauften Möbelstück.
- **Kein Kauf aus Versehen.** Bodenplatten kaufen beim Draufstehen. Robux gibt es deshalb nur über Knöpfe im Menü.
- **Ranglisten bleiben fair.** Gekauftes Geld und Bonus aus Käufen zählen dort nicht mit.
- **Neustart.** Game Pässe und Edelsteine bleiben, Geld verfällt. Wenn der Neustart schon möglich ist, warnt der Shop vor dem Geldkauf.
- **Boni zusammen** bringen höchstens das Dreifache beim Verkauf.

## Wo man ihn findet

Ein Knopf in der Leiste mit drei Seiten: Vorteile, Pakete, Aussehen. Zusätzlich an zwei passenden Stellen je ein kleiner Knopf: „Geld holen“, wenn das Geld für einen Kauf fehlt, und „Eillieferung“ bei einer laufenden Bestellung. Alles in sieben Sprachen, zuerst für das Galaxy A06 gestaltet.

## Technik

- Preise immer live von Roblox laden und nie fest in den Text schreiben. Bei Pässen sind regionale Preise von Haus aus an und liegen bis zu 70 % niedriger.
- Ein einziges Skript nimmt Käufe an. Es speichert die Kaufnummer zusammen mit der Ware und bestätigt erst danach. So geht nichts verloren und nichts kommt doppelt.
- Bricht die Verbindung ab, kommt die Ware beim nächsten Beitritt.
- Alte Spielstände laden unverändert, gekaufte Sachen sind ein neues Feld.

## Reihenfolge

1. **Grundlage:** Kaufskript, Shop-Fenster, doppelter Verkauf, Geldpakete, Großauftrag.
2. **Nützliches:** Gepäckträger, Team, Edelsteine, Eillieferung.
3. **Aussehen und Spaß:** Chef-Paket, Lackiererei, Feuerwerk, Kaffee, Stadtfest.

Vorher sollten ein paar echte Neulinge das Spiel gespielt haben, sonst passen die Preise nicht zum Tempo. Die Produkte selbst werden im Roblox-Konto von Jonas angelegt, das braucht sein OK.

## Erfolgreich, wenn

Mindestens 2 von 100 Spielern kaufen etwas, und wer nichts kauft, spielt genauso lange weiter wie vorher. Beides vor und nach dem Start messen. Die 2 % sind ein Ziel, kein Erfahrungswert.

## Woher die Zahlen kommen

- Vergleich: „2x Cash“ kostet in War Tycoon je nach Artikel [199](https://www.sportskeeda.com/roblox-news/7-best-roblox-war-tycoon-gamepasses-to-use-august-2024) oder [399](https://www.sportskeeda.com/roblox-news/5-best-gamepasses-use-roblox-war-tycoon) Robux.
- Regeln von Roblox: [Zufall gegen Robux](https://create.roblox.com/docs/production/monetization/paid-random-items), [regionale Preise](https://create.roblox.com/docs/production/monetization/regional-pricing), [Käufe annehmen](https://create.roblox.com/docs/production/monetization/developer-products).
- Alle anderen Preise und Prozente sind mein Vorschlag, nicht gemessen.
