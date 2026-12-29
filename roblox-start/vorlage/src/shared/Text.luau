-- Every text players see, in all seven languages. Column order matches codes. tools/tests/text.luau finds gaps.
local L={}
L.codes=table.freeze({"en","de","es","fr","pt","it","pl"})
L.names=table.freeze({en="English",de="Deutsch",es="Español",fr="Français",pt="Português (BR)",it="Italiano",pl="Polski"})
local rows={
 loading={"Loading","Lädt","Cargando","Chargement","Carregando","Caricamento","Ładowanie"},
 loadingSave={"Loading your save","Spielstand wird geladen","Cargando tu partida","Chargement de ta partie","Carregando seu progresso","Caricamento dei progressi","Wczytywanie zapisu"},
 skip={"Skip","Überspringen","Omitir","Passer","Pular","Salta","Pomiń"},
 settings={"Settings","Einstellungen","Ajustes","Réglages","Configurações","Impostazioni","Ustawienia"},
 language={"Language","Sprache","Idioma","Langue","Idioma","Lingua","Język"},
 music={"Music","Musik","Música","Musique","Música","Musica","Muzyka"},
 on={"On","An","Sí","Activée","Ligada","Attiva","Wł."},
 off={"Off","Aus","No","Coupée","Desligada","Spenta","Wył."},
 saveFailed={"Your save could not be loaded. Nothing is lost, please join again.","Dein Spielstand konnte nicht geladen werden. Es ist nichts verloren, bitte tritt neu bei.","No se pudo cargar tu partida. No se ha perdido nada, vuelve a entrar.","Ta partie n’a pas pu être chargée. Rien n’est perdu, reviens dans le jeu.","Não foi possível carregar seu progresso. Nada foi perdido, entre de novo.","Impossibile caricare i progressi. Non hai perso nulla, rientra nel gioco.","Nie udało się wczytać zapisu. Nic nie przepadło, dołącz ponownie."},
 saveBusy={"Your save is still open on another server. Please try again in two minutes.","Dein Spielstand ist noch auf einem anderen Server offen. Bitte versuch es in zwei Minuten noch einmal.","Tu partida sigue abierta en otro servidor. Inténtalo de nuevo en dos minutos.","Ta partie est encore ouverte sur un autre serveur. Réessaie dans deux minutes.","Seu progresso ainda está aberto em outro servidor. Tente de novo em dois minutos.","I tuoi progressi sono ancora aperti su un altro server. Riprova tra due minuti.","Twój zapis jest jeszcze otwarty na innym serwerze. Spróbuj ponownie za dwie minuty."},
}
L.rows=rows
function L.detect(locale)
 local code=string.lower(string.sub(locale or "",1,2))
 return if L.names[code] then code else "en"
end
-- By country. Where several languages are spoken the device decides between them, countries without an entry follow the device.
local countries={}
for codes,list in {
 de="DE AT LI",["de fr it"]="CH",["fr de"]="BE LU",
 es="ES MX AR CO CL PE VE EC GT CU BO DO HN PY SV NI CR PA UY PR GQ",
 fr="FR MC RE GP MQ GF YT NC PF SN CI ML BF NE TG BJ GA CG CD GN CM MG HT TD CF MA DZ TN",
 pt="BR PT AO MZ CV GW ST",it="IT SM VA",pl="PL",
} do
 for country in string.gmatch(list,"%u%u") do countries[country]=string.split(codes," ") end
end
function L.region(country,locale)
 local spoken,device=countries[country or ""],L.detect(locale)
 if not spoken then return device end
 return if table.find(spoken,device) then device else spoken[1]
end
function L.get(code,key)
 local row=rows[key]
 if not row then return key end
 return row[table.find(L.codes,code) or 1] or row[1]
end
return table.freeze(L)
