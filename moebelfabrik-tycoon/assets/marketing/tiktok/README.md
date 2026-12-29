# TikToks

Vier Hochkant-Videos, 1080 × 1920, 60 Bilder/s, Englisch. Die fertigen Dateien liegen nur lokal in `ausgabe/`. `one-saw` und `out-now` sind auf TikTok, die anderen beiden warten auf neue Stimmen (siehe Lizenz).

| Datei | Länge | Idee |
|---|---|---|
| `in-this-town.mp4` | 22 s | Trend „In this town“: In dieser Stadt besitzt niemand einen Stuhl. Mit Sprecher, „Huss“ und Musik |
| `in-this-town-ohne-musik.mp4` | 22 s | Dasselbe ohne Musik, um in TikTok einen Sound darunterzulegen |
| `one-saw.mp4` | 16 s | Von einer Säge zu vier Hallen, geschnitten auf die Trailer-Musik |
| `out-now.mp4` | 16 s | Start-Video: Das Spiel ist da, von der ersten Säge bis zu Omas Stuhl. Ohne Stimmen |
| `one-stool.mp4` | 14 s | Ein Kunde bestellt einen Hocker, geliefert wird mit dem Lkw |

## Posting-Texte

Das Spiel ist seit dem 29.12.2026 öffentlich, ab 16 Jahren. In den Texten ohne Beitrag „coming soon“ vor dem Posten durch „out now“ ersetzen, auch im Video selbst.

- **in-this-town:** in this town nobody owns a chair 🪑 so i started a furniture factory. coming soon on Roblox #inthistown #husshusshuss #roblox #robloxtycoon #tycoon
- **one-saw:** started with 1 saw. it got out of hand 🪚🏭 Furniture Factory Tycoon, coming soon on Roblox #roblox #robloxtycoongame #tycoons #robloxdev ([gepostet am 28.12.2026](https://www.tiktok.com/@axoyardstudios/video/7724382291148967190), als eigene Werbung gekennzeichnet)
- **out-now:** my roblox game is finally out 🪑🚛 search Furniture Factory Tycoon on Roblox (16+ for now) #roblox #robloxtycoongame #tycoons #robloxdev ([gepostet am 29.12.2026](https://www.tiktok.com/@axoyardstudios/video/7724770538748464406), als eigene Werbung gekennzeichnet)
- **one-stool:** customer ordered 1 stool. we take delivery seriously 🚛🪑 coming soon on Roblox #roblox #robloxtycoon #tycoon #robloxdev

## Gut zu wissen

- **Gespielte Szenen:** Dorfbewohner, Oma, Stuhlreihen und die Lieferung sind für die Kamera gestellt, mit Modellen aus dem Spiel. So kommt es im Spiel nicht vor. Hof, Hallen, Maschinen, Laden und Lkw sind das echte Spiel.
- **Musik:** eigene Stücke aus `assets/audio/music`. Der Originalton des Trends ist nicht enthalten, er gehört anderen.
- **Stimme:** ElevenLabs, „Adam“ erzählt, „Huss“ kommt von „Little Dude II“ (Auswahl von Jonas, oben in `cut.mjs`). Danach 1,35-fach beschleunigt, die Tonhöhe steigt mit („Huss“ 1,5-fach). So bauen Nachahmer den Trend nach; welche Stimme das Original nutzt, ist nicht bestätigt.
- **Lizenz:** Die Aufnahmen stammen aus dem Gratis-Tarif. Der erlaubt keine kommerzielle Nutzung. Vor dem Posten einen bezahlten Tarif abschließen und die Sätze neu erzeugen.
- **Offen:** Anhören durch einen Menschen (Stimme, „Huss“, Mischung) und ein Blick in der TikTok-App, ob Knöpfe etwas verdecken.

## Neu bauen

1. Spieltest mit vollem Hof starten und auf Englisch stellen, siehe [Drehbuch des Trailers](../trailer/DREHBUCH.md). Den Bildbereich messen und in `region.json` auf 16:9 zuschneiden.
2. `fundus.luau` auf dem Server ausführen: Es legt Figuren und Möbel als Vorlagen ab.
3. `bash aufnehmen.sh 21 22 …` nimmt auf. Ab 21 sind es gestellte Szenen (`szene.luau`), bis 14 Kamerafahrten des Trailers mit eigenen Bahnen (`film.mjs`). Die Kamera ist um 90 Grad gerollt, der Schnitt dreht das Bild. So nutzt die Aufnahme die ganze Breite.
4. Bei ElevenLabs erzeugen und mit `zerlege.mjs` nach `ton/<stimme>/roh` trennen, dann `bash stimme.sh`:
   - Sätze, Modell Multilingual v2, dazwischen je `<break time="1.5s" />`: In this town, nobody owns a chair. / They eat standing. / They sleep standing. / Grandma has been standing since nineteen seventy four. / So I bought one saw. / Now, everyone has a chair. / Except me. / One stool, please. / It wobbles. Namen: `a1` bis `a7`, `c1`, `c2`.
   - „Huss“, Modell v4: `[very fast, short clipped breaths, out of breath] huss huss huss!`, viermal. Namen: `huss1` bis `huss4`, trennen mit `LUECKE=.14 SCHWELLE=900`.
5. `node cut.mjs` schneidet nach `videos.json`, `node pruefe.mjs` prüft die Dateien.

Nichts davon wird im Place gespeichert.
