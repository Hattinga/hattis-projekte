# Zwischenbilder für die PS5 bei 1080p und 60 Hz

Alle Effekte sind beim normalen Start aus. Die Tasten **O** und **G**
funktionieren direkt im entpackten Viewer. Die Wahl der Zwischenbilder gilt
bis zum Programmende. Der Ton läuft unverändert weiter.

## Prüfen, wie viele Bilder sich ändern

Im Spiel die Kamera für ein paar Sekunden gleichmäßig schwenken und mit **O**
die Statistik einblenden. `Input fps` misst die Lieferungen der Karte. Bei rund
60 Hz zeigt die Leiste unter den Bildraten die letzten 16 Vergleiche
**vor** den Effekten. Hohe grüne Balken markieren Änderungen, kurze graue
Balken wahrscheinliche Wiederholungen. Bei Platzmangel das Fenster vergrößern.

| Anzeige | Beobachtung | Empfehlung |
|---|---|---|
| `Likely 30 in 60` | Auf jedes neue Bild folgt ein fast identisches Bild, etwa A A B B C C | Mit **G** die Glättung ausprobieren |
| `Likely 60 in 60` | Das Bild ändert sich bei jeder Lieferung | Zwischenbilder aus lassen |
| `Cadence unclear` | Stillstand oder wechselnde Abstände | Während eines längeren Schwenks erneut prüfen |
| Keine Schätzung | Zu wenige Vergleiche nach Start oder Lücke, oder andere Eingangsrate | `Input fps`, Modus und verworfene Bilder prüfen |

Die Anzeige schätzt sichtbare Änderungen. Eine unabhängig laufende Spieluhr,
ein animiertes HUD, Rauschen oder geringe Bewegung können die Schätzung
verfälschen. Die interne Bildrate der Spiel-Engine lässt sich über HDMI
nicht direkt auslesen.

## Eingebauter Modus Motion

**G** schaltet die Berechnung ein und wieder aus. Ohne installierten
NVIDIA-Adapter verwendet FrameRush dazu die CPU. Zum Ausprobieren ohne Karte im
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
  auf einem 60-Hz-Monitor. In diesem Fall soll `Generated` stehen bleiben.
  Andere Frequenzen wie 24, 50 oder 120 Hz werden ebenfalls durchgereicht.

`Generated` zählt seit dem Start angezeigte Zwischenbilder. Bei aufwendigen
Szenen verwirft der Viewer verspätete Ergebnisse. Die Bildrate des Spiels
und seine Eingabeverarbeitung bleiben gleich. Die Darstellung kann sich
um etwa eine Bildschirmperiode (16,7 ms bei 60 Hz) plus Rechenzeit verzögern.
An schnellen Kanten, verdeckten Objekten, Text und HUD sind Fehler möglich.
Für Spiele, bei denen jede Millisekunde zählt, **G** ausgeschaltet lassen.

## Optionaler NVIDIA-Modus für den RTX-PC

**Experimentell.** NVIDIA Optical Flow FRUC (Frame Rate Up Conversion) aus
dem kostenlosen Optical Flow SDK berechnet Zwischenbilder aus zwei fertigen
Videobildern. Es nutzt die Optical-Flow-Hardware der GeForce-Karten ab RTX 20
(Turing). Geprüft auf einer RTX 5060 Ti mit Treiber 621.40 und SDK 5.0.7, mit
synthetischen Bildern. PS5-Material, Bildqualität im Spiel und die echte
Latenz sind noch offen. Für Motion genügt die EXE allein.

1. Windows x64, aktuellen NVIDIA-Treiber und Visual Studio 2022 oder neuer
   bzw. dessen Build Tools mit „Desktopentwicklung mit C++“ verwenden. Ein
   CUDA-Toolkit ist nicht nötig.
