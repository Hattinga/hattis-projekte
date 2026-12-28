# Gibt die Fensternummer von Studio aus (oder des Prozesses in $args[0]). Liest nur, aendert nichts.
$n = if ($args[0]) { $args[0] } else { 'RobloxStudioBeta' }
$p = if ($n -match '^\d+$') { Get-Process -Id $n } else { Get-Process $n -ErrorAction SilentlyContinue }
$p | Where-Object { $_.MainWindowHandle -ne 0 } | Sort-Object StartTime -Descending | Select-Object -First 1 | ForEach-Object { "$($_.MainWindowHandle)" }
