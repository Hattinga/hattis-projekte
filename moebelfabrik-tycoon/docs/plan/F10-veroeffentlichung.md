# F10 · Was bis zur Veröffentlichung fehlt

Stand 27.12.2026, Regeln von Roblox am selben Tag nachgelesen. Veröffentlicht wird nur auf Auftrag von Jonas.

## Entschieden am 28.12.2026

Jonas: „zuerst ab 16 und dann sobald die requrements für alle“. Also zuerst für **Spieler ab 16** öffnen, danach **für alle**, sobald die Bedingungen von Roblox erfüllt sind. Den Startschuss gibt Jonas jeweils selbst.

| | Ab 16 | Für alle |
|---|---|---|
| Konto mindestens 2 Tage alt, ohne Verstöße | ja | ja |
| Alterscheck | Gesicht oder Ausweis | unter 18 Gesicht, ab 18 Ausweis |
| Anmeldung in zwei Schritten (2FA) | – | ja |
| Fragebogen zum Inhalt | erste Frage reicht, dann ohne Altersfreigabe | ganz, Ergebnis höchstens „Moderate“ |
| Gebühr | – | 1.000 Robux einmalig **oder** 2 Monate am Stück Roblox Plus oder Premium |
| Prüfung durch Roblox | – | Prüfung für „Kids and Select“ |

