# Ablauf für ein neues Roblox-Spiel

Entstanden aus dem [Furniture Factory Tycoon](../moebelfabrik-tycoon/README.md), Gründe im [Rückblick](RUECKBLICK.md).

**Drei Regeln stehen über allem:**

1. **Erst spielbar, dann schön.** Graue Blöcke, bis eine ganze Runde Spaß macht. Vorher kein Modell, kein Logo, kein Shop.
2. **Jonas spielt früh und oft.** Tests finden Fehler, aber nicht, ob etwas verständlich ist, sich gut fährt oder gut aussieht.
3. **Eine Phase ist fertig, wenn ihre Prüfung bestanden ist.** Fehlt sie, steht das offen in `STATUS.md`.

## Phasen

| | Phase | Ergebnis | Fertig, wenn | Jonas |
|---|---|---|---|---|
| 0 | Vorbereiten | Projekt angelegt, Place bei Roblox | `check` meldet alles gleich, Spielstand übersteht einen Neustart (ohne eigenen Place offen lassen und in `STATUS.md` eintragen) | erledigt seine Liste unten |
| 1 | Idee | `KONZEPT.md`, eine Seite | alle Felder ausgefüllt, nicht größer geworden | sagt ja oder ändert |
| 2 | Kern | eine ganze Runde aus grauen Blöcken | Runde klappt auf dem simulierten Handy, Zeit bis zur ersten Belohnung gemessen | **spielt, entscheidet: weiter, ändern oder verwerfen** |
| 3 | Rohbau | Karte in echter Größe, noch grau | alle Wege mit dem größten Fahrzeug oder der größten Figur abgelaufen, Platz für den Vollausbau steht | läuft oder fährt alles einmal ab |
| 4 | Stil | eine kleine Ecke komplett fertig, dazu HUD und ein Fenster | Bilder aus Spielerhöhe und vom Handy angesehen | **gibt den Stil frei** |
| 5 | Anfang | die ersten fünf Minuten fertig: Ziel, Pfeil, erste Belohnung | jemand, der das Spiel nicht kennt, kommt ohne Hilfe durch | sucht ein bis zwei Leute |
| 6 | Ausbau | Inhalte in kleinen Paketen | jedes Paket einzeln spielbar, geprüft und gespeichert | spielt nach jedem zweiten Paket |
| 7 | Prüfen | ganzes Spiel ohne Testgeld, zwei Spieler, echtes Handy | Liste in `docs/RELEASE.md`, Abschnitt Prüfen | spielt am Handy |
| 8 | Shop | Robux-Produkte | Kauf, Abbruch, doppelter Beleg und Neustart geprüft | bestimmt Preise, macht einen Testkauf |
| 9 | Seite und Release | Icon, Bilder, Texte, Fragebogen | Liste in `docs/RELEASE.md` | **gibt den Startschuss** |
| 10 | Danach | Zahlen und Fehler ansehen | nach einer Stunde, einem Tag und einer Woche nachgesehen | entscheidet, was als Nächstes kommt |

Fett sind die drei Stellen, an denen es ohne Jonas nicht weitergeht. Sonst selbst entscheiden, in einem Satz begründen, weitermachen.

## Phase 0: Vorbereiten

**Das macht Jonas, am besten gleich am Anfang.** Fehlt etwas davon, trotzdem mit Phase 1 und 2 anfangen, das geht ohne Roblox-Place.

- [ ] Leeren Place unter der **Studio-Gruppe** speichern (Studio: Datei, In Roblox speichern, Ersteller = Gruppe). Ein späterer Umzug schließt alle Server und hat Wartezeiten.
- [ ] Creator Dashboard, Spieleinstellungen: Studio-Zugriff auf API-Dienste einschalten. Ohne ihn speichert Studio nichts.
- [ ] Creator Dashboard, Place: Spieler pro Server nach `KONZEPT.md` einstellen.
- [ ] Studio, Assistant, Einstellungen: MCP-Server einschalten.
- [ ] Ausweis- oder Alterscheck und Anmeldung in zwei Schritten, falls noch nicht erledigt.

**Das macht der Agent:**

```bash
node neu.mjs <Zielordner> "<Name>"   # Vorlage kopieren
cd <Zielordner>
node tools/test.mjs                  # muss ALL GOOD melden
node tools/studio.mjs open           # Studio mit dem leeren Place des Ordners starten
node tools/studio.mjs push           # Skripte in Studio einspielen
node tools/studio.mjs play           # stumm auf dem simulierten Handy starten
```

Ohne eigenen Place bei Roblox bleibt `placeId` auf 0: Das Spiel läuft, Spielstände bleiben nur im Speicher. Sobald der Place bei Roblox liegt, `placeId` und `universeId` in `spiel.json` eintragen.

## So läuft ein Paket

1. In `STATUS.md` steht in einem Satz, was danach anders ist und wie man es prüft.
2. Code schreiben, `test.mjs`, `push`, `play`. Normalfall **und** Fehlerfälle: abbrechen, mitten drin gehen, zweimal drücken, zu wenig Geld, zweiter Spieler.
3. Bild vom simulierten Handy ansehen (`shot`, bei Schildern zusätzlich `shot --fenster`), nicht nur Messwerte. Knöpfe mit `click` drücken, Textlängen mit `texts` prüfen.
4. `stop`, `save`. `STATUS.md` aktualisieren, bei einem Repo committen.
5. Wünsche von Jonas mitten in der Arbeit **sofort** in `STATUS.md` schreiben, auch wenn sie erst später drankommen.

Mehrere Agenten nur für Teile, die nichts gemeinsam haben, etwa Modelle und Code. Pro Datei und für Studio gibt es immer genau einen Schreiber. Wer gebaut hat, prüft nicht allein: Vor Phase 7 schaut ein frischer Agent darüber.

## Feste Regeln

- **Veröffentlichen, öffentlich schalten und Geld ausgeben nur auf Auftrag von Jonas.** Speichern ist erlaubt.
- **Spielstände sind heilig.** Alte Stände müssen immer laden. `saveName` und `saveScope` nach dem ersten echten Spieler nie ändern.
- **Der Server entscheidet.** Kein Betrag, Preis oder Kauf kommt ungeprüft vom Spieler.
- **Texte in allen sieben Sprachen**, nur in `Text.luau`. Keine Schrift in Modellen.
- **Zielgerät ist ein schwaches Android-Handy** (Galaxy A06). Knöpfe mindestens 44 Pixel hoch.
- **Oberfläche sieht nach Roblox aus:** kräftige Farben, dicke Ränder, große Schrift. Kein Apple-Look.
- **Nichts, was nach KI-Bild aussieht:** Bilder aus dem echten Spiel rendern, Logos als Vektor zeichnen. Keine fremden Marken.
- **Robux fair:** keine Glückskisten, kein Fenster, das von selbst aufgeht, nichts im Tutorial, kein Kauf über Bodenplatten.
- **Wenig Doku:** `KONZEPT.md`, `STATUS.md` und Bilder. Kein eigenes Dokument je Paket.

## Wenn etwas hängt

Zuerst in die [Fallenliste](FALLEN.md) schauen. Neue Fallen dort eintragen, wenn sie auch das nächste Spiel treffen können.
