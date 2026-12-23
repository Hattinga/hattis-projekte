# MA-04T · Vom Bauplatz zur Möbelfabrik

Studio-Spieltest. Start mit 180, fünf Baukäufe über E, 110 verbleiben. Der Server lehnt Stufe 6 bei 110 mit INSUFFICIENT_FUNDS ab. STALE_STAGE bei Wiederholung einer alten Stufe bestätigt. Privater Speicherstand laut save_place Version 149, kein Publish.

16.12.2026 · Privater Test-Place 79033653140107. Ausgangsstand Version 147.

## Stand mit West02

16.12.2026 · [Blender-Paket und Studio-Ansichten](../../assets/workshop/ma04/west02/README.md). Der private Studio-Prototyp gehört dem ersten Spieler. Die wirtschaftliche Linie startet nach dem fünften Baukauf. Die Stufen nutzen dasselbe Profil und Guthaben wie die Produktion. Der Server prüft Eigentümer, Kaufabstand bis 12 Studs, aktuelle Stufe, die noch benötigten Pflichtkäufe und 60 Münzen Holzreserve.

| Stufe | Kauf | Münzen | Sichtbare Freischaltung |
|---|---|---:|---|
| 1 | Fundament | 10 | Floor_Slab |
| 2 | Säge | 20 | Saege |
| 3 | Montage | 20 | Montage |
| 4 | Finish | 10 | Finish |
| 5 | Packplatz | 10 | Packen, beide Lager, Quad und Anhänger |
| 6 | Tragwerk | 60 | Frame_Portal |
| 7 | Wände | 90 | Hall_Core und Hall_Glass |
| 8 | Dach | 120 | Roof_Shell |
| 9 | Marke und Einrichtung | 160 | Detail_Badge, Detail_Fittings und Beschriftung |

- **Geometrie.** `python tools/tests/ma04-workshop.py` prüft beide GLBs. Bei West02 keine Treffer im Tor, in der Zufahrt, im Beschriftungsfeld und im Maschinenbereich. Die 4,04 m breite Gegenprobe traf 76 Dreiecke. Größte Hüllendifferenz im Studio 0,004 mm.
- **Speichern.** Ein eigener Studio-Testbereich unter FactoryP0607_Test speicherte das Fundament. Nach Freigabe und neuem Server lagen Stufe 1, 170 Münzen und der nächste Baupunkt an der Säge vor. Der Kauf aus 38 Studs Entfernung blieb wirkungslos. Die Stufen 2–5 wurden bei doppelten Anfragen jeweils einmal verrechnet. Danach 110 Münzen. Für den eigentlichen Start ist ein frischer Bereich mit 180 Münzen konfiguriert.
- **Aufbau.** Mit 700 Münzen nur im Arbeitsspeicher des Testservers alle neun Käufe ausgelöst. Endstand 200. Fahrzeug erst ab Stufe 5 fahrbar, Wände ab 7 kollidierbar, Dach ab 8 sichtbar. In der Aufsicht blendet der Client das Dach aus und die Querbalken zu 85 % ab. Leere Stationen erhalten kurze Namen. Überlappende Anzeigen werden nach Tätigkeit und Entfernung priorisiert.
- **Grenzen.** Ein Besitzer je Studio-Sitzung, keine öffentliche Freigabe. Die zusätzlichen Werke und Lkw-Verladung im Firmenplan sind Entwürfe. Geräteprüfung und Art-Abnahme stehen aus. Die sichtbaren Platzhalter für Lager, Fahrzeug, Baupunkte und Landschaft sollen gemäß ART durch Blender-Assets ersetzt werden.
## Gesamtlauf mit West02

16.12.2026 · P10-05 plain mit der vollständigen Anlage bestanden. Für diese Probe erhielt der isolierte Play-Server einmalig 680 Münzen. Nach neun Käufen für 500 blieben die im Routenprotokoll vorgesehenen 180 Münzen. Der Ablauf kaufte Holz, stellte Hocker und Beistelltisch her, lieferte an Möbelhandel und Privatkunden und kaufte aus dem Erlös neues Holz. Nach den Verkäufen 252, nach dem Einkauf 172 Münzen. Zehn Kontrollpunkte, 25 Passproben und fünf Etappen über insgesamt 807 m in 212,03 s. Bei jeder Ankunft lagen alle zwölf Hüllenecken in der Zone. Keine Hinderniskontakte oder Räder abseits des Belags. Stufen und Produktion nutzten dieselbe Sitzung.

Privat gespeichert als TeamCreate-Version **155** mit WestTycoon aktiviert und ohne WestPractice oder P1005Mode. Der Teststand mit 680 Münzen existierte nur während Play. Abgleich aller acht in der Tabelle aufgeführten Skripte und Module mit Studio ohne Abweichung. Der Lauf mit Montagevorrichtung (jig) war am Vorgängermodell erfolgreich, für West02 wurde nur plain wiederholt.

## Studio-Zuordnung für die Wiederaufnahme

| Quelle | Ziel |
|---|---|
| [Start](../../tools/studio/west-tycoon.server.luau) | ServerScriptService.WestTycoon, aktiviert |
| [Bauanzeige](../../tools/studio/west-build.client.luau) | StarterPlayerScripts.WestBuild |
| [Firmenplan](../../tools/studio/west-company.client.luau) | StarterPlayerScripts.WestCompany |
| [Kamera](../../tools/studio/ma-04-roof.client.luau) | StarterPlayerScripts.MA04Roof |
| [Werkstatt](../../tools/studio/build-ma-04-west02.luau) | ServerStorage.ToolRun.MA04West02 |
| [Produktionsstart](../../tools/studio/start-p05-09-line-demo.luau) | ServerStorage.ToolRun.LineDemo |
| [Profil](../../src/server/Profiles.luau) und [HUD](../../src/server/Hud.luau) | ServerScriptService.Factory.Profiles und Factory.Hud |

Workspace.WestTycoon ist als boolesches Attribut gesetzt. ReplicatedStorage enthält das RemoteEvent WestBuildEvent und Inputs.WestBuild als deaktivierten InputContext ohne Sink mit InputAction Build vom Typ Bool und InputBinding Keyboard für E. ServerStorage.WestFacing und WestHud sind LocalScript-Vorlagen. Deren Quellen entsprechen den eingebetteten Zeichenfolgen aus LineDemo (facing.Source) und Hud (CLIENT). Das Spiel klont diese Vorlagen, weil es zur Laufzeit keinen Script-Quelltext schreiben darf.

WestPractice wird nur in der temporären Play-Sitzung für Tests ohne Speicherung gesetzt. Ohne dieses Attribut lädt der Studio-Start ein separates Profil. Bei einem Ladefehler wird kein leeres Profil über den Bestand geschrieben.