Die 1.000 Robux kommen zurück, wenn das Spiel 60 Tage lang 25 sehr aktive Spieler hält und nicht gesperrt wird. [Quelle](https://create.roblox.com/docs/en-us/production/publishing/publish-experiences-and-places.md)

## Ab 16 öffnen: Stand und Ablauf

Im Dashboard nachgesehen am 28.12.2026. An dem Tag wurde nichts umgestellt. Am 29.12.2026 hat Jonas das Spiel ab 16 geöffnet.

| | Stand |
|---|---|
| Ausweis, 2FA, Fragebogen, Spielseite | laut Dashboard fertig |
| Altersstufe | „Minimal“, die Spielseite zeigt „Ab 16 Jahren“ |
| Veröffentlichte Version | 511 vom 27.12.2026, 16:03 Uhr |
| Gespeicherte Version | 524, sauber und mit dem Repo gleich. Spielskripte wie in 511 |
| Trailer | noch in Prüfung. Roblox meldet längere Wartezeiten, das hält den Start nicht auf |
| Für alle | fehlt nur noch: 100 sehr aktive Spieler, Stand 0 |

**1. Vorher am Handy (Jonas, etwa 15 Minuten).** Roblox-App öffnen, mit dem eigenen Konto „Furniture Factory Tycoon“ starten. Das prüft auch gleich einen echten Server.

- [ ] Spiel lädt in erträglicher Zeit, kein schwarzer Bildschirm
- [ ] Texte und Knöpfe sind lesbar, nichts verdeckt sich
- [ ] Laufen, Sägen und Aufladen klappen mit dem Daumen
- [ ] Quad fahren: lenkt gut, ruckelt nicht stark
- [ ] Beim Möbelhandel verkaufen, das Geld kommt an
- [ ] Musik und Geräusche sind nicht zu laut
- [ ] Spiel schließen, neu starten: Geld und Käufe sind noch da

**2. Öffnen (nur auf Auftrag von Jonas).** [Manage audience](https://create.roblox.com/dashboard/creations/experiences/10776116608/manage-audience) → „Release publicly on Roblox“ → „Continue“. Was danach kommt, ist nicht angesehen. Zeigt der Ablauf etwas anderes als ein Publikum ab 16 oder verlangt er Geld, abbrechen.

**3. Direkt danach.**

- [ ] Mit einem zweiten Konto ab 16 beitreten, das kein Tester ist
- [ ] Spielseite: Bilder, Text und Altersangabe ansehen
- [ ] Fehler im Creator Dashboard nach einer Stunde und am nächsten Tag ansehen

**Wenn etwas schiefgeht:** Auf derselben Seite über „Manage access“ wieder auf privat stellen. Wie das nach dem Öffnen genau aussieht, beschreibt Roblox nicht.

## Das kann nur Jonas

- [x] Ausweis-Check und Anmeldung in zwei Schritten, laut Dashboard am 27.12.2026 erledigt
- [x] Fragebogen abgesendet am 27.12.2026, [Antworten](F10-altersfragen.md)
- [x] Panel durchgesehen und eingestellt, [Liste](F10-panel.md)
- [x] Handy und Tablet in den Spieleinstellungen eingeschaltet (27.12.)
- [ ] Eine Runde auf einem echten Handy spielen, am besten einem schwachen Android
- [x] Gebühr für die Freigabe an alle entfällt, weil Roblox Plus aktiv ist. Laut Dashboard fehlen dafür noch 100 sehr aktive Spieler
- [x] Ab 16 veröffentlicht am 29.12.2026
- [ ] Für alle öffnen, sobald die Bedingungen erfüllt sind

## Das mache ich

| Muss vorher | Stand |
|---|---|
| Fahrzeuge hängen an wartenden Stadtautos fest | behoben, [Beleg](../evidence/F8.md) |
| Neuer Hof gespeichert und geprüft | fertig, [Beleg](../evidence/F8.md) |
| Beim ersten Veröffentlichen mit dem Shop alle laufenden Server beenden, denn alte Server können Spielstände mit Käufen nicht lesen | offen |
| Test mit mehr als zwei Spielern, der Server fasst sechs | vier bestanden am 28.12.2026, [Beleg](../evidence/QA02.md). Fünf und sechs brauchen echte Geräte |
| Ganzer Lauf ohne Testgeld | 41 von 44 Käufen in 64 Minuten gespielt, dann von Jonas beendet. Rest geschätzt, [Beleg](../evidence/QA03.md). Neustart ohne Testgeld offen |
| Speicherbereich für alle | entschieden am 28.12.2026: Tester behalten ihren Stand. Das öffentliche Spiel speichert weiter in `Friends1`, keine Änderung am Code nötig. Namen und Bereich des Speichers nie ändern |
| Icon und erstes Vorschaubild | fertig, zeigen noch die alten Fahrzeuge |
| 4 weitere Vorschaubilder, 1920 × 1080 und unter 3 MB | fertig, fünf neue hochgeladen, [Beleg](../evidence/F13.md#hochgeladen) |
| Name und Beschreibung in sieben Sprachen | fertig, [Texte](../../assets/marketing/STORE.md) stehen bei Roblox |

| Hilft beim Start | Warum |
|---|---|
| Fünf bis zehn echte Neulinge zuschauen | Roblox misst, wie viele in den ersten 60 und 180 Sekunden gehen |
| Kurzes Video aus dem Spiel | hochgeladen, Prüfung durch Roblox läuft, [Beleg](../evidence/F13.md#hochgeladen) |
| Robux-Shop nach [F9](F9-robux-shop.md) | für den ersten Test ab 16 nicht nötig |
| Kleine Werbung | erst wenn die Neulinge bleiben |

## Wie Roblox Spiele empfiehlt

Am meisten zählt: Klicken Leute auf das Bild, bleiben sie die ersten Minuten, kommen sie an anderen Tagen wieder, und wie lange spielen sie (höchstens 60 Minuten am Tag zählen). Danach: mit Freunden spielen und Ausgaben. **Ohne eigenes Vorschaubild wird ein Spiel gar nicht empfohlen.** Spieler aus Werbung und Suche zählen dafür nicht. [Quelle](https://create.roblox.com/docs/en-us/discovery.md)

## Reihenfolge

1. Hof sichern, Gehwege und die Höfe der anderen Plätze prüfen.
2. Neuen Stand für die eingeladenen Tester veröffentlichen, Handy testen.
3. Neulinge beobachten, Anfang verbessern.
4. Bilder, Name und Beschreibung fertig machen, Test mit sechs Spielern.
5. Ab 16 öffnen und Zahlen ansehen.
6. Shop bauen, dann für alle öffnen.

## Nicht geklärt

- Die genauen Regeln für „Kids and Select“ und für Freunde habe ich nicht gelesen.
- Eine Websuche fand kein Roblox-Spiel mit dem Namen „Furniture Factory Tycoon“. In Roblox selbst habe ich nicht gesucht.
- Mit Käufen und Einnahmen können Steuern und Regeln für Minderjährige dazukommen. Das vor dem Auszahlen klären.
- Weitere Regeln: [Altersfreigabe](https://create.roblox.com/docs/production/promotion/content-ratings.md), [Vorschaubilder](https://create.roblox.com/docs/en-us/production/publishing/thumbnails.md), [Werbung](https://create.roblox.com/docs/en-us/production/promotion/ads-manager.md).
