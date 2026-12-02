# MA-Prüfbelege

Map- und Asset-Ausbau, vorgezogen am 2. Dezember 2026. Plan: [MA](../plan/03-prototyp-abnahme.md#ma--map--und-asset-ausbau-vorgezogen-am-2-dezember-2026).

## MA-01 · Stadtbild-Grundlage (Zwischenstand)

2. Dezember 2026. Privater Test-Place `79033653140107`, Wiederherstellungspunkt Version 120, Ergebnis als private TeamCreate-Version **122** gespeichert. Builder: [build-ma-01-townscape.luau](../../tools/studio/build-ma-01-townscape.luau), in Studio als `ServerStorage.ToolRun.MA01Townscape` (Prüfsumme `h*31+byte` gleich dem Repo). Ausführung im Edit-Datamodel per `require` auf eine frische Kopie.

**Vorgehen.** Die Spielgeometrie in `Workspace.CityGreybox` bleibt unverändert. Der Builder ändert an 897 vorhandenen Teilen nur Material, Farbe und Sichtbarkeit und merkt sich jeden Ausgangswert im Attribut `MA01Original`. Mit `MA01Mode = "revert"` stellt er den Greybox-Stand wieder her. Alles Neue liegt in `Workspace.CityArt` (6.799 Teile), ohne Kollision, Abfrage und Berührung: Mittelstreifen auf Straßen ab 6 m Breite, Bordsteine an allen Gehwegen, vollere Baumkronen, 37 Wohnhäuser, vier Läden am Platz, drei Werkstätten, Holzhandel und Möbelhandel. Häuser haben Putz, Sockel, Fenster mit Rahmen, Kreuz und Bank, Läden, Türen mit Vordach und Stufe, Ziegeldach mit Überstand, Ortgang, Rinne, First und Kamin. Läden haben Schaufenster und Markise, Werkstätten ein Sektionaltor, einen Ziegelsockel, ein Fensterband und Oberlichter. Dazu kommen Licht und Dunst (Atmosphäre, Farbkorrektur `MA01Grade`), auch hier mit gesicherten Ausgangswerten.

**Regression.** Vollständiger P10-05-Lauf (`ToolRun.P1005Loop`, Modus `plain`, `ToolRun.Drive`) mit der neuen Schicht: bestanden in 213 s. Alle fünf Etappen (807 m) mit 12 von 12 Hüllenecken je Zone, ohne Kontakte und ohne Rad neben dem Belag, zehn Soll-Ist-Punkte, Endguthaben 172 wie ohne Schicht.

**Bildprüfung** (Edit-Kamera): Übersicht, Wohnstraße, Marktplatz mit Läden, Werkstatt Süd, Möbelhandel. Gefunden und behoben: Bei den 4 bis 5 m hohen Häusern blieb über dem Erdgeschoss eine leere Wand, jetzt gibt es eine Kniestockreihe beziehungsweise volle Obergeschosse. Der Dunst war zu dicht und grünstichig.

**Offen.**

- Nutzerwünsche vom 2.12.: Die Assets kommen aus Blender und sollen alle sauber sein. Die Stadt soll realistische Höhenunterschiede haben. Die Teile-Fassaden sind deshalb eine Grundlage, die der Blender-Baukasten ersetzt (MA-03). Das Gelände (MA-02) kommt zuerst, weil es Lage und Höhe der Häuser verändert.
- Die Greybox-Schilder (zum Beispiel über dem Möbelhandel schwebend) und der dunkle Kreuzungsdeckel im Werkstatthof stammen aus der Greybox und gehören zu MA-05.
- Spielkamera und Zielprofil-Ansicht stehen aus. Die Teilezahl (6.799) prüft MA-08 auf dem Zielprofil.
