# F1 · Quad springt mit den Vorderreifen

Meldung von Jonas am 23.12.2026: Ab und zu springt das Quad mit den Vorderreifen.

**Ursache:** Die Stoßstange ist schmaler als die Reifen und sitzt etwa 1,6 Studs über dem Boden. Bei niedrigen Hindernissen oder einem Treffer mit der Ecke berührt zuerst der Reifen, klettert hoch und wirft die Achse in die Luft. Typische Stellen: Grüninseln an Baumarkt und Händler (0,7 Studs), Paletten auf den Höfen (0,5 Studs). Anfahren, Bremsen und Richtungswechsel auf flachem Boden waren nicht die Ursache (höchstens 2,3° Nicken).

**Änderung:**

- [wm02-rigs](../../tools/studio/wm02-rigs.luau): unsichtbarer, glatter Schutz vorn und hinten in Reifenbreite, nur am Quad.
- [guard.luau](../../assets/opus/f1-install/guard.luau), einmal im Place ausgeführt: Der Schutz berührt das Gelände nicht (Gruppen `WMGuard` und `WMFloor`). Die unsichtbaren Kästen von zwölf flachen Paletten sind jetzt 1 Stud hoch.

**Messung**, höchster Abstand der Vorderreifen vom Boden in Studs, im Studio mit echtem Fahrer:

| Fall | Vorher | Nachher |
|---|---|---|
| Ecke an 1 Stud hoher Kante | 0,61 bis 1,04 in 5 von 5 Versuchen | höchstens 0,03 in 9 Versuchen |
| Ecke an 4 Studs hoher Wand | höchstens 0,02 | höchstens 0,02 in 9 Versuchen |
| Rückwärts an 0,7 | 0,70 | 0,00 |
| Wilde Fahrt auf dem Hof, 24 s | 2 Sprünge | 0 |

Test: [wm02-test-hop](../../tools/studio/wm02-test-hop.luau).

**Lieferrouten**, alle zwölf mit allen fünf Fahrzeugen: Quad 12 von 12, kein Fahrzeug kippt um. Quad fast gleich schnell wie vorher, nur Heide zum Baumarkt brauchte 88 statt 63 s mit 4 statt 1 Rücksetzern. 4 Lkw-Fahrten blieben hängen, vorher waren es ebenfalls 4 von 60.

## Offen

- Über flache Stufen bis etwa 0,5 Studs fährt das Quad weiterhin und hebt dabei kurz ab. Bekannt sind das Podest und das Deck am Händler (0,4).
- Echtes Handy.
