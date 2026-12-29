# __NAME__

Roblox-Spiel, angelegt am __DATUM__ aus der Vorlage `roblox-start`. Zuerst [STATUS.md](STATUS.md) lesen, dann nur, was die Aufgabe braucht.

| Was | Wo |
|---|---|
| Idee und Umfang | [KONZEPT.md](KONZEPT.md) |
| Stand, offene Punkte, Entscheidungen | [STATUS.md](STATUS.md) |
| Ablauf in Phasen, Fallenliste | `WORKFLOW.md` und `FALLEN.md` in `roblox-start` |
| Server | `src/server`: `Main` Einstieg, `Save` Speichern, `Profile` Form des Spielstands, `Receipts` Robux-Käufe |
| Gemeinsam | `src/shared`: `Config` feste Werte, `Text` alle Texte, `Products` Robux-Produkte |
| Beim Spieler | `src/first` Ladebildschirm, `src/client` HUD und Musik |
| Modelle, Release | [MODELLE.md](docs/MODELLE.md), [RELEASE.md](docs/RELEASE.md) |

## Befehle

```bash
node tools/test.mjs            # alles ohne Studio: Übersetzen, Speichern, Texte
node tools/studio.mjs          # zeigt alle Studio-Befehle
node tools/studio.mjs push     # Repo -> Studio, danach Prüfsummen
node tools/studio.mjs play     # stumm auf dem simulierten Handy, dann shot, click, texts, log, stop
node tools/studio.mjs save     # räumt auf, vergleicht, speichert. Veröffentlicht nie
```

Dateinamen entscheiden, was in Studio entsteht: `X.server.luau` wird ein Script, `X.client.luau` ein LocalScript, `X.luau` ein ModuleScript. Neue Dateien legt `push` selbst an.

## Regeln

- **Nur auf Auftrag von Jonas:** veröffentlichen, öffentlich schalten, Geld ausgeben, `push --force`.
- **Spielstände:** Nach jeder Änderung an `Profile.luau` die Version erhöhen, `migrate` ergänzen und die alte Form in `tools/tests/save.luau` behalten. `saveName` und `saveScope` nach dem ersten echten Spieler nie ändern. `session.data` ändern, danach `session.touch()`.
- **Server entscheidet:** Alles, was ein Spieler schickt, prüfen.
- **Texte** nur in `Text.luau`, immer in allen sieben Sprachen.
- **Handy zuerst:** Galaxy A06, Knöpfe mindestens 44 Pixel hoch. Neue Oberflächen dort als Bild ansehen.
- **Fertig heißt geprüft,** im Normalfall und in den Fehlerfällen. Offenes steht in `STATUS.md`.
- **Testhilfen:** Attribute an `workspace` beginnen mit `Test` (`TestMoney`, `TestScope`, `TestSave` für einen alten Spielstand), Testobjekte mit `TEMP`. `save` entfernt beide.
- **Ein Schreiber** pro Datei und für Studio.
- **Git:** nur, wenn Jonas es für dieses Spiel will. Keine Zugangsdaten und keine fremden Marken.
