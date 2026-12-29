# Prüfen und Release

Die Regeln von Roblox ändern sich. Angaben hier sind vom 27. und 28.12.2026, vor dem Release die verlinkten Seiten neu lesen.

## Prüfen (Phase 7)

- [ ] `node tools/test.mjs` und `node tools/studio.mjs check` ohne Fehler
- [ ] Ganzes Spiel ohne Testgeld gespielt, Zeit bis zu jedem großen Kauf notiert
- [ ] Zwei Spieler gleichzeitig: beitreten, handeln, einer geht mitten drin
- [ ] Alter Spielstand lädt, 40 Sekunden still stehen, verlassen, wieder da
- [ ] Gehen während Ladebildschirm, Kauf und Fahrt: nichts verloren, nichts doppelt
- [ ] Frischer Agent hat das ganze Spiel durchgesehen
- [ ] **Echtes schwaches Handy (Jonas):** lädt, lesbar, Daumen trifft alles, ruckelt nicht stark, Geld nach Neustart noch da
- [ ] Zwei bis fünf Leute, die das Spiel nicht kennen, beim Anfang beobachtet

## Shop (Phase 8)

- [ ] Produkte im Creator Dashboard, Nummern in `Products.luau`, Wirkung in `Main.server.luau`
- [ ] Preise kommen live von Roblox, Texte in sieben Sprachen
- [ ] Kauf, Abbruch, doppelter Beleg, Verlassen direkt nach dem Kauf
- [ ] Ein echter Testkauf von Jonas

## Seite (Phase 9)

- [ ] Icon und fünf Vorschaubilder 1920 × 1080, unter 3 MB, aus dem echten Spiel. Ohne eigenes Vorschaubild empfiehlt Roblox ein Spiel nicht. [Regeln](https://create.roblox.com/docs/en-us/production/publishing/thumbnails.md)
- [ ] Name und Beschreibung in sieben Sprachen, Name in Roblox gesucht
- [ ] Trailer früh hochladen, die Prüfung dauert
- [ ] Geräte: Computer, Handy, Tablet. Konsole nur, wenn getestet
- [ ] Fragebogen zum Inhalt, Käufe und Chat ehrlich mit Ja. [Anleitung](https://create.roblox.com/docs/production/promotion/content-ratings.md)

## Öffnen, nur auf Auftrag von Jonas

1. Privat veröffentlichen, alte Server beenden, auf einem echten Server spielen.
2. Zuerst **ab 16** öffnen. Braucht Alterscheck und ein Konto ohne Verstöße.
3. Später **für alle**. Braucht zusätzlich Anmeldung in zwei Schritten, den ganzen Fragebogen, Gebühr oder Abo und eine Prüfung durch Roblox. [Bedingungen](https://create.roblox.com/docs/en-us/production/publishing/publish-experiences-and-places.md)
4. Geht etwas schief: auf derselben Seite wieder auf privat stellen.

## Danach (Phase 10)

- [ ] Nach einer Stunde, einem Tag, einer Woche: Fehler im Dashboard, Abbrüche in den ersten Minuten (Funnel), wie viele wiederkommen
- [ ] Video zum Start, als eigene Werbung gekennzeichnet
- [ ] Neue Fallen in `FALLEN.md` von `roblox-start` eintragen
