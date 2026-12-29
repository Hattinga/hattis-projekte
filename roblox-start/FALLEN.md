# Bekannte Fallen

## Studio und Werkzeuge

| Zeichen | Ursache und Lösung |
|---|---|
| Schwarzes oder gar kein Bild | Studio-Fenster ist minimiert. Erst wiederherstellen |
| Test prüft alten Code | Studio hatte die Änderung nicht übernommen. `play` und `save` vergleichen deshalb vorher die Prüfsummen |
| Modul verhält sich in „Edit“ wie vorher | `require` merkt sich den alten Stand. Eine frische Kopie des Moduls laden |
| `run Server` sieht die Sitzungen des Spiels nicht | `execute_luau` hat eigene Kopien aller Module. Über Attribute und die Spielwelt prüfen |
| Mausklick meldet „Success“ und trifft daneben | Am simulierten Handy fehlt die Breite der Notch, auch mit `instance_path`. `studio.mjs click` rechnet sie ein und prüft den Treffer |
| Schild fehlt im Bild von `shot` | `AlwaysOnTop`, die Roblox-Leiste und die Notch sind dort nie zu sehen. `shot --fenster` nimmt das ganze Fenster auf |
| Schrift wirkt passend, ist aber winzig | Bei `TextScaled` ist `TextFits` immer wahr. Größe mit `TextService:GetTextSize` messen |
| Taste an einem `ProximityPrompt` tut nichts | Er ist außerhalb des Bildes. Knöpfe im HUD über den Server laufen lassen |
| Im Protokoll steht „Publish succeeded“ nach dem Speichern | Normal. Nur `publishType=1` ist eine echte Veröffentlichung |
| Skripte über einen lokalen Webserver laden geht nicht | Roblox sperrt private Adressen. `push` benutzen |
| Mehrere Testspieler | Je Fenster gut 2 GB Arbeitsspeicher. Vier gingen am PC, mehr braucht echte Geräte |
| `play` hängt nach einem Zeitlimit | In Studio von Hand stoppen, dann neu starten |
| Speichern bei Roblox schlägt im Schulnetz fehl | Zu Hause erneut versuchen |
| „User is not authorized“ beim Einfügen von Modellen | Der Place war noch nie bei Roblox gespeichert |

## Spielstände und Käufe

| Zeichen | Ursache und Lösung |
|---|---|
| Alte Spieler fliegen raus, neue nicht | Nach jeder Änderung an `Profile.luau` die alte Form in `tools/tests/save.luau` eintragen, dann in Studio `workspace` das Attribut `TestSave` mit `{"version":1,"data":{…}}` geben, starten und 40 Sekunden still stehen |
| Alle Stände weg | `saveName` oder `saveScope` geändert. Zurückstellen |
| Alte Server können neue Stände nicht lesen | Nach einer neuen Version des Formats alle laufenden Server beenden |
| Kauf bezahlt, Ware fehlt | Beleg erst bestätigen, wenn der Stand sicher gespeichert ist. Macht `Receipts.luau` |

## Modelle

| Zeichen | Ursache und Lösung |
|---|---|
| Datei ist leer oder Teile fehlen | Ausgeblendete Sammlungen werden nicht exportiert. Jeden Export mit `modell-check.py` zurücklesen |
| Löcher, durch die man hindurchsieht | Flächen sind umgedreht, Roblox zeigt Rückseiten nicht |
| Flackern | Zwei Flächen liegen genau aufeinander |
| Nur ein Rad zu sehen | Alle Räder wurden mit demselben Mittelpunkt exportiert |
| Breite Modelle sind abgeschnitten | Teile über 2048 Studs werden gekürzt. Vorher zerlegen |
| Räder klettern auf Kanten | Stoßstange schmaler oder höher als die Reifen. Kollision vorne breiter und tiefer |
| Ferne Dinge fehlen am schwachen Handy | Niedrigste Grafik zeigt nur etwa 500 Studs |

## Arbeitsweise

- Vor dem Zurücksetzen oder Löschen einer Datei nachsehen, was darin steht. Zwei Bilder gingen so verloren.
- Schlüssel, Anmeldungen und Programme am Anfang erfragen, nicht mit Platzhaltern vorarbeiten.
- Stimmen aus kostenlosen KI-Diensten dürfen oft nicht in Werbung. Lizenz vorher lesen.
- TikTok nimmt automatisches Folgen zurück. Das macht Jonas am Handy.
