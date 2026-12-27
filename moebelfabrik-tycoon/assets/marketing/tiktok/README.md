# TikToks

Drei Hochkant-Videos, 1080 × 1920, 60 Bilder/s, Englisch. Die fertigen Dateien liegen nur lokal in `ausgabe/`. Noch nirgends hochgeladen.

| Datei | Länge | Idee |
|---|---|---|
| `in-this-town.mp4` | 28 s | Trend „In this town“: In dieser Stadt besitzt niemand einen Stuhl. Mit Sprecherin, „Huss“ und Musik |
| `in-this-town-ohne-musik.mp4` | 28 s | Dasselbe ohne Musik, um in TikTok einen Sound darunterzulegen |
| `one-saw.mp4` | 16 s | Von einer Säge zu vier Hallen, geschnitten auf die Trailer-Musik |
| `one-stool.mp4` | 14 s | Ein Kunde bestellt einen Hocker, geliefert wird mit dem Lkw |

## Posting-Texte

Das Spiel ist noch privat, darum „coming soon“ und kein Link.

- **in-this-town:** in this town nobody owns a chair 🪑 so i started a furniture factory. coming soon on Roblox #inthistown #husshusshuss #roblox #robloxtycoon #tycoon
- **one-saw:** started with 1 saw. it got out of hand 🪚🏭 Furniture Factory Tycoon, coming soon on Roblox #roblox #robloxtycoon #tycoon #robloxdev
- **one-stool:** customer ordered 1 stool. we take delivery seriously 🚛🪑 coming soon on Roblox #roblox #robloxtycoon #tycoon #robloxdev

## Gut zu wissen

- **Gespielte Szenen:** Dorfbewohner, Oma, Stuhlreihen und die Lieferung sind für die Kamera gestellt, mit Modellen aus dem Spiel. So kommt es im Spiel nicht vor. Hof, Hallen, Maschinen, Laden und Lkw sind das echte Spiel.
- **Musik:** eigene Stücke aus `assets/audio/music`. Der Originalton des Trends ist nicht enthalten, er gehört anderen.
- **Stimme:** Microsoft Zira aus Windows. „Huss“ ist dieselbe Stimme, tiefer gestellt, plus Rauschen.
- **Offen:** Anhören durch einen Menschen (Stimme, „Huss“, Mischung) und ein Blick in der TikTok-App, ob Knöpfe etwas verdecken.

## Neu bauen

1. Spieltest mit vollem Hof starten und auf Englisch stellen, siehe [Drehbuch des Trailers](../trailer/DREHBUCH.md). Den Bildbereich messen und in `region.json` auf 16:9 zuschneiden.
2. `fundus.luau` auf dem Server ausführen: Es legt Figuren und Möbel als Vorlagen ab.
3. `bash aufnehmen.sh 21 22 …` nimmt auf. Ab 21 sind es gestellte Szenen (`szene.luau`), bis 14 Kamerafahrten des Trailers mit eigenen Bahnen (`film.mjs`). Die Kamera ist um 90 Grad gerollt, der Schnitt dreht das Bild. So nutzt die Aufnahme die ganze Breite.
4. `bash stimme.sh` erzeugt die Sätze aus `stimme.json`.
5. `node cut.mjs` schneidet nach `videos.json`, `node pruefe.mjs` prüft die Dateien.

Nichts davon wird im Place gespeichert.
