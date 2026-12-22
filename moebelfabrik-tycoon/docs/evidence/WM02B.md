# WM-02B · Baukäufe am 21.12.2026

Privater Studio-Place 79033653140107. Ausgangsversion 169, alter Bausatz in ServerStorage erhalten. Studio bestätigte das Speichern. Keine Veröffentlichung des Spiels. [Ausbauplan](../plan/TYCOON.md) · [Blender-Manifest](../../assets/wm02/buttons/manifest.json)

- Roblox-Modell 75400528401758, 55 von 55 Meshes zugeordnet. Größter Maß- oder Positionsfehler nach Kalibrierung unter 0,003 mm. Sechs Meshes bilden einen Button, 49 die kaufbaren Gruppen.
- [Profiltest](../../tools/studio/wm02-test-economy.luau) mit 132 Aktionen, darunter gesperrte Käufe, fremder Besitzer, Doppelkäufe und Geldreserve. Nach acht simulierten Warenzyklen und 21 Käufen blieben 77 $. Reiner Logiktest ohne Fahrzeugbewegung.
- Studio mit 100 $ auf Hof West gestartet. Startpaket gratis, Fundament und zwei Wände ergaben 65 $. Die Rückwand für 12 $ wurde wegen der Holzreserve abgelehnt. Nach dem Speichern Start und Fundament mit regulärem Guthaben erneut geprüft.
- Für den vollständigen Durchlauf temporär 500 $ in einer Testsitzung. Nur der Avatar wurde zu den Buttons versetzt. Alle Käufe über E, 21/21, Rest 277 $. Keine Buttons übrig. [Zwölf Kollisionsproben](../../tools/studio/wm02-test-hall.luau) bestanden. Quad verankert und Sitz leer.
- Das Tor ist fest geöffnet. Automatisches Öffnen, Mehrspieler, Touch-Bedienung und dauerhafte Speicherung über Serverneustarts sind noch ungeprüft oder offen. Keine Fahrtests.

![Einstieg](WM02-BEntry.jpg)
![Nach dem Fundament](WM02-BButtons.jpg)
![Alle Baukäufe im Test mit erhöhtem Guthaben](WM02-BComplete.jpg)
![Tor und Beleuchtung](WM02-BGate.jpg)
