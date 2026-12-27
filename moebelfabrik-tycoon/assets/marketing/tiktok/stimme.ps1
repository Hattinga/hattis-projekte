# Erzeugt die Saetze aus stimme.json mit der Windows-Stimme Zira als WAV nach ton/. Kein Download, kein Dienst.
Add-Type -AssemblyName System.Speech
$hier=Split-Path -Parent $MyInvocation.MyCommand.Path
$s=New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft Zira Desktop')
$f=New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(44100,'Sixteen','Mono')
foreach($p in (Get-Content "$hier/stimme.json" -Raw -Encoding UTF8|ConvertFrom-Json).PSObject.Properties){
 $s.SetOutputToWaveFile("$hier/ton/$($p.Name).wav",$f)
 $s.SpeakSsml('<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US"><prosody pitch="-8%" rate="-4%">'+$p.Value+'</prosody></speak>')
 $s.SetOutputToNull()
}
