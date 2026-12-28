# polytrack-ai

Eine KI, die im Browserspiel [PolyTrack](https://kodub.itch.io/polytrack) (Version 0.6.3) die
Strecke „Summer 1“ fahren lernt. Playwright steuert das offizielle Spiel im Browser, trainiert
wird mit PPO aus stable-baselines3. Der Agent sieht keine Bilder, sondern Werte aus dem Spiel:
Tempo, Lage zur Strecke, Fortschritt und die nächsten Punkte der Referenzlinie.

**Bot-Zeiten werden nicht hochgeladen.** `env/browser.py` bricht jede schreibende Anfrage an den
Spielserver ab, auch den automatischen Leaderboard-Upload im Ziel. Nur `fetch_wr_line.py` und
`bc_dataset.py` dürfen die Bestenliste lesen. Ausnahme: `recon.py` öffnet das Spiel ohne diese
Sperre, dort also keine Rennen fahren.

## Ergebnis

Stand 22.10.2026, nach 2 Mio. Trainingsschritten:

| | Zeit |
|---|---|
| Weltrekord | 22,123 s |
| Agent, schnellste Trainingsrunde | 24,286 s |
| Agent, beste reproduzierbare Fahrt | 24,562 s |
| Eigene Runde, von Hand gefahren | 25,991 s |

In der Auswertung kamen 13 von 30 Fahrten ins Ziel. Ohne Zufall bei der Aktionswahl blieb der
Agent nach 860 m hängen. Verlauf und Lernkurven stehen im [Bericht](docs/report.md). Das
Vortraining mit Bestenlisten-Fahrten (unten) kam danach dazu, ein Ergebnis dafür ist
noch nicht dokumentiert.

## Einrichtung

Braucht Python 3 und Internet, weil das Spiel von itch.io geladen wird. Unter Windows, in diesem
Ordner:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
```

## Ablauf

Referenzlinien und Beispielfahrten liegen schon im Repo, das Training kann direkt starten.
Trainierte Modelle und Logs sind nicht enthalten.

```powershell
# Spiel ansehen: selbst fahren, Werte erscheinen im Terminal
python scripts/probe.py

# Referenzlinie: eigene Runde aufnehmen oder die des Weltrekords holen
python scripts/record_path.py --name meine_runde
python scripts/fetch_wr_line.py

# Trainieren, Strg+C speichert als latest.zip
python scripts/train.py
python scripts/train.py --resume models/<lauf>/latest.zip
tensorboard --logdir logs

# Auswerten
python scripts/evaluate.py --model models/<lauf>/best_time.zip               # 2 Fahrten ohne Zufall, mit Video
python scripts/evaluate.py --model models/<lauf>/best_time.zip --search 30   # 30 Fahrten, beste merken
python scripts/evaluate.py --model models/<lauf>/best_time.zip --replay      # beste Fahrt nachfahren, mit Video

# Lernkurven nach docs/learning_curves.png
python scripts/report.py --run <lauf>
```

Welche Referenzlinie gilt, legt `env.track_path` in `config.yaml` fest, zurzeit die des Weltrekords.

Optional lernt der Agent zuerst von den zehn besten Fahrten der Bestenliste (Behavior Cloning):

```powershell
python scripts/bc_dataset.py       # Beispielfahrten nach demos/
python scripts/bc_train.py         # Modell nach models/summer1_bc_<datum>/bc_init.zip
python scripts/train.py --init models/summer1_bc_<datum>/bc_init.zip
```

Alle Einstellungen stehen kommentiert in [`config.yaml`](config.yaml): Zahl der Browser,
Trainingsschritte, Steuerfrequenz, Belohnung. Die Belohnung lässt sich während des Trainings
ändern.

Weitere Skripte: `recon.py` (Netzwerkanfragen und Spielcode ansehen), `timescale_test.py`
(Spieluhr beschleunigen), `analyze_demo_timing.py` (wie fein die Steuerung sein muss).

## Tests

```powershell
python tests/test_env.py
python tests/test_lockstep.py
```

Beide öffnen das echte Spiel im Browser. Sie sind noch für 9 Aktionen geschrieben,
`test_lockstep.py` auch für 20 Hz, und passen nicht zur jetzigen `config.yaml` (40 Hz, 16
Tastenkombinationen).

## Ordner

| Ordner | Inhalt |
|---|---|
| `env/` | Gymnasium-Umgebung, Browser-Steuerung mit Upload-Sperre, Hooks im Spiel |
| `scripts/` | Aufnehmen, Trainieren, Auswerten |
| `tracks/` | Referenzlinien: eigene Runde und Weltrekord |
| `demos/` | Beispielfahrten fürs Behavior Cloning |
| `tests/` | Tests der Umgebung |
| `docs/` | Bericht und technische Notizen |
| `models/`, `logs/` | entstehen beim Training, nicht im Repo |

## Doku

- [docs/report.md](docs/report.md): Ergebnisse, Verlauf, nächste Schritte
- [docs/env.md](docs/env.md): Umgebung, Beobachtung, Belohnung. Teile beschreiben den Stand mit
  20 Hz und 9 Aktionen; es gilt `config.yaml`.
- [docs/game_state.md](docs/game_state.md): wie der Spielzustand ausgelesen wird, Upload-Sperre

Ein Spiel-Update kann die Hooks brechen, sie sind auf Version 0.6.3 zugeschnitten.

## Lizenz

[MIT](../LICENSE)
