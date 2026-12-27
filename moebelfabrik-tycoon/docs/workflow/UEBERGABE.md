# Übergabe · Stand 27.12.2026 mittags

**Sauber:** Place gespeichert (Version 487), Testattribute entfernt, 90 Skripte im Place und im Repo gleich. Version 487 ist privat veröffentlicht, die alten Server sind beendet. Bilder, Texte und Trailer sind bei Roblox, [Beleg](../evidence/F13.md#hochgeladen).

## Release auf Roblox

Offen:

- Trailer: Roblox prüft ihn noch. Nachsehen unter Creator Dashboard, Place, Videos. Es gibt drei Uploads im Monat, einer ist verbraucht.
- Spielstart auf einem echten Server mit Version 487 testen.
- Handy und Tablet einschalten, beide sind noch aus. Genre steht auf Simulation, Tycoon.
- Altersfragebogen absenden, macht Jonas. [Antworten vorbereitet](../plan/F10-altersfragen.md). Vor dem Robux-Shop den Zufall bei Meisterstücken klären.
- **Nur mit eigenem Ja:** öffentlich schalten, Robux-Produkte anlegen, nach `main` mergen.

## Offen an den Häusern

- Balkongeländer vor Fenstern (Giebelhäuser 22, 42, 47, 61, 70, 81, 92), Schuppen vor der Terrassentür (Haus 83), Seitenfenster am Möbelhandel hinter dem Ausstellungsraum.
- `F1_FixesWorld.glb` ist noch alt, das Manifest beschreibt schon den neuen Bau.
- Wird Market4 neu eingebaut, muss `DoubleSided` an `KDesk_F3B62F`, `KDesk_10B673`, `KTill_3855FA` und `KTill_10B673` wieder gesetzt werden, sonst sind die Wartepunkte von oben unsichtbar.

## Trailer neu aufnehmen

`.local/werkzeuge/env.sh` laden, dort zuerst `SID` auf die neue Studio-Sitzung setzen. Fenster mit `S/full1080.sh`, dann `D/full.sh desktop`, `S/ql.luau` (Client), `S/dressup.luau` und `S/guests.luau` (Server), `S/nogreen.luau` (Client), `messen`, danach `S/take.sh <Nr> <Sekunden>`.

## Werkzeuge

Sicherung in `.local/werkzeuge` (nicht im Repo). `D` ist die Studio-Brücke mit `daemon.mjs`, `c.mjs`, `pushall.mjs`, `play.sh`, `full.sh`, `clean.luau`. `S` sind die Trailer-Helfer. Die Skripte erwarten die Umgebungsvariablen `D`, `S`, `SID` (Studio-Sitzung) und `HWND` (Fensternummer, nach einem Neustart von Studio neu ermitteln).

1. `node $D/daemon.mjs` im Hintergrund starten, nur einmal.
2. `node $D/pushall.mjs` muss „matching 90 different“ ohne Namen dahinter melden.
3. Vor dem Speichern `clean.luau` im Edit-Modus, dann `node $D/c.mjs save_place '{}'`.
