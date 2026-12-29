# Projektstatus · 29.12.2026

**Abgeschlossen am 29.12.2026 auf Auftrag von Jonas** („so schluss mit dem game“). Das Spiel ist öffentlich ab 16, neue Pakete sind nicht geplant. Was nie geprüft wurde, steht unten unter „Offen“. Zuerst sinnvoll wären eine Runde auf einem echten Handy und ein Blick auf die Fehler im Dashboard. Neue Spiele beginnen mit [roblox-start](../../../roblox-start/README.md). Handgriffe und Werkzeuge stehen in der [Übergabe](UEBERGABE.md).

## Aktueller Stand

- **Veröffentlicht:** Version 511 ([F15](../evidence/F15.md)), seit 27.12.2026 um 16:09. Die alten Server sind beendet.
- **Gespeichert, nicht veröffentlicht:** Version 524. Gegenüber 511 sind nur Paket-Verknüpfungen gelöst, die Modelle sind gleich.
- **Roblox-Seite:** Bilder und Texte sind eingetragen. Den hochgeladenen Trailer prüft Roblox noch, [Beleg](../evidence/F13.md#hochgeladen).
- **Zugang:** öffentlich ab 16 Jahren seit dem 29.12.2026, im Dashboard nachgesehen. Davor privat seit dem 23.12.2026. Wer beitreten kann, ist unterschiedlich vermerkt: [AGENTS.md](../../AGENTS.md) und [F10](../plan/F10-veroeffentlichung.md) nennen eingeladene Vorabtester, der frühere Status nur Jonas und Mitwirkende. Weitere Freigaben bestimmt Jonas.
- **Server:** höchstens 6 Spieler, ein siebter wird mit Hinweis getrennt.
- **Spielstände:** Tester speichern im Bereich `Friends1`, Studio in `Studio`. Die Tester behalten ihren Stand, das öffentliche Spiel nutzt denselben Bereich.
- **Geräte:** Handy und Tablet sind eingeschaltet, aber auf keinem echten Gerät getestet.
- **Git:** Gearbeitet wird auf `dev`. `main` hat den Stand vom 28.12.2026, neuer Merge nur auf Auftrag von Jonas.

Aufgaben und Reihenfolge stehen im [Masterplan](../../UMSETZUNGSPLAN.md), die Testfälle T01 bis T12 in der [Abnahmematrix](../qa/ABNAHME.md).

## Offen

**Vor einer Freigabe für alle**

- Spieltest auf einem echten Server mit Version 511. Belegt ist dort bisher nur der Testkauf von Jonas.
- Echtes Handy: Bildrate, Ladezeit, Bedienung und Musik. Offen bei OP-01, QA-01, OPT-01, X-08, F1, F1-Quad, F2, F3, F6, F7, F8, F11, F12, F13, F14 und F15, dazu in den Belegen von R0-01 bis R5-01, RB-01, SYS-01, X-01 und X-06.
- Fünf und sechs Spieler gleichzeitig. Zwei und vier bestanden am 28.12.2026 in Studio, [QA-02](../evidence/QA02.md). Mehr schafft der PC nicht, das braucht echte Geräte.
- Ein ganzer Lauf ohne Testgeld bis zum Neustart. 64 Minuten und 41 von 44 Käufen gespielt, Rest geschätzt, [QA-03](../evidence/QA03.md).
- Echte Neulinge: Verständlichkeit und Zeit bis zum ersten Verkauf ([X-05](../evidence/X05.md), [F1](../evidence/F1.md), [F3](../evidence/F3.md)).
- Reihenfolge steht fest: zuerst ab 16, dann für alle, sobald die Bedingungen erfüllt sind. Ab 16 ist seit dem 29.12.2026 offen. Weitere Punkte: [Veröffentlichung](../plan/F10-veroeffentlichung.md).

**Aus einzelnen Paketen**

- WM-02: T02 bleibt offen bis zur Prüfung der Zufahrten im Vollausbau. [F8](../evidence/F8.md) hat die Zufahrten aller sechs Höfe voll ausgebaut gefahren, T02 ist danach nicht neu abgenommen.
- R0-01: Blick eines zweiten Spielers auf das Sägen.
- R0-02: gefahrene Runde und zwei Clients. Die fehlenden Geräusche kamen mit [QA-01](../evidence/QA01.md#geräusche), sind dort aber nicht angehört.
- OP-01: beladene Fahrten mit den neuen Modellen. Vier Fahrer gleichzeitig bestanden in Studio, [QA-03](../evidence/QA03.md).
- X-03: Test mit echten Freunden.
- X-04: Zahlen aus der Roblox-Auswertung ansehen.
- F4: offene Funde an der Karte, teils in [F6](../evidence/F6.md) erledigt.
- F12 und F13: Musik nach Gehör beurteilen.
- F15: übrige Shop-Produkte einzeln kaufen.
- Häuser und Händler: Punkte in der [Übergabe](UEBERGABE.md#offen-an-den-häusern).

Kleinere Punkte stehen im Abschnitt „Offen“ des jeweiligen Belegs.

## Pakete

„Version“ ist die Place-Version aus dem Beleg. „Ein Client“ heißt: nur mit einem Spieler geprüft.

### Grundlage und Durchläufe

| Paket | Inhalt | Version | Stand |
|---|---|---|---|
| AS-08 | Stil: [Galerie](../../assets/art-study/08-review/Vergleich.html), [Maßblatt](../design/ART.md) | – | bestätigt am 17.12.2026 |
| [IN-01](../evidence/IN01.md) | Referenzpaket in Studio | 160 | abgenommen |
| [WM-01](../evidence/WM01.md) | Karte in Blender, sechs Grundstücke | – | abgenommen |
| [WM-02B](../evidence/WM02B.md) | 21 Baukäufe | – | eingebaut |
| [WM-02C bis F](../evidence/WM02C-F.md) | Baumarkt, Tor, Ladebildschirm, Geometrieprüfung | – | eingebaut |
| [WM-02G](../evidence/WM02G.md) | Hofrechte und Navigation | 187 | mit zwei Clients geprüft |
| [WM-02H](../evidence/WM02H.md) | Quadfahrten und Einparken | 190 | beladene Rückfahrten aller sechs Höfe bestanden |
| [OP-01](../evidence/OP01.md) | Neue Modelle, Karte, Natur, Bewegung | 208 | eingebaut |
| [SYS-01](../evidence/SYS01.md) | Speichern, Sprachwahl, Lagerregal | 209 | T03 mit einem Client bestanden, 22 echte Altprofile laden. Regal mit zwei Clients später in [QA-01](../evidence/QA01.md#weitere-prüfungen) bestanden |
| [R0-01](../evidence/R001.md) | Erste Runde, Preisinfo | 215, 218 | T04 auf Hof West bestanden, ein Client |
| [R0-02](../evidence/R002.md) | Fünf Handstationen, Tutorial, Firmenwahl | 225 | spielbar, T05 bestanden, ein Client |
| [R0-03](../evidence/R003.md) | Stuhllinie, zehn Mitarbeiter, Pickup, Van | 233 | spielbar, T06 bestanden, ein Client |
| [RB-01](../evidence/RB01.md) | Neustart, Edelsteine, vier Vorteile | 236 | spielbar, T07 bestanden, ein Client |
| [R1-01](../evidence/R101.md) | Automatische Tischlinie, Paletten, kleiner Lkw, Büro I | 245 | spielbar, T08 bestanden, ein Client |
| [R2-01](../evidence/R201.md) | Halle 2, Schränke, Stapler, großer Lkw, Büro II | 253 | spielbar, T09 bestanden, ein Client |
| [R3-01](../evidence/R301.md) | Halle 3, Sofa, Vitrine, Zentrallager, Docks | 262 | spielbar, T10 bestanden, ein Client |
| [R4-01](../evidence/R401.md) | Halle 4, Betten, Kommoden, Möbelmarkt, Lieferung | 273 | spielbar, T11 bestanden, ein Client |
| [R5-01](../evidence/R501.md) | Nachbestellung, Luxusmöbel, Villa, Ranglisten, Ziele | 281 | spielbar, T12 bestanden, ein Client |
| [QA-01](../evidence/QA01.md), [OPT-01](../evidence/OPT01.md) | Prüfung und Optimierung | 286 | teilweise geprüft, zwei volle Fabriken laufen gleichzeitig |
| [QA-02](../evidence/QA02.md) | Mehrspieler in Studio | 513 | zwei und vier Spieler bestanden, fünf und sechs offen |
| [QA-03](../evidence/QA03.md) | Alle 24 Lkw-Fahrten, vier Fahrer gleichzeitig, Lauf ohne Testgeld | 518 | Fahrten bestanden, Lauf bei 41 von 44 Käufen beendet |

### Ergänzungen

| Paket | Inhalt | Version | Stand |
|---|---|---|---|
| [X-01](../evidence/X01.md) | Meisterstücke mit Sammelseite | 290 | spielbar |
| [X-02](../evidence/X02.md) | Tages- und Wochenziele ab Stufe 1 | 293 | spielbar |
| [X-03](../evidence/X03.md) | Verkaufsbonus für Freunde | 295 | eingebaut |
| [X-04](../evidence/X04.md) | Auswertung der ersten neun Schritte | 300 | eingebaut |
| [X-05](../evidence/X05.md) | Startpaket, erster Verkauf nach etwa 55 bis 86 Sekunden | 305 | eingebaut |
| [X-06](../evidence/X06.md) | Mitfahren | 309 | Fahrt zu zweit mit allen fünf Fahrzeugen bestanden |
| [Speicherfehler](../evidence/QA01.md#ältere-spielstände) | Alte Stände flogen nach 30 Sekunden Stillstand raus | 323 | behoben |
| [X-07](../evidence/X07.md) | 5 % Bonus für vorsichtiges Liefern | 326 | 60 Testfahrten ohne Fehlalarm |
| [X-08](../evidence/X08.md) | Bodenknöpfe, Pfeile im Tutorial | 339 | eingebaut |

### Nach dem Spieltest

Alle Pakete dieser Tabelle sind veröffentlicht, zuerst privat, seit dem 29.12.2026 öffentlich ab 16.

| Paket | Inhalt | Version | Veröffentlicht mit |
|---|---|---|---|
| [F1](../evidence/F1.md) | Fahrgefühl, Großstadt, Geschichte, Ida. Tutorial und Zwei-Spieler-Test bestanden | 366 | 366 |
| [F1-Quad](../evidence/F1-Quad.md) | Quad springt nicht mehr | nicht vermerkt | nicht vermerkt |
| [F2](../evidence/F2.md) | Raue Böden | 379 | 379 |
| [F3](../evidence/F3.md) | Große Aufgabenkarte im Tutorial | 386 | 386 |
| [F4](../evidence/F4.md) | Kartenprüfung mit 20 Agenten | 389 | 389 |
| [F6](../evidence/F6.md) | Ganzes Spiel geprüft, 20 Wegweiser. Test mit zwei Spielern bestanden | 400 | 487 |
| [F7](../evidence/F7.md) | Sechs neue Fahrzeuge, Kaufansicht, Lenkung, Sprache nach Region | 416 | 487 |
| [F8](../evidence/F8.md) | Neuer Hof mit Straßen, alle Hauptwege gefahren | 454 | 487 |
| [F9](../evidence/F9.md) | Robux-Shop, Schritt 1. Sichtbar ab F15 | 464 | 487 |
| [F11](../evidence/F11.md) | Ladebildschirm wartet auf alle Dateien | 464 | 487 |
| [F12](../evidence/F12.md), [F13](../evidence/F13.md) | Neue Oberfläche, Musik, Dev-Panel, Trailer | 479 | 487 |
| [F14](../evidence/F14.md) | Jeder 20. Karton ein Meisterstück, Häuser repariert | 491 | 491 |
| [F15](../evidence/F15.md) | Shop an, Maschinen arbeiten sichtbar, vier Regale je Halle. Testkauf von Jonas hat geklappt | 511 | 511 |

## Früher

[Status bis 16.12.2026](../archive/history/STATUS-2026-12-16.md) und [Prototypplan](../archive/history/PLAN-PROTOTYP.md) bleiben als Belege im [Archiv](../archive/README.md). Ihre offenen Aufgaben laufen nicht automatisch weiter.
