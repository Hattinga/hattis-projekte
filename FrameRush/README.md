# FrameRush

Schlanker HDMI-Capture-Viewer für Windows mit möglichst wenig Latenz: zeigt
die PS5 über eine günstige USB-Capture-Karte in 1920×1080 bei 60 fps an,
spielt den Ton auf dem PC-Headset ab, und das Fenster lässt sich in Discord
teilen.

**Version 1.1.0** bringt eine neue Geräteauswahl, Maussteuerung und eine
Statistik für wiederholte Bilder. Zwischenbilder sind optional und beim
Start ausgeschaltet. Motion ist integriert. Für NVIDIA FRUC ist die
[zusätzliche Einrichtung](docs/VIDEO_EFFECTS.md) erforderlich.
Die neue Oberfläche und die Zwischenbilder wurden mit synthetischen
Quellen geprüft. Der PS5-Praxistest für diese Version steht noch aus.

**Praxistest der Version 1.0.** Am 24.11.2026 mit der UGREEN-Karte („UGREEN 25854“) und
einer PS5 geprüft: Bild in 1920×1080 mit 60 fps, Ton im Headset, Vollbild,
USB oder HDMI abziehen und wieder anstecken (FrameRush verbindet sich von
selbst neu), Neustart mit gemerkter Karte, Fenster teilen in Discord.
**Nicht gemessen** ist die Ende-zu-Ende-Latenz (HDMI bis Bildschirm) und ein
Vergleich mit OBS. Null Latenz gibt es nicht: Die Karte puffert, USB
überträgt, Windows komponiert, und der Monitor baut das Bild auf.

## Benutzen

