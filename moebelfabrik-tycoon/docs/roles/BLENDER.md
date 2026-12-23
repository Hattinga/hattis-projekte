# Rolle · Blender

Diese Rolle bearbeitet Blender-Quelldateien, erstellt Modell- und Materialexporte und liefert die zugehörige Blender-Evidenz. Maßstab, Gestaltung und Abnahme folgen [ART](../design/ART.md). Die Studio-Rolle übernimmt Import, Kollision im Place und Evidenz aus der Spielkamera.

## Arbeitsauftrag aufnehmen

1. [Status](../workflow/STATUS.md) und zugewiesene Aufgabe lesen. Für [AS](../plan/AS-blender.md) gelten lokale Modellprüfungen und Rückimporte. Studio und Uploads folgen erst nach AS.
2. Referenzblatt, Maßvertrag und erwartete Übergabe aus dem Paket übernehmen. Proportionen, sichtbare Anschlüsse, Ursprung und Materialzustände vor dem Export vergleichen.
3. Die bearbeitbare Quelldatei und die Exportdateien im vereinbarten Ort mit nachvollziehbarem Versionsstand ablegen. Exportname, Einheiten, erwartete Maße, Drehpunkt, Materialzuordnung und gegebenenfalls getrennte Kollisionshüllen angeben.
   Für neue Roblox-Uploads gilt projektweit ein gemeinsamer, vom Git-Worktree unabhängiger Ordner. Direkt nach `Path.home() / "RobloxUploads"` exportieren (auf Jonas’ PC `C:\Users\hatti\RobloxUploads`). Eindeutige Dateinamen verwenden. Nur die zum Upload bestimmten Dateien gehören dort hinein. Quellen, Belege und lokale Prüfausgaben bleiben im jeweiligen Paket. Nach einer Ablehnung durch Studio verschiebt oder kopiert nur der Nutzer die betroffene Datei.
4. Eine neutrale Gesamtansicht und die geforderten Anschlussdetails als Blender-Evidenz liefern. Offene Punkte am Modell mit betroffener Ansicht und Aufgaben-ID vermerken.
5. Den Status der Übergabe eintragen. AS endet mit der dokumentierten Stilfreigabe anhand der Blender-Belege. Erst der spätere Integrationsauftrag verlangt importierte Roblox-Ansichten.
