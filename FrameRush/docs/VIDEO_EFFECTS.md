# Zwischenbilder für die PS5 bei 1080p und 60 Hz

Alle Effekte sind beim normalen Start aus. Die Tasten **O** und **G**
funktionieren direkt im entpackten Viewer. Die Wahl der Zwischenbilder gilt
bis zum Programmende. Der Ton läuft unverändert weiter.

## Prüfen, wie viele Bilder sich ändern

Im Spiel die Kamera für ein paar Sekunden gleichmäßig schwenken und mit **O**
die Statistik einblenden. `IN` misst die Lieferungen der Karte. Die letzte
Zeile vergleicht Bildausschnitte **vor** jedem Effekt. FrameRush betrachtet
dafür die letzten 16 Vergleiche bei einem Eingang um 60 Hz.

| Anzeige | Beobachtung | Empfehlung |
|---|---|---|
| `LIKELY 30 IN 60` | Auf jedes neue Bild folgt ein fast identisches Bild, etwa A A B B C C | Mit **G** die Glättung ausprobieren |
| `LIKELY 60 IN 60` | Das Bild ändert sich bei jeder Lieferung | Zwischenbilder aus lassen |
| `CADENCE UNCLEAR` | Stillstand oder wechselnde Abstände | Während eines längeren Schwenks erneut prüfen |
| Keine Schätzung | Zu wenige Vergleiche nach Start oder Lücke, oder andere Eingangsrate | `IN`, Modus und `DROPS` prüfen |

Die Anzeige schätzt sichtbare Änderungen. Eine unabhängig laufende Spieluhr,
ein animiertes HUD, Rauschen oder geringe Bewegung können die Schätzung
verfälschen. Die interne Bildrate der Spiel-Engine lässt sich über HDMI
nicht direkt auslesen.

## Eingebauter Modus Motion

**G** schaltet die Berechnung ein und wieder aus. Ohne NVIDIA-Option
verwendet FrameRush dazu die CPU. Zum Ausprobieren ohne Karte im
entpackten Ordner in PowerShell starten.

```powershell
.\FrameRush.exe --synthetic-pairs --overlay --frame-gen motion
.\FrameRush.exe --synthetic --fps 30 --overlay --frame-gen motion
.\FrameRush.exe --synthetic --fps 60 --overlay --frame-gen motion
```

Für einen automatischen Test aller drei Fälle und einen Vergleich mit
ausgeschalteten Effekten genügt `.\scripts\check-effects.ps1`. Das Skript
verwendet eigene Einstellungen im angezeigten temporären Ordner und öffnet
weder die Capture-Karte noch Audiogeräte.

- **30 in 60** läuft nach der Erkennung beispielsweise als B, B/C, C, C/D,
  D. B/C ist ein berechnetes Bild auf halbem Weg. Der Viewer zeigt es beim
  ersten Eintreffen von C und das Original beim zweiten. Die Ausgabe bleibt
  bei höchstens einem Bild pro Lieferung.
- **29,97 oder 30 fps von der Karte** brauchen einen zusätzlichen
  Anzeigezeitpunkt. FrameRush zeigt das Original etwa 16,7 ms nach dem
  Eintreffen an, sofern es noch aktuell ist. Bei gleichbleibendem Bild,
  Schnitten oder fehlender Bewegungsschätzung entfällt das Zwischenbild.
- **60 unterschiedliche Bilder pro Sekunde** brauchen keine Zwischenbilder
  auf einem 60-Hz-Monitor. In diesem Fall soll `GENERATED` stehen bleiben.
  Andere Frequenzen wie 24, 50 oder 120 Hz werden ebenfalls durchgereicht.

`GENERATED` zählt seit dem Start angezeigte Zwischenbilder. Bei aufwendigen
Szenen verwirft der Viewer verspätete Ergebnisse. Die Bildrate des Spiels
und seine Eingabeverarbeitung bleiben gleich. Die Darstellung kann sich
um etwa eine Bildschirmperiode (16,7 ms bei 60 Hz) plus Rechenzeit verzögern.
An schnellen Kanten, verdeckten Objekten, Text und HUD sind Fehler möglich.
Für Spiele, bei denen jede Millisekunde zählt, **G** ausgeschaltet lassen.

## Optionaler NVIDIA-Modus für den RTX-PC

**Experimentell.** Auf dem AMD-Entwicklungsrechner wurden der eingebaute
Modus und die Schnittstelle mit einem Testmodul geprüft. Der Build mit
dem echten NVIDIA-SDK und die KI-Bildqualität sind noch offen. Das ZIP
enthält den Adapter als Quelltext. Für Motion genügt die EXE allein.