1. `FrameRush-1.1.0-windows-x64.zip` aus dem
   [Release 1.1.0](https://github.com/Hattinga/hattis-projekte/releases/tag/framerush-v1.1.0)
   laden und entpacken, `FrameRush.exe` doppelklicken. Eine Installation ist nicht
   nötig. Wer FrameRush über die Windows-Suche und eine Desktop-Verknüpfung
   starten will, führt im entpackten Ordner aus:
   ```
   powershell -ExecutionPolicy Bypass -File install.ps1
   ```
   Das kopiert die EXE nach `%LOCALAPPDATA%\Programs\FrameRush\` (ohne
   Adminrechte) und legt die Verknüpfung „FrameRush“ im Startmenü und auf dem
   Desktop an. Erneut ausführen aktualisiert die Kopie; `-Uninstall` entfernt
   Kopie und Verknüpfungen. Einstellungen und Logs bleiben in beiden Fällen.
   Gilt eine Freigabe in der Sicherheitssoftware (siehe unten) nur für den
   alten Pfad der EXE, muss sie für den neuen Pfad neu angelegt werden.
2. Beim ersten Start listet FrameRush die Capture-Geräte auf: die Karte
   anklicken oder die angezeigte Nummer drücken (bei der UGREEN-Karte „UGREEN 25854“). Ab dann öffnet
   FrameRush die Karte direkt.
3. **PS5:** HDCP ausschalten (Einstellungen → System → HDMI → HDCP
   aktivieren: aus), sonst bleibt das Bild schwarz. Geschützte Inhalte wie
   Streaming-Apps lassen sich nicht aufnehmen, daran ändert FrameRush nichts.
4. **Discord:** Bildschirm teilen → Anwendung → „FrameRush“.

Der Ton kommt aus dem Audio-Eingang der Karte („Digitale Audioschnittstelle
(UGREEN 25854)“) und geht auf die Windows-Standardausgabe. FrameRush nimmt
nur den Eingang, der nach der Karte benannt ist, und **nie** ein Mikrofon.

### Bedienung

Eine Mausbewegung zeigt die Steuerleiste unten im Bild. Dort lassen sich
Quelle, Ton, Zwischenbilder, Statistik, Hilfe und Vollbild steuern. Den
Lautstärkeregler kannst du ziehen. Nach zwei Sekunden Ruhe blendet sich
die Leiste wieder aus.

| Taste | Wirkung |
|---|---|
| F11 oder Alt+Enter | Vollbild an/aus (Esc verlässt es); im Vollbild verschwindet der Mauszeiger nach 2 s |
| M | Ton aus/an |
| + / − oder Pfeil hoch/runter | Lautstärke in 10-%-Schritten |
| O | Statistik-Overlay an/aus |
| G | Zwischenbilder an/aus, mit installiertem NVIDIA-Adapter über NVIDIA, sonst Motion. Standardmäßig aus, weil sie die Verzögerung erhöhen können |
| D | anderes Capture-Gerät wählen |
| R | sofort neu verbinden (nach einem Fehler) |
| F1 | Tastenkürzel einblenden, mit F1, Esc oder × schließen |
| Bild ↑ / Bild ↓ | In der Geräteauswahl blättern |
| 1–9 | Gerät auf der sichtbaren Seite wählen |
| T | In der Geräteauswahl ein Testbild mit Bildpaaren ohne Ton starten |

Kurze Meldungen verschwinden automatisch. Bei Verbindungsproblemen bleibt der Status sichtbar.

### Was FrameRush sich merkt

- **Einstellungen:** `%APPDATA%\FrameRush\settings.ini`: Gerät, Ton an/aus,
  Ausgabe, Lautstärke, stumm, Overlay, Vollbild, Fensterposition und
  -größe, maximiert. Datei löschen = alles zurücksetzen.
- **Log:** `%LOCALAPPDATA%\FrameRush\framerush.log`, der vorige Lauf steht in
  `framerush.old.log`. Bei Fehlern beim Start zeigt FrameRush ein
  Meldungsfenster mit dem Pfad.
- Solange FrameRush läuft, schaltet Windows den Bildschirm nicht ab. Am PC
  wird beim Spielen ja nichts bedient.

### Kommandozeile

Im Terminal funktionieren auch Optionen (`FrameRush.exe --help` zeigt alle):

```
FrameRush.exe --list-devices            # Video- und Audiogeräte mit Formaten
FrameRush.exe --device 25854            # dieses Gerät (Nummer oder Namensteil)
FrameRush.exe --audio-output "PRO X"    # andere Tonausgabe (Namensteil), "default" = Windows
FrameRush.exe --no-audio                # ohne Ton
FrameRush.exe --fullscreen --overlay
FrameRush.exe --synthetic               # Testbild ohne Gerät
FrameRush.exe --synthetic-pairs --overlay --frame-gen motion   # 30 Bilder in einem 60-fps-Signal
FrameRush.exe --device 25854 --probe    # Video-Diagnose ohne Fenster (5 s)
FrameRush.exe --device 25854 --probe-audio   # Ton-Diagnose (5 s)
```

Ohne `--mode` nimmt FrameRush den besten NV12-Modus der Karte: die höchste
Bildrate bis 60 fps, dann das größte Bild. Bei der UGREEN-Karte ist das
1920×1080 @ 60.

### Hat das Spiel 30 oder 60 fps?

Bei 60 fps von der Karte **O** drücken und die Kamera im Spiel gleichmäßig
schwenken. `Likely 30 in 60` bedeutet, dass FrameRush regelmäßig Bildpaare
erkennt. Dann kann **G** die Bewegung mit berechneten Zwischenbildern glätten.
Bei `Likely 60 in 60` ändern sich die Bilder bereits in jedem Zeitschritt.
Für die geringste Verzögerung die Funktion ausgeschaltet lassen.
Standbilder, Bildrauschen oder ein separat animiertes HUD können die Schätzung
verfälschen. Das Spiel selbst läuft unverändert.

Die [Anleitung zu den Videoeffekten](docs/VIDEO_EFFECTS.md) erklärt den
eingebauten Modus und die experimentelle NVIDIA-Variante mit Optical Flow FRUC
für 1080p bei 60 Hz.

## Voraussetzungen

- Windows 10/11 x64 mit einer DirectX-12-fähigen Grafikkarte
- Media Foundation. Fehlt bei Windows-„N“-Editionen ohne Media Feature Pack;
  ohne sie startet FrameRush nicht.
- Eine Capture-Karte, die Windows als Kamera erkennt (UVC) und NV12 anbietet

## Capture-Karte und Sicherheitssoftware

- **UGREEN 25854** (USB `VID_2B89&PID_5854`): NV12 und MJPG bis
  1920×1080 @ 60, YUY2 in 1080p nur mit 10 fps. Der NV12-Typ meldet BT.601
  Full Range, er entsteht also vermutlich in Windows aus MJPG. FrameRush
  liest Farbmatrix und Range aus dem Medientyp. Ohne HDMI-Signal liefert die
  Karte ein eigenes „No Signal“-Bild. Details:
  [docs/hardware-probe-2026-11-24.md](docs/hardware-probe-2026-11-24.md).
- **„UGREEN Camera 4K“** ist eine Webcam, nicht die Karte.
- **Kaspersky** sperrt auf dem Entwicklungs-PC den Kamera-Stream für das
  selbst gebaute Programm. Das Gerät öffnet sich, aber es kommen keine Bilder
  (Overlay „No picture for … s“). Mit ausgeschalteter
  „Programmüberwachung“ läuft alles. Eine Ausnahme nur für die Datei
  `framerush.exe` hat am 24.11. **nicht** gereicht.

## Was das Overlay zeigt (Taste O)

| Zeile | Bedeutung |
|---|---|
| `Input fps` | Frames pro Sekunde, die die Quelle liefert |
| `Shown fps` | Präsentationen pro Sekunde einschließlich Wiederholungen und Zwischenbildern |
| `Frame generation / Generated` | Modus und Zahl der präsentierten Zwischenbilder seit Programmstart |
| `Mailbox drops` | Frames, die ein neuerer Frame ersetzt hat, bevor der Renderer sie abholte. Gewollt, so entsteht kein Rückstau |
| `Source drops` | Lücken in den Zeitstempeln bzw. Sequenznummern der Quelle |
| `Not shown` | abgeholt, aber nicht präsentiert (Fenster minimiert, kein Swapchain-Bild) |
| `Ready → take` | Frame fertig → vom Renderer abgeholt, inklusive Warten auf das Swapchain-Bild |
| `Ready → present` | Frame fertig → `present()` zurückgekehrt |
| `Present interval` | Abstand zwischen zwei Presents, also die Gleichmäßigkeit der Bildfolge |
| `Audio` | Tonausgabe, Abtastrate, Puffer (Ziel ~30 ms), Aussetzer, Drift-Korrekturen (entfernte/doppelte Einzel-Frames) |

Alle Zeiten sind **Software-Zeitstempel** dieses Prozesses. Sie enthalten
weder Puffer und USB der Karte noch DWM, Scan-out oder Panel. Die echte
HDMI-zu-Photon-Latenz lässt sich nur mit Hochgeschwindigkeitskamera oder
Fotodiode messen.

## Messwerte

**CPU-Tests ohne Gerät (14.12.2026)** auf einem Ryzen 7 7730U mit Windows
x64 und Rust 1.98.1. Die Tabelle zeigt den Median aus je fünf Läufen im
Release-Profil. Der Vergleich nutzt denselben Testaufbau vor und nach der
Pufferoptimierung.

| Arbeitsschritt | Vorher (Commit `1b4a9ed`) | Nachher |
|---|---:|---:|
| NV12 1920×1080 dicht kopieren | 844 µs | 134 µs |
| NV12 mit 1088 reservierten Y-Zeilen kopieren | 979 µs | 136 µs |
| NV12 mit 1088 Y-Zeilen und 2048 Byte Zeilenabstand kopieren | 1020 µs | 162 µs |
| 10 ms Stereo bei 96 kHz einreihen und mit Lautstärke ausgeben | 7,29 µs | 0,52 µs |

Pro Lauf wurden 500 Bilder je Layout aus dem RAM kopiert und 20 000
Audiopakete bei stabilem Füllstand verarbeitet. Die Zeiten umfassen
ausschließlich die CPU-Arbeit in diesen Funktionen. Die Latenz der
Capture-Karte, der Tonausgabe und der Anzeige lässt sich daraus nicht ableiten.

**Viewer mit Testbild auf demselben Rechner** (1920×1080 NV12, 60 fps,
Fenster 1280×720, DX12, FIFO, ohne Ton und Statistik). In je drei Läufen
sank der Median der Prozess-CPU-Zeit von 198 auf 120 ms pro Sekunde.
Gemessen wurden jeweils sechs Sekunden nach zwei Sekunden Aufwärmzeit.
Beide Builds zeigten danach im Mittel rund 60 fps. Beim Start ersetzte die
Mailbox in beiden Builds noch einzelne Frames.

**Mit der Karte (24.11.2026):** UGREEN 25854, NV12 1920×1080 @ 60, PS5 mit
HDCP aus. Debug-Build, Fenster 1280×720, FIFO, Frame-Latenz 1. PS Remote Play
lief auf demselben PC, Kasperskys Programmüberwachung war aus. 10 s:

| Messgröße | Wert |
|---|---|
| rein / angezeigt | 590 / 587 Frames (60,0 / 60,0 fps) |
| Drops | Mailbox 2, Quelle 0 |
| Abstand der Gerätezeitstempel | 15,8–16,8 ms |
| Sample → dichter Frame (Kopie) | Mittel 0,47 ms, max 0,83 ms |
| ready → present | Mittel ~1,9 ms, max 2,5 ms |
| Present-Abstand | 16,0–17,6 ms |

Ton (`--probe-audio`, 6 s): Puffer 29–39 ms, keine Aussetzer, keine
Drift-Korrektur nötig.

„Ready“ ist der Zeitpunkt, an dem Media Foundation das Sample an FrameRush
übergibt. Puffer der Karte, USB, die vermutete MJPG-Dekodierung in Windows,
DWM, Scan-out und Panel fehlen darin. Das ist also **keine**
Ende-zu-Ende-Latenz.

**Prototyp mit Testbild (23.11.2026):** Debug-Build, Fenster 1280×720.
FIFO ~3 ms, Mailbox und Immediate ~2 ms ready→present bei 60/60 fps. Jeder
Lauf hatte beim Start einen Hänger von etwa 50 ms, und FIFO schwankt von Lauf
zu Lauf (der Takt der Quelle liegt zufällig zum VBlank).

## Fehlerbehebung

| Symptom | Ursache und Lösung |
|---|---|
| „No picture for … s“, die Windows-Kamera-App zeigt aber ein Bild; FrameRush lässt sich danach eventuell nicht beenden | Sicherheitssoftware sperrt den Kamera-Stream (siehe oben, Kaspersky). Für FrameRush freigeben bzw. die Programmüberwachung ausschalten. Hängende Reste verschwinden erst nach einem Neustart von Windows. |
| „Waiting for a capture device“ | Die Karte ist nicht eingesteckt oder hat einen anderen Namen. Einstecken; FrameRush verbindet sich dann von selbst. Mit D ein anderes Gerät wählen. |
| „… BUSY“, `0xC00D3704` | Eine andere App hält die Karte (Kamera-App, OBS, Discord-Kamera). Die App schließen, dann R. Hilft das nicht, Windows neu starten. |
| Schwarzes Bild, PS5 läuft | HDCP an der PS5 ausschalten (siehe oben). |
| Kein Ton, Toast „Video only“ | Die Karte hat keinen Audio-Eingang mit ihrem Namen. `--list-devices` zeigt die Eingänge. |
| Ton auf dem falschen Gerät | Windows-Standardausgabe ändern, oder `--audio-output "<Namensteil>"` (wird gemerkt). |
| FrameRush startet nicht, fehlende `MFPlat.dll` | Windows-N-Edition: „Media Feature Pack“ installieren. |
| `no DX12 GPU adapter can present to this window` | Grafiktreiber aktualisieren, DX12-fähige GPU nötig. |
| Verknüpfung zeigt nach einem Update noch das alte Icon | Windows' Icon-Cache: `ie4uinit.exe -show` ausführen oder abmelden und wieder anmelden. |

## Bauen

- [Rust](https://rustup.rs/) stable ≥ 1.88, Ziel `x86_64-pc-windows-msvc`
- Visual Studio 2022 Build Tools mit „Desktopentwicklung mit C++“:
  ```
  winget install Microsoft.VisualStudio.2022.BuildTools --override "--wait --passive --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
  ```

```
cargo run                                  # Debug-Build mit Konsole
cargo run -- --synthetic --overlay         # Testbild mit Statistik
powershell -ExecutionPolicy Bypass -File scripts\package.ps1
                                           # Release: dist\FrameRush-<Version>\ und .zip
powershell -ExecutionPolicy Bypass -File scripts\install.ps1
                                           # dieses Paket installieren: Startmenü + Desktop
```

Der Release-Build ist eine Fensteranwendung ohne Konsolenfenster. Aus einem
Terminal gestartet, schreibt er `--help`, `--list-devices` und die Probes
trotzdem dorthin. `scripts\package.ps1` baut mit `cargo rustc --release` und
linkt dabei das App-Icon ein (`assets\framerush.rc`, kompiliert mit `rc.exe`
aus dem Windows SDK). Ein einfaches `cargo build`/`cargo run` hat kein Icon
und zeigt das Standard-Fenstersymbol. Das Icon selbst zeichnet
`scripts\make-icon.ps1` (nur nach Designänderungen nötig, das Ergebnis
`assets\framerush.ico` ist eingecheckt).
Scheitert der Release-Build, weil Sicherheitssoftware die neuen Build-Skripte unter
`target\release` sperrt (so auf dem Entwicklungs-PC), baut das Skript
dasselbe optimierte Programm im Dev-Profil und verwendet dabei die
vorhandenen Build-Skripte weiter. Die Begründung steht im Skript.

Prüfungen wie in CLAUDE.md:

```
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test
cargo test --release --locked bench_cpu_ -- --ignored --nocapture --test-threads=1
cargo test enumeration_runs -- --ignored   # öffnet kurz alle Kameras
```

Mehr Log: `$env:RUST_LOG="debug"`. `$env:FRAMERUSH_MF_LOW_LATENCY="1"` setzt
`MF_LOW_LATENCY` am Source Reader (standardmäßig aus, Wirkung nicht
gemessen).

| Fehler beim Bauen | Lösung |
|---|---|
| `os error 4551` (Anwendungssteuerungsrichtlinie) | Windows Smart App Control blockiert lokal gebaute .exe-Dateien: Windows-Sicherheit → App- & Browsersteuerung → Smart App Control → Aus. |
| `Zugriff verweigert (os error 5)` / `os error 32` bei `build_script_build` | Virenscanner (hier Kaspersky) sperrt frisch gebaute Build-Skripte. Ausnahme für `FrameRush\target\` anlegen; für das Paket greift sonst der Umweg in `scripts\package.ps1`. |

## Doku

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): Aufbau, Threads,
  Latest-Frame-Mailbox, Present-Pfad, Media Foundation, Ton, Wiederverbinden
- [docs/VIDEO_EFFECTS.md](docs/VIDEO_EFFECTS.md): Zwischenbilder, Motion und
  NVIDIA FRUC
- [docs/hardware-probe-2026-11-24.md](docs/hardware-probe-2026-11-24.md):
  Karte, Formate, Messläufe, Kaspersky
- [CLAUDE.md](CLAUDE.md): Projektziele, Regeln und Meilensteine

## Lizenz

MIT, siehe `LICENSE` (im Download-Ordner bzw. im Wurzelverzeichnis des
Repositorys).
