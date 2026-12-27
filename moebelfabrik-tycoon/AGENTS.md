# Möbelfabrik Tycoon

Roblox-Tycoon „Furniture Factory Tycoon“. Place 79033653140107, Universe 10776116608. Privat veröffentlicht, Vorabtester eingeladen. Gilt für diesen Ordner und alles darunter.

## Wo was liegt

| Was | Wo |
|---|---|
| Aktueller Stand | [STATUS.md](docs/workflow/STATUS.md), Plan im [Planindex](UMSETZUNGSPLAN.md) |
| Spielcode | `tools/studio/wm02-*.luau`, Bewegung und Verkehr in `op01-*`, Töne in `op02-*` |
| Speichern | `src/server`, in Studio `ServerScriptService.Factory` |
| Tests | `tools/studio/wm02-test-*.luau`, ältere in `tools/tests` |
| Modelle | `assets/opus`, Regeln in [BRIEF.md](assets/opus/BRIEF.md) |
| Icon, Thumbnail und TikToks | [assets/marketing](assets/marketing/README.md), [TikToks](assets/marketing/tiktok/README.md) |
| Belege | `docs/evidence`, erwartete Ergebnisse in der [Abnahmematrix](docs/qa/ABNAHME.md) |
| Fachregeln | [CORE](docs/design/CORE.md), [HANDEL](docs/design/HANDEL.md), [ART](docs/design/ART.md), [LOCALIZATION](docs/technical/LOCALIZATION.md) |

Zuerst STATUS.md lesen, danach nur, was die Aufgabe braucht. Rollen und Übergaben: [ROLES.md](docs/workflow/ROLES.md), [WORKFLOW.md](docs/workflow/WORKFLOW.md).

## Regeln

- **Git:** Auf `dev` arbeiten. Geprüfte Schritte dort committen und pushen, kurze englische Nachricht, kein KI-Mitautor. Merge nach `main` nur auf Auftrag von Jonas.
- **Studio:** Jedes Skript gibt es doppelt, im Repo und im Place. Nach jeder Änderung Prüfsummen vergleichen. Speichern ist erlaubt, Veröffentlichen nur auf Auftrag.
- **Vor dem Speichern:** Testattribute (`WMSaveScope`, `WMTestMoney`, `WMTestMates`, `WMTestPremium`) und Testobjekte entfernen.
- **Spielstände:** Alte Stände müssen immer laden. Nach Änderungen am Format zusätzlich mit einem alten Stand 40 Sekunden still stehen.
- **Texte:** Immer in allen sieben Sprachen, in `wm02-text.luau`.
- **Zielgerät:** Schwaches Android-Handy (Galaxy A06). Neue Oberflächen dort im Simulator ansehen.
- **Testen:** Normalfall und Fehlerfälle prüfen. Erledigt heißt geprüft, offene Tests im Beleg nennen.
- **Fremde Änderungen** erhalten. Keine Zugangsdaten und keine fremden Marken ins Repo, es ist öffentlich.
