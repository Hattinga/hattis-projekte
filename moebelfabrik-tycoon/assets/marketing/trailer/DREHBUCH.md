# Drehbuch: Trailer, 30 Sekunden

Aus einem leeren Bauplatz mit einer Säge wird ein großer Hof. Alles ist im Spiel aufgenommen, ohne Stimme und ohne Werbesprüche. Schläge der Musik: 4, 10, 16, 22 und 27 s. Die Zeiten stehen in `shots.json`, die Kamerawege oben in `kamera.luau`.

**Stand A:** neuer Spielstand mit Säge und Quad, noch keine Halle. **Stand C:** voller Hof.

| Nr. | Zeit | Was man sieht | Kamera | Stand | Text |
|---|---|---|---|---|---|
| 1 | 0–4 | Leerer Bauplatz, die Figur steht davor, hinten die Stadt | Kran: vom Boden langsam hoch | A | |
| 2 | 4–6 | Das Sägeblatt schneidet Holz | sehr nah, zoomt heran | A, 1 Holz | ONE SAW |
| 3 | 6–7,5 | Die Figur an der Säge | kleiner Bogen von vorn | A, 1 Holz | |
| 4 | 7,5–10 | Erster Verkauf am Möbelhandel, mit der echten Anzeige | normale Spielkamera, leichter Zoom | A, Ware auf dem Quad, Quad in der Bucht | |
| 5 | 10–13 | Halle 1 fällt Teil für Teil an ihren Platz, alle 0,5 s | fährt seitlich und steigt | C | |
| 6 | 13–16 | Fünf Maschinen erscheinen, alle 0,5 s eine | fährt durch die Halle | C | |
| 7 | 16–17 | Mitarbeiter an den Werkbänken | fährt an ihnen entlang | C | SIX PRODUCTION LINES |
| 8 | 17–18 | Fließband in Halle 3 | fährt am Band entlang | C | |
| 9 | 18–19,5 | Quad auf der Straße | tief daneben, überholt | C | |
| 10 | 19,5–20,5 | Lkw auf der Hofstraße | seitlich daneben, eilt voraus und schaut zurück | C | |
| 11 | 20,5–22 | Sattelzug kommt aus dem Tor | steht tief, dreht mit, wird weit | C | |
| 12 | 22–24,5 | Markt, Lager, Halle 4, 3 und 2 fallen im Takt herein | hoch von Südosten | C | |
| 13 | 24,5–25,5 | Kunden im Möbelmarkt | langsam hinein | C | |
| 14 | 25,5–30 | Der ganze Hof, ab 27 s mit dem Namen | fliegt zurück und hoch | C | FURNITURE FACTORY TYCOON |

Übergänge: weißer Blitz auf 4, 10, 16 und 22 s, Wischer vor 6, 9 und 14, sonst harte Schnitte. Schwarze Balken oben und unten, außer in Nr. 4.

## Gut zu wissen

- **Kein Morgenlicht:** Im Spiel ist es immer 16:06 Uhr. `licht=morgen` oder `licht=gold` ändert es nur auf diesem Gerät. Ohne ist es ehrlicher, Roblox will das Spiel so sehen, wie es ist.
- **Bauen im Takt (5, 6, 12):** Der Hof ist schon fertig. Die Teile werden nur auf diesem Gerät kurz entfernt und fallen mit der Bewegung aus dem Spiel wieder herein.
- **Mitarbeiter:** Im Spiel tragen sie die Avatare echter Freunde. So bleiben sie auch im Video. `neutral=1` zieht ihnen neutrale Kleidung und einen Helm an.
- **Töne:** Motor, Kauf, Verkauf und ein Schleifton für die Säge kommen aus `OP_Sounds.wav`. Der echte Sägeton kommt aus der Roblox-Bibliothek und liegt nicht als Datei vor. Die Aufnahme selbst ist stumm.

## Spielstände herstellen

**Zuerst Stand A**
1. `play.sh desktop en TRAILER` startet einen neuen Spielstand.
2. `node snippet.mjs englisch` schicken. Danach läuft der Startflug des Spiels, sein Ende abwarten.
3. Nr. 1 aufnehmen, bevor etwas gebaut ist.
4. Säge aufstellen und Holz holen, wie das Spiel es zeigt. Nr. 2 und Nr. 3 brauchen je ein Holz. Dazwischen den Bausatz aus der Ablage der Säge nehmen, sonst sägt sie nicht weiter.
5. Für Nr. 4 Ware aufs Quad laden, in eine freie Bucht am Möbelhandel fahren und aussteigen. Der Händler kauft schon den gesägten Bausatz, ein fertiger Hocker sieht besser aus. Jeder neue Versuch braucht neue Ware.
6. Vor Nr. 4 nachsehen: Die Anzeige muss Englisch sein.

**Dann Stand C**
1. `full.sh desktop` startet den vollen Hof, aber auf Deutsch.
2. `node snippet.mjs englisch` schicken, damit auch Schilder im Bild Englisch sind.
3. Warten, bis Mitarbeiter und Bänder arbeiten.

Beide Skripte liegen in `.local/f7-tools`. Danach dort wie immer mit `clean.luau` die Testattribute entfernen.

## Aufnehmen

Alles in diesem Ordner ausführen. „Schicken“ heißt: Ausgabe von `snippet.mjs` im Spieltest im **Client** ausführen.

1. Spieltest am Desktop starten, Leisten in Studio schließen, das Bild so groß wie möglich ziehen. Studio danach nicht verschieben und nicht minimieren.
2. `node snippet.mjs messen` schicken, innerhalb von 6 s `bash record.sh messen`.
3. `node snippet.mjs pruefen stand=A` (oder `stand=C`) schicken. Die Antwort nennt, was fehlt.
4. In Stand C zuerst Nr. 14, dann 5 und 10 zur Probe. Sie zeigen, ob Bildrate, Einbauen und Fahren klappen. Ablauf: `bash record.sh 14 20` im Hintergrund starten, dann `node snippet.mjs 14` schicken.
5. `node snippet.mjs status` schicken, bis `fertig` kommt. Dort stehen auch die Bilder pro Sekunde.
6. Die anderen genauso: 15 s Aufnahme, bei Nr. 2 und 3 25 s, bei Nr. 9 bis 11 45 s.
7. Ruckelt es: `node snippet.mjs 14 zeitlupe=2`, doppelt so lange aufnehmen und beim Schneiden `zeitlupe=14:2` angeben. Geht nicht bei 2, 3, 4, 9, 10 und 11.
8. `node cut.mjs musik=<Datei>` schneidet nach `ausgabe/trailer.mp4`. Optional `logo=<PNG>` und `versatz=5:-3` (Clip 5 drei Bilder früher).

Abbrechen: `node snippet.mjs stopp` schicken. `node pruefe.mjs` rechnet nach, ob eine Kamera in einer Wand steckt.
