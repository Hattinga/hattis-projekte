# Übergabe · Stand 27.12.2026 abends

**Sauber:** Place mit [F15](../evidence/F15.md) gespeichert, Testattribute entfernt, 91 Skripte im Place und im Repo gleich. F15 ist noch nicht veröffentlicht. Version 491 ist privat veröffentlicht, [Beleg](../evidence/F14.md), die alten Server sind beendet. Bilder, Texte und Trailer sind bei Roblox, [Beleg](../evidence/F13.md#hochgeladen).

## Release auf Roblox

Offen:

- Trailer: Roblox prüft ihn noch. Nachsehen unter Creator Dashboard, Place, Videos. Es gibt drei Uploads im Monat, einer ist verbraucht.
- Spielstart auf einem echten Server mit Version 491 testen, auch auf einem echten Handy.
- Handy und Tablet sind eingeschaltet. Genre steht auf Simulation, Tycoon.
- Den Shop zu den Testern bringen: F15 privat veröffentlichen und alle alten Server beenden. Danach macht Jonas einen Testkauf.
- Altersfragebogen: Roblox zeigt schon eine Einstufung, aber ohne Hinweis auf Käufe. Käufe auf Ja stellen und neu absenden, macht Jonas. [Antworten vorbereitet](../plan/F10-altersfragen.md). Meisterstücke sind kein Zufall mehr.
- Umzug in die Roblox-Gruppe Axoyard Studios: Logo, Text und Ablauf liegen [bereit](../../assets/marketing/axoyard/README.md). Die [Gruppe](https://www.roblox.com/communities/290017909/Axoyard-Studios) steht. Erst F15 veröffentlichen, dann das Spiel übertragen.
- **Nur mit eigenem Ja:** öffentlich schalten, nach `main` mergen.

## Offen an den Häusern

- Reparaturen aus F14: `patch.py` exportiert nur geänderte Meshes, `install.mjs` tauscht sie im Place.
- `trade/build.py` stürzt in Blender 5.2.3 beim Schreiben der Bibliothek ab, normales Speichern geht. `OP_Dealer.blend` enthält deshalb auch den Markt.
- `F1_FixesDealer.glb` hat noch die alten Händlerfenster, ein neuer Einbau würde F14 rückgängig machen.
- `F1_FixesWorld.glb` ist noch alt, das Manifest beschreibt schon den neuen Bau.
- Wird Market4 neu eingebaut, muss `DoubleSided` an `KDesk_F3B62F`, `KDesk_10B673`, `KTill_3855FA` und `KTill_10B673` wieder gesetzt werden, sonst sind die Wartepunkte von oben unsichtbar.

## Trailer neu aufnehmen

`.local/werkzeuge/env.sh` laden, dort zuerst `SID` auf die neue Studio-Sitzung setzen. Fenster mit `S/full1080.sh`, dann `D/full.sh desktop`, `S/ql.luau` (Client), `S/dressup.luau` und `S/guests.luau` (Server), `S/nogreen.luau` (Client), `messen`, danach `S/take.sh <Nr> <Sekunden>`.

## Werkzeuge

Sicherung in `.local/werkzeuge` (nicht im Repo). `D` ist die Studio-Brücke mit `daemon.mjs`, `c.mjs`, `pushall.mjs`, `play.sh`, `full.sh`, `clean.luau`. `S` sind die Trailer-Helfer. Die Skripte erwarten die Umgebungsvariablen `D`, `S`, `SID` (Studio-Sitzung) und `HWND` (Fensternummer, nach einem Neustart von Studio neu ermitteln).

1. `node $D/daemon.mjs` im Hintergrund starten, nur einmal.
2. `node $D/pushall.mjs` muss „matching 91 different“ ohne Namen dahinter melden.
3. Vor dem Speichern `clean.luau` im Edit-Modus, dann `node $D/c.mjs save_place '{}'`.
