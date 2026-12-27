# Übergabe · Stand 27.12.2026 nachts

Für den nächsten Start mit leerem Kontext. Wenn alles hier erledigt ist, Datei leeren.

**Sauber:** Studio steht im Bearbeiten-Modus, Place gespeichert (Version 485), Testattribute entfernt, 90 Skripte im Place und im Repo gleich. Nichts veröffentlicht, nichts zu Roblox hochgeladen.

## 1. Trailer fertig machen

Jonas zum ersten Schnitt: schwebende Köpfe weg, echte Freunde statt neutraler Figuren, alle Clips gleich scharf. „Aber sonst fucking episch“, also Schnitt, Musik und Reihenfolge lassen.

`ausgabe/trailer.mp4` ist noch der **alte** Schnitt mit den Köpfen.

- **Ursachen:** Die Köpfe waren aufgesetzte Helme, während das Aufnahmeskript die Körper versteckte. Unscharf war es, weil Studio die Grafikstufe selbst wechselte und das Bild nur 1452 × 764 groß war. Beides ist behoben.
- **Neu aufgenommen, 1920 × 1080, höchste Stufe:** Clips 1–8, 10, 12, 13, 14. In 5, 10 und 12 stehen im Hintergrund noch neutrale Figuren.
- **Fehlt:** Clip 9 (Quadfahrt, die Datei ist unbrauchbar) und Clip 11 (Sattelzug, noch in 1634 × 884).
- **Clip 9:** `stadt()` in `kamera.luau` meldet „kein freies Stück Straße“, obwohl Straßen im Bild leer sind. Zuerst dort nachsehen, `boden(p[1])` und `autos()` einzeln ausgeben. Ein Versuch von sieben hat geklappt.
- Danach: jeden Clip Bild für Bild ansehen, schneiden, Jonas schicken, F13 und [DREHBUCH](../../assets/marketing/trailer/DREHBUCH.md) nachziehen.

**So wird aufgenommen (Stand C, `full.sh desktop`):**
1. Fenster mit `S/full1080.sh` auf 2388 × 1348 bei −286/−196 setzen. Das Spielbild ist dann genau 1920 × 1080. Danach `messen`.
2. Grafikstufe im **Client** setzen, nach jedem Spielstart neu: `S/ql.luau`.
3. Etwa 30 s warten, bis alle 19 Mitarbeiter stehen. Dann `S/dressup.luau` und `S/guests.luau` im **Server**: Mitarbeiter und Kunden bekommen die Avatare von Freunden. `S/nogreen.luau` im Client blendet den grünen Wartepunkt aus.
4. Nach dem Schluss: Grafikstufe auf Automatic (`S/qauto.luau`), Fenster zurück auf 1920 × 1032 bei 0/20.

Die Freundesliste kam im Server mit Fehler 429, im Client ging sie (29 Freunde). Weggelassen sind Avatare mit fremden Marken oder Figuren: Nike, Off-White, Sanrio, Mike Glotzkowski. Jonas sagen, dass die Freunde im öffentlichen Video zu sehen sind.

## 2. Kirche und Häuser einbauen

Jonas: „Bei Kirche Fenster in Dach Clipping.“ Die Modelle sind repariert und mit einem Strahlentest geprüft, aber **noch nicht im Place**.

- `C:\Users\hatti\RobloxUploads\F9_Church.glb` (6 Teile) und `F9_Town.glb` (42 Teile), Upload ist freigegeben.
- Pfad, Größe und Mitte je Teil: [clipping_fix.json](../../assets/opus/houses/clipping_fix.json). Vorher `oldPosition` und `oldSize` mit dem Place vergleichen, dann `ApplyMesh`. Drehung, Farbe und Material behalten.
- Danach im Spiel ansehen, vor allem Kirche, Fabriken 2–6 und die Dachgauben.
- `F1_FixesWorld.glb` ist noch alt, das Manifest beschreibt schon den neuen Bau.
- Noch offen, nicht repariert: Balkongeländer vor Fenstern (Giebelhäuser 22, 42, 47, 61, 70, 81, 92), Schuppen vor der Terrassentür (Haus 83), Seitenfenster am Möbelhandel hinter dem Ausstellungsraum.

Schon im Place: Die Wartepunkte an Kasse und Ausgabe im Möbelmarkt waren von oben unsichtbar (umgedrehte Flächen). `DoubleSided` ist an `KDesk_F3B62F`, `KDesk_10B673`, `KTill_3855FA` und `KTill_10B673` in `ServerStorage.OP_Plot.Market4` gesetzt. Wird Market4 neu eingebaut, muss das wieder gesetzt oder `D()` in `market4/shop.py` korrigiert werden.

## 3. Release auf Roblox vorbereiten

Jonas: „Sobald du dann fertig bist mach alles auf Roblox und so, dass wir bald releasen können.“

- Thumbnails 1–5 (`assets/marketing/entwurf-*.png`) und den fertigen Trailer hochladen. Vorher nachsehen, ob das Video Robux kostet, und dann fragen.
- Titel, Beschreibung, Genre, Altersfragebogen und Geräte prüfen. Was sonst fehlt, steht in [F10](../plan/F10-veroeffentlichung.md).
- Aktuellen Stand privat veröffentlichen. Zuletzt veröffentlicht ist Version 389.
- **Nicht ohne sein klares Ja:** das Spiel öffentlich schalten, die Robux-Produkte anlegen („Produkte ja“ steht noch aus), nach `main` mergen.

## Werkzeuge

Sicherung in `.local/werkzeuge` (nicht im Repo). `D` ist die Studio-Brücke mit `daemon.mjs`, `c.mjs`, `pushall.mjs`, `play.sh`, `full.sh`, `clean.luau`. `S` sind die Trailer-Helfer. Die Skripte erwarten die Umgebungsvariablen `D`, `S`, `SID` (Studio-Sitzung) und `HWND` (Fensternummer, nach einem Neustart von Studio neu ermitteln). Einige Pfade darin zeigen noch auf die alten Temp-Ordner.

1. `node $D/daemon.mjs` im Hintergrund starten, nur einmal.
2. `node $D/pushall.mjs` muss „matching 90 different“ ohne Namen dahinter melden.
3. Vor dem Speichern `clean.luau` im Edit-Modus, dann `node $D/c.mjs save_place '{}'`.
