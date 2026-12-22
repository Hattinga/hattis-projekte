# Projektstatus · 22.12.2026

**WM-02 in Arbeit** im [Masterplan](../../UMSETZUNGSPLAN.md). [21 Baukäufe](../evidence/WM02B.md), [Baumarkt, Tor, Ladebildschirm und Geometrieprüfung](../evidence/WM02C-F.md), [Zwei-Client-Test und Navigation](../evidence/WM02G.md) sowie [Quadfahrten und Einparken](../evidence/WM02H.md) im privaten Studio-Stand. T02 bleibt bis zur Prüfung der späteren Vollausbau-Zufahrten offen. Die beladenen Rückfahrten aller sechs Höfe sind bestanden. [SYS-01](../evidence/SYS01.md) speichert die Sprachwahl und prüft Paketübergaben mit zwei Clients. Das [Lagerregal](../evidence/SYS01.md) mit acht Fächern besteht T03 mit einem Client, Version 209. Für SYS-01 offen: Regal mit zwei Clients und reale Altprofilkopien. Nächster Auftrag für Gameplay ist [R0-01](../evidence/R001.md): T04 auf Hof West mit einem Client bestanden, die Figur sägt sichtbar mit (Version 215). Es fehlen die Preisinfo an der Werkbank und der Blick eines zweiten Spielers.

**Pause seit 22.12.2026. Vorschlag für den Wiedereinstieg: Testbuild für Kollegen**, noch nicht begonnen.

1. `IsStudio`-Sperre in WM02Game, WM02Hud und WM02Loading für den privaten Place entfernen. Ohne diesen Schritt läuft außerhalb von Studio nichts.
2. Eigenen Speicherbereich für Tester setzen (`WMSaveScope`, sonst gilt `Studio`).
3. `MaxPlayers` von 60 auf 6 senken, es gibt sechs Höfe.
4. Kauf, Sägen und Regal mit zwei Clients prüfen.
5. Veröffentlichen erst nach ausdrücklichem OK von Jonas. Den Zugang für die Tester gibt Jonas frei.

- [OP-01](../evidence/OP01.md): neue Modelle, Karte, Natur und Bewegung im privaten Place, Version 208. Offen sind Handy, Mehrspieler und beladene Fahrten.
- [WM-01 abgenommen](../evidence/WM01.md) in Blender 5.1.1. Sechs ausbaufähige Grundstücke, 94 Nachbargebäude und 68 Hochhäuser. Zwölf GLBs rückimportiert. Kein Studio-Import.
- [IN-01 abgenommen](../evidence/IN01.md) im privaten Place 79033653140107, Version 160. R15-Griff, Regal, Quad, Maß, Kollision, Kamera und Geräteprofil geprüft. Kein Publish.
- AS-08 am 17.12.2026 bestätigt. [Galerie](../../assets/art-study/08-review/Vergleich.html) · [Maßblatt](../design/ART.md).

Arbeitsstand im Worktree `ma04-hall/hattis-projekte/moebelfabrik-tycoon` auf `codex/ma04-hall`. Lokale Vorarbeiten erhalten. [Früherer Status](STATUS-2026-12-16.md) und [alter Plan](../../PLAN-PROTOTYP.md) bleiben als Belege erhalten. Frühere Aufgaben laufen nicht automatisch weiter.