2. Mit einem kostenlosen Konto im NVIDIA Developer Program das
   [Optical Flow SDK](https://developer.nvidia.com/opticalflow/download)
   herunterladen und entpacken, zum Beispiel nach `C:\OpticalFlowSDK`.
   NVIDIA AI Enterprise wird nicht benötigt.
3. Im **entpackten FrameRush-Ordner** den Adapter bauen und automatisch
   prüfen. Im Quellbaum zuerst `cargo build --release --locked` ausführen.

```powershell
.\scripts\build-fruc.ps1 -SdkRoot C:\OpticalFlowSDK -Check
```

   Das Skript baut `FrameRushFruc.dll` und legt sie zusammen mit
   `NvOFFRUC.dll` und `cudart64_110.dll` aus dem SDK neben die EXE. Vorher
   prüft es die NVIDIA-Signatur beider Dateien, der Adapter beim Laden
   erneut. Die vier kurzen Durchläufe prüfen, ob Bilder angezeigt werden und
   `Generated` wie erwartet steigt oder auf null bleibt. Die Bildqualität
   muss zusätzlich am Monitor beurteilt werden.

4. Für die installierte Kopie `-Installed` anhängen und FrameRush vorher
   schließen. `install.ps1 -Uninstall` entfernt die Dateien mit dem
   Programmordner. Danach nimmt **G** auch beim Start aus dem Startmenü
   NVIDIA. Zum Ausprobieren mit Overlay ohne erneuten Build:

```powershell
.\scripts\build-fruc.ps1 -SdkRoot C:\OpticalFlowSDK -SkipBuild -Launch -ViewerArgs @('--frame-gen','nvidia','--overlay')
```

- Ohne `--frame-gen` nimmt **G** NVIDIA, sobald `FrameRushFruc.dll` neben
  der EXE liegt, sonst Motion. Fällt NVIDIA dabei aus, wechselt **G** auf
  Motion und meldet den Grund. `--frame-gen motion` bzw. `--frame-gen nvidia`
  legen den Modus fest. Mit `nvidia` bleibt es bei einem Ausfall beim
  Original. `--rtx-deblur` aus der früheren Variante mit dem
  NVIDIA VFX SDK gibt es nicht mehr. NGC bot dieses SDK beim Versuch am
  14.12.2026 nur mit einem Abo für NVIDIA AI Enterprise an.
- `RTX WAITING` zeigt den Start oder eine laufende Berechnung an.
  `RTX READY` meldet einen bereiten Adapter. Erst steigende Werte bei
  `Generated` zeigen an, dass Zwischenbilder präsentiert wurden. `Late`
  zählt abgelaufene Zeitbudgets von 14 ms. `Fallback` zählt Zwischenbilder,
  die FRUC selbst als unzuverlässig verworfen hat, etwa bei Schnitten. Dann
  zeigt der Viewer das Original.
- Ein Zwischenbild dauerte bei 1080p NV12 auf der RTX 5060 Ti etwa 5 ms bei
  wenig Bildänderung und 8–13 ms beim bewegten Testbild. Je mehr sich das
  Bild ändert, desto länger rechnet FRUC. Steigt `Late` im Spiel häufig,
  Motion ausprobieren.
- Bei `RTX UNAVAILABLE` läuft das normale Video weiter. Die Ursache steht
  in `%LOCALAPPDATA%\FrameRush\framerush.log`, meist fehlende Dateien neben
  der EXE. Nach Korrektur neu starten.
- Die NVIDIA-Dateien unterliegen NVIDIAs Lizenz. Sie bleiben auf dem
  eigenen PC und werden weder mit FrameRush verteilt noch eingecheckt.

## Grenzen von DLSS

Das HDMI-Signal enthält das fertige Bild samt HUD. Für
[DLSS Frame Generation über Streamline](https://github.com/NVIDIA-RTX/Streamline/blob/main/docs/ProgrammingGuideDLSS_G.md)
fehlen Spielinformationen wie Tiefe und Bewegungsvektoren.
[NVIDIA beschreibt den Zugang zum DLSS-5-SDK](https://forums.developer.nvidia.com/t/official-dlss-5-neural-rendering-plugin-access-for-unreal-engine-5-8-2/382731)
als auf Partner beschränkt (Stand der Prüfung 14.12.2026).
FrameRush verwendet deshalb Verfahren für fertige Videobilder (Motion,
Optical Flow FRUC). Es integriert weder DLSS 5 Neural Rendering noch DLSS
Frame Generation.