1. Windows x64, aktuellen NVIDIA-Treiber und Visual Studio 2022 oder neuer
   mit „Desktopentwicklung mit C++“ und Windows SDK verwenden.
   [NVIDIA Video Frame Generation](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoFrameGeneration.html)
   unterstützt unter Windows Ada und Blackwell.
2. [VFX SDK Core für Windows x64](https://catalog.ngc.nvidia.com/orgs/nvidia/maxine/resources/vfx_sdk_core)
   aus der Reihe 1.3.x nach [NVIDIAs Installationsanleitung](https://docs.nvidia.com/maxine/vfx/latest/WindowsVFXSDK/InstalltheVFXSDK.html)
   einrichten. Als Beispiel dient `C:\VFXSDK`. NGC-Zugang und persönlichen
   API-Schlüssel lokal einrichten. Den Schlüssel weder in den Quellcode noch
   ins Log übernehmen.
3. Im Unterordner `features` des SDK beide Pakete installieren. Das
   Build-Skript benötigt beide Header auch dann, wenn nur ein Effekt läuft.

```powershell
.\install_feature.ps1 -features nvvfxvideoframegeneration,nvvfxvideosuperres
```

4. Zurück im **entpackten FrameRush-Ordner** den Adapter bauen und automatisch
   prüfen. Den Beispielpfad an die eigene Installation anpassen.

```powershell
$sdk = 'C:\VFXSDK'
.\scripts\build-vfx.ps1 -SdkRoot $sdk -Check
```

   Die sechs kurzen Durchläufe testen auch die Schärfung separat und
   zusammen mit der Zwischenbildberechnung. `Pass` prüft, ob der Viewer
   Bilder anzeigt und die erwarteten Zähler steigen oder auf null bleiben.
   Die Logdateien zeigen Aussetzer und Zeitüberschreitungen. Die Bildqualität
   muss zusätzlich am Monitor beurteilt werden.

5. Bei weiteren Starts mit der gespeicherten Karte den Build überspringen.
   Jeweils nur einen der folgenden Befehle ausführen. Die zweite Variante
   testet die Schärfung separat.

```powershell
.\scripts\build-vfx.ps1 -SdkRoot $sdk -SkipBuild -Launch -ViewerArgs @('--frame-gen','nvidia','--overlay')
.\scripts\build-vfx.ps1 -SdkRoot $sdk -SkipBuild -Launch -ViewerArgs @('--rtx-deblur','--overlay')
```

Das Skript legt `FrameRushVfx.dll` neben die EXE und ergänzt die Suchpfade
für das SDK nur während des Starts. Bei einer Kopie durch `install.ps1`
mit `-ExePath` die tatsächlich verwendete EXE angeben. Im Quellbaum zuerst
`cargo build --release --locked` ausführen. Die SDK-Dateien bleiben im SDK.

- `--frame-gen nvidia` wählt NVIDIA Video Frame Generation für **G**.
  `--rtx-deblur` ist unabhängig davon und kann zusätzlich angegeben werden.
  [Video Super Resolution](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
  läuft in Deblur Medium (13) bei unveränderter Auflösung.
- `RTX WAITING` zeigt den Start oder eine laufende Berechnung an.
  `RTX READY` meldet einen bereiten Adapter. Erst steigende Werte bei
  `GENERATED` bzw. `DEBLUR` zeigen an, dass Ergebnisse präsentiert wurden.
  `LATE` zählt abgelaufene Zeitbudgets. Bei häufigen Ausfällen die Effekte
  einzeln prüfen oder Motion wählen.
- Bei `RTX UNAVAILABLE` läuft das normale Video weiter. Die Ursache steht
  in `%LOCALAPPDATA%\FrameRush\framerush.log`. Nach Korrektur neu starten.
  Ohne SDK zum Testen einfach die EXE starten und **G** drücken.

## Grenzen von DLSS

Das HDMI-Signal enthält das fertige Bild samt HUD. Für
[DLSS Frame Generation über Streamline](https://github.com/NVIDIA-RTX/Streamline/blob/main/docs/ProgrammingGuideDLSS_G.md)
fehlen Spielinformationen wie Tiefe und Bewegungsvektoren.
[NVIDIA beschreibt den Zugang zum DLSS-5-SDK](https://forums.developer.nvidia.com/t/official-dlss-5-neural-rendering-plugin-access-for-unreal-engine-5-8-2/382731)
als auf Partner beschränkt (Stand der Prüfung 14.12.2026).
FrameRush verwendet deshalb Verfahren für fertige Videobilder. Es integriert
weder DLSS 5 Neural Rendering noch DLSS Frame Generation.
