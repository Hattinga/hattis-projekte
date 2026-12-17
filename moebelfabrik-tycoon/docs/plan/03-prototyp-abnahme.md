# Prototyp und Abnahme

## P10 · Zweites Rezept und Management

**Abhängigkeit** P09 ist abgenommen.

- [x] **P10-01** Lege den Beistelltisch als zweites Rezept mit eigener Materialmenge, erkennbarem Werkstück und abweichendem Montagebedarf fest. Nutze vorhandene Stationen und prüfe die passende Transportgröße. ([Vertrag](../design/TABLE.md), [Beleg](../evidence/P10.md#p10-01--beistelltisch-als-zweites-rezept))
- [x] **P10-02** Gib der Linie eine Rezeptwahl und mache ihre Wirkung auf den nächsten Produktionszyklus sichtbar. Prüfe einen Wechsel bei begonnener Bearbeitung und behalte die Werkstücke des alten Rezepts eindeutig zugeordnet. ([Regeln](../design/PRODUCTION.md#rezeptwechsel-ohne-umdeuten-alter-ware), [Beleg](../evidence/P10.md#p10-02--rezeptwahl-der-linie))
- [x] **P10-03** Zeige Rohstoff- und Fertigwarenbestand, Fahrzeugladung, freie Plätze und aktuelle Engpässe. Ergänze für Kauf, Rezeptwahl und Verkauf klare Bestätigungen sowie bedienbare Touch-Aktionen. ([Regeln](../design/PRODUCTION.md#betriebsübersicht-bestätigungen-und-touch-bedienung-p10-03), [Beleg](../evidence/P10.md#p10-03--betriebsübersicht-bestätigungen-und-touch-tasten))
- [x] **P10-04** Ergänze eine mit Spielgeld erwerbbare Ausrüstung mit sichtbarer Wirkung, etwa eine größere Montagekapazität. Zeige Preis und Nutzen vor dem Kauf und prüfe den Materialnachschub nach einer zu hohen Ausgabe. ([Regeln](../design/PRODUCTION.md#ausrüstung-p10-04), [Beleg](../evidence/P10.md#p10-04--erwerbbare-ausrüstung-montagevorrichtung))
- [x] **P10-05** Mache die Entscheidung zwischen Hocker und Tisch überprüfbar. Vergleiche Materialbedarf, Belegung der Montage, Platz im Lager oder Fahrzeug und den Händlererlös. Spiele beide Rezepte über die bestehende Fahrzeugroute bis zur Abrechnung. ([Regeln](../design/PRODUCTION.md#rezeptvergleich-p10-05), [Beleg](../evidence/P10.md#p10-05--rezeptvergleich-über-die-fahrzeugroute))
- [ ] **P10-06** Gib fünf neuen Testpersonen nach dem Band-Upgrade fünf Minuten zur freien Nutzung. Mindestens drei setzen selbst eine sinnvolle Entscheidung zu Rezept, Nachschub, Lager, Kapazität oder Verkaufszeitpunkt um. Halte fest, welche Informationen sie genutzt haben und welche Hürden auftraten.

**Abnahme und Nachweis** Beide Rezepte liefern die festgelegten Bestände und belegen die Montage unterschiedlich lange. Ein Kauf verändert die gewählte Kapazität. Sichere zwei Ablaufprotokolle, den Soll-Ist-Abgleich der Bestände und die Beobachtungen aus der freien Testphase. Die Schwelle von drei aus fünf ist ein internes Kriterium zur Prüfung des Entwurfs. Details stehen in der [Wirtschaft](../design/ECONOMY.md) und in der [Testübersicht](../qa/TESTS.md).

[P10-Prüfbelege](../evidence/P10.md)

## MA · Map- und Asset-Ausbau (vorgezogen am 2. Dezember 2026)

**Auftrag** Jonas, 2.12.: nach P10-05 einen Sprung machen und die Map mit guten Assets bauen. Die Assets kommen aus Blender und sind alle sauber. Die Stadt bekommt realistische Höhenunterschiede statt einer Ebene. Blender startet der Bearbeiter selbst. Der Block zieht Teile von P03 und P11 vor. P10-06, P09-09 und die Art-Freigabe P03-07 bleiben offen.

**Grundregeln** Spielgeometrie (Straßen, Kreuzungen, Höfe, Grundstücke, Gebäudekörper, Zonen in `Workspace.CityGreybox`) ändert sich nur über einen eigenen, protokollierten Builder-Schritt mit anschließender Vollregression (`ToolRun.P1005Loop` über die ganze Route). Gestaltung liegt als Sichtschicht ohne Kollision, Abfrage und Berührung darüber oder ändert nur Material und Farbe. Das Plateau der Start-Tischlerei mit `P02Line` bleibt auf Höhe 0. **Sauber** heißt für jedes Blender-Asset: Maße nach Vertrag, gefaste Kanten mit gewichteten Normalen, keine Lücken, Durchdringungen oder doppelten Flächen, geschlossene Meshes, gleichmäßige Texeldichte, ein Mesh je Material, Rückimport ohne Abweichung über 1 mm und Prüfung aus der Spielkamera.

- [ ] **MA-01** Stadtbild-Grundlage in Roblox: Licht, Boden, Straßen mit Markierung und Bordstein, Gehwege, Bäume und Platzhalter-Fassaden auf allen Häusern. Zwischenstand 2.12. mit bestandener Vollregression, [Beleg](../evidence/MA.md#ma-01--stadtbild-grundlage-zwischenstand). Nach MA-02 und MA-03 auf das Gelände und die Blender-Meshes nachgeführt.
- [x] **MA-02** Gelände mit Höhen: Hanglage mit Hügeln ringsum, Straßen mit höchstens 8 % Steigung, ebene Höfe als Terrassen mit Stützmauern, Häuser auf Sockeln, Bach im Tal, Boden als Roblox-Terrain. Abgenommen, wenn Fahrprobe, Zonen und P10-05-Lauf auf dem neuen Gelände bestehen. ([Regeln](../design/MAP.md#höhen-ma-02), [Beleg](../evidence/MA.md#ma-02--gelände-mit-höhen))
- [x] **MA-02b** Straßenraum aus Blender (Jonas, 9.12.: Kreuzungen und Straßen sehen schlecht aus, Gras ragt durch den Boden; „mach mit Blender, nicht mit Roblox“): Fahrbahnen, Kreuzungen mit Bordsteinradien, Gehwege, Bordsteine und Markierungen als texturierte Blender-Meshes, Roblox-Teile nur noch als unsichtbare Kollision. Gelände und Gras ragen nirgends durch eine harte Fläche. Abgenommen, wenn das Modell hochgeladen und platziert ist, die Messung kein Gelände und kein Gras über Flächen zeigt und P10-05 auf der neuen Kollision besteht. ([Paket](../../assets/streets/README.md), [Beleg](../evidence/MA.md#ma-02b--straßenraum-aus-blender))
- [ ] **MA-03** Blender-Serie 2 Architektur: Baukasten aus Fenstern, Türen, Ladenfronten, Toren, Dachkanten, Kaminen und Sockeln ersetzt die Teile-Details der Häuser und senkt die Teilezahl. Zwischenstand 9.12.: Modell `Architektur01` (40 MeshParts, 81.096 Dreiecke) und Builder fertig, Upload wartet auf die Ordnerfreigabe. ([Paket](../../assets/architecture/README.md), [Beleg](../evidence/MA.md#ma-03--architektur-aus-blender-zwischenstand))
- [x] **MA-04** Start-Tischlerei als Werkhalle (Blender, P03-03) sowie die HQ-Serie 1 als Sichtschicht auf der Linie (Stationen und Waren). Warenwege, Auflagen und Proben bleiben unverändert. Zwischenstand 9.12.: HQ-Sichtschicht auf Stationen, Hocker-Waren und erstem Band fertig, P05-08, P09-01 und P10-05 bestanden. Stand 16.12. ist die [Werkhalle West02](../evidence/MA04T.md) in neun Stufen im privaten Studio spielbar. Aufbau, Wiedereinstieg und P10-05 plain bestanden. Die abschließende Art-Abnahme gehört zu MA-08. ([Beleg](../evidence/MA.md#ma-04--hq-serie-1-als-sichtschicht-auf-der-linie-zwischenstand))
- [ ] **MA-05** Betriebe und Zielorte: Holzlieferant, Möbelhandel, Privatkunden und die drei anderen Tischlereien erhalten eine eigene, erkennbare Gestalt und zweisprachige Schilder.
- [ ] **MA-06** Straßenraum und Grün aus Blender: Laternen, Zäune, Hecken, Bänke, Bäume, Zebrastreifen und Ausstattung der Höfe, ohne Fahr- und Ladeflächen zu berühren.
- [ ] **MA-07** Fahrzeug: Quad und Anhänger als Blender-Modell mit sichtbaren Ladeplätzen, Maße nach P03-04.
- [ ] **MA-08** Leistung und Abnahme: Teile, Dreiecke und Bildrate im Zielprofil, Vollregression, Bildbeleg und Art-Freigabe durch Jonas (P03-07).

[MA-Prüfbelege](../evidence/MA.md)

## P11 · Art-Integration und Prototypabnahme

**Abhängigkeiten** P03 und P10 sind abgenommen. Der in P03 bewertete Musterausschnitt ist das Qualitätsgate für den Ausbau der Assetserie.

- [ ] **P11-01** Integriere die freigegebene Werkstattecke und passende Hocker-, Material-, Stations- und Fahrzeugmodelle. Vergleiche Maßstab und Anschlüsse mit der frühen Art-Probe. Hole bei Abweichungen eine erneute Beurteilung des Ausschnitts ein.
- [ ] **P11-02** Prüfe im Spiel Wand, Fenster, Dachanschluss, Möbelverbindungen, Ladefläche und Tore. Dokumentiere sichtbare Übergänge und kritische Abmessungen aus Spielkamera sowie einer Nahansicht. Die Kriterien stehen in [Art Direction](../design/ART.md).
- [ ] **P11-03** Spiele die komplette Route mit dem integrierten Set. Kaufe Rohstoffe beim Lieferanten, lade sie auf das Quad, entlade an der Fabrik, produziere auf Lager und fahre die Ware zur physischen Übergabe. Prüfe Händler und Privatkäufer sowie Hand-, NPC- und Bandübergaben.
- [ ] **P11-04** Wiederhole die Fehlerfälle für volles Lager, Überladung, doppelte Aktion und Verbindungsabbruch. Prüfe die Abrechnungen mit erzwungenen höheren und niedrigeren Privaterlösen. Erfasse Bestand und Guthaben vor und nach jedem Fall.
- [ ] **P11-05** Prüfe Lesbarkeit, Interaktionsflächen, Fahrzeugsteuerung und Ladepunkte auf den vereinbarten Zielprofilen. Notiere Gerät und Einstellungen. PC und Touch sind vorläufige Prüfprofile, bis die Zielgeräte feststehen.
- [ ] **P11-06** Lass fünf neue Testpersonen die erste Runde einschließlich Nachschub spielen. Mindestens vier erreichen Produktion, Verkauf und erneuten Materialkauf ohne mündliche Anleitung. Erfasse auch die freie Produktionsentscheidung aus P10 am integrierten Stand.
- [ ] **P11-07** Protokolliere das Ergebnis jedes Abnahmekriteriums und die Entscheidung zum Ausbau. Behebe Fehler mit Materialverlust, Doppelbestand oder doppelter Gutschrift und wiederhole die zugehörigen Fälle vor Freigabe.

**Abnahme und Nachweis** Der Musterausschnitt ist gestalterisch akzeptiert, der Produktions- und Verkaufsweg besteht die [Tests](../qa/TESTS.md) und die protokollierten Geräteprüfungen erlauben eine Entscheidung zum Ausbau. Halte Spielansichten, Buildstand, Gerät, Testfall, Beobachtung und Ergebnis fest. Die Fünfergruppe liefert frühe interne Hinweise zur Bedienung und zum Spielablauf.
