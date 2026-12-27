-- Server Play: Fahrtest fuer Variante C des neuen Hofs (docs/plan/F8-hof.md). Baut den Hof im Endausbau aus Quadern weit weg von der
-- Karte und faehrt die gerechneten Wege mit V.spawn und V.drive nach. Jede Fahrt hat eine eigene Kopie, spuren laufen gleichzeitig.
-- Aufruf: test(von,bis,spuren) kehrt sofort zurueck, Ergebnis in ServerStorage.WMYardTest_<von>_<bis> (Attribut Fertig).
-- test("liste") nennt alle Fahrten, test("weg") bricht ab und entfernt alle Ergebnisse. Daten erzeugt aus der Rechnung zum Plan.
local FEST={
 {"Zaun1",-14.85,-54.6,69.7,.12,1.7},
 {"Zaun2",38.85,-54.6,21.7,.12,1.7},
 {"Zaun3",0,56.6,99.4,.12,1.7},
 {"Zaun4",-49.6,1,.2,112,1.7},
 {"Zaun5",49.6,1,.2,112,1.7},
 {"Torpfeiler1",19.55,-54.36,.9,1.25,3},
 {"Torpfeiler2",28.45,-54.36,.9,1.25,3},
 {"Schild1",14.8,-54.44,6.6,.53,3},
 {"Schild2",6,-53.8,4.4,.3,3.4},
 {"Schranke",19.3,-53.4,.4,.4,4},
 {"Fahnenmast1",-2,-53.8,.12,.12,8},
 {"Fahnenmast2",-3.4,-53.8,.12,.12,8},
 {"Fahnenmast3",-4.8,-53.8,.12,.12,8},
 {"Pfoertner",15.6,-52.4,3.6,3,3.2},
 {"Gebaeude-Halle1",-23,2,32.06,26.1,6.4},
 {"Poller1",-14.7,-12.21,.3,.3,1.2},
 {"Poller2",-9.3,-12.21,.3,.3,1.2},
 {"Ware1",-4.8,6.9,1.48,1.28,1},
 {"Ware2",-5.78,7.25,.34,.32,1},
 {"Ware3",-5.13,8.8,3.46,.9,1},
 {"Ware4",-4.7,14.4,1.42,1.27,1},
 {"Ware5",-6.39,12.2,.98,.9,1},
 {"Ware6",-4.7,12.2,1.2,.9,1},
 {"Gebaeude-Halle2",20,38,32.06,20.2,6.4},
 {"Poller3",9.3,26.79,.3,.3,1.2},
 {"Poller4",14.7,26.79,.3,.3,1.2},
 {"Ware7",38.2,39.1,1.48,1.28,1},
 {"Ware8",37.22,39.45,.34,.32,1},
 {"Ware9",37.87,41,3.46,.9,1},
 {"Ware10",38.3,46.6,1.42,1.27,1},
 {"Ware11",36.61,44.4,.98,.9,1},
 {"Ware12",38.3,44.4,1.2,.9,1},
 {"Ware13",37.2,32.5,1.42,3.24,2.6},
 {"Stapler",38.25,36.2,3.7,1.2,2.2},
 {"Gebaeude-Halle3",-23,38,32.06,20.2,6.4},
 {"Poller5",-33.7,26.79,.3,.3,1.2},
 {"Poller6",-28.3,26.79,.3,.3,1.2},
 {"Ware14",-4.8,39.1,1.48,1.28,1},
 {"Ware15",-5.78,39.45,.34,.32,1},
 {"Ware16",-5.13,41,3.46,.9,1},
 {"Ware17",-4.7,46.6,1.42,1.27,1},
 {"Ware18",-6.39,44.4,.98,.9,1},
 {"Ware19",-4.7,44.4,1.2,.9,1},
 {"Ware20",-4.8,30.3,1.48,1.28,1},
 {"Ware21",-5.78,30.65,.34,.32,1},
 {"Ware22",-5.13,32.2,3.46,.9,1},
 {"Ware23",-4.7,37.8,1.42,1.27,1},
 {"Ware24",-6.39,35.6,.98,.9,1},
 {"Ware25",-4.7,35.6,1.2,.9,1},
 {"Ware26",-5.4,42.5,3,2.2,3.4},
 {"Gebaeude-Lager",24,-20.5,26.2,13.2,5.8},
 {"Poller-Lager1",11.28,-13.38,.3,.3,1.2},
 {"Poller-Lager2",16.85,-13.38,.3,.3,1.2},
 {"Poller-Lager3",14.52,-27.98,.3,.3,1.2},
 {"Poller-Lager4",20.48,-27.98,.3,.3,1.2},
 {"Poller-Lager5",20.92,-27.4,.58,.6,3},
 {"Poller-Lager6",27.52,-27.98,.3,.3,1.2},
 {"Poller-Lager7",33.48,-27.98,.3,.3,1.2},
 {"Poller-Lager8",33.92,-27.4,.58,.6,3},
 {"Gebaeude-Halle4",20,7,32.06,20.2,6.4},
 {"Poller-Halle41",9.3,-4.21,.3,.3,1.2},
 {"Poller-Halle42",14.7,-4.21,.3,.3,1.2},
 {"Ware27",38.2,8.1,1.48,1.28,1},
 {"Ware28",37.22,8.45,.34,.32,1},
 {"Ware29",37.87,10,3.46,.9,1},
 {"Ware30",38.3,15.6,1.42,1.27,1},
 {"Ware31",36.61,13.4,.98,.9,1},
 {"Ware32",38.3,13.4,1.2,.9,1},
 {"Ware33",38.2,-.7,1.48,1.28,1},
 {"Ware34",37.22,-.35,.34,.32,1},
 {"Ware35",37.87,1.2,3.46,.9,1},
 {"Ware36",38.3,6.8,1.42,1.27,1},
 {"Ware37",36.61,4.6,.98,.9,1},
 {"Ware38",38.3,4.6,1.2,.9,1},
 {"Gebaeude-Moebelmarkt",-6,-30,16.2,12.2,5.8},
 {"Poller-Moebelmarkt1",-8.35,-37.05,.84,.6,1.2},
 {"Poller-Moebelmarkt2",-3.65,-37.05,.84,.6,1.2},
 {"Auto1",-12.6,-42.7,1.8,4.4,1.5},
 {"Auto2",-9.9,-42.7,1.8,4.4,1.5},
 {"Auto3",-1.9,-42.7,1.8,4.4,1.5},
 {"Auto4",.6,-42.7,1.8,4.4,1.5},
 {"Statue",-36.6,-28,1.6,1.6,3.1},
 {"Hecke1",-48.75,1,1.3,108.8,1.2},
 {"Hecke2",48.75,1,1.3,108.8,1.2},
 {"Hecke3",-16.7,-53.8,58.6,1,.8},
 {"Hecke4",39,-53.8,18,1,.8},
 {"Laterne1",-48.3,-46,.23,.23,7.6},
 {"Laterne2",48.3,-46,.23,.23,7.6},
 {"Laterne3",-48.3,-27.2,.23,.23,7.6},
 {"Laterne4",48.3,-27.2,.23,.23,7.6},
 {"Laterne5",-48.3,-8.4,.23,.23,7.6},
 {"Laterne6",48.3,-8.4,.23,.23,7.6},
 {"Laterne7",-48.3,10.4,.23,.23,7.6},
 {"Laterne8",48.3,10.4,.23,.23,7.6},
 {"Laterne9",-48.3,29.2,.23,.23,7.6},
 {"Laterne10",48.3,29.2,.23,.23,7.6},
 {"Laterne11",-48.3,48,.23,.23,7.6},
 {"Laterne12",48.3,48,.23,.23,7.6},
 {"Auto5",-36.6,-43.2,4.5,1.8,1.5},
 {"Auto6",-36.6,-40.5,4.5,1.8,1.5},
 {"Auto7",-36.6,-37.8,4.5,1.8,1.5},
 {"Auto8",-36.6,-35.1,4.5,1.8,1.5},
 {"Auto9",-36.6,-32.4,4.5,1.8,1.5},
 {"Silo",-15.6,-28,2.6,2.6,13},
 {"Filter",-15.6,-32.2,2.4,4,5},
 {"Container",-15.6,-38.6,2.45,6.1,2.6},
}
local PLATZ={Quad={-19.3,-12.3,-1.5708},Pickup={-28.4,-36,0},Van={-23.9,-36,0},Truck={-19.4,-35.5,0},TruckBig={46.4,30,0},Abhol={46.4,-26,0}}
local RUECK={Quad=20,Pickup=18,Van=17,Truck=15,TruckBig=13} -- back aus WMRigs
-- n Name, k Fahrzeug, s Start der Hinterachse, l Lenkschritte {Schritt m, Kruemmung 1/m, Folge}, x abgestellte Fremde, r erlaubte Rueckwaertsstuecke, b Platz des Aufliegers, frei leerer Stellplatz
local FAHRTEN={
 {n="Quad: Tor nach Stellplatz",k="Quad",s={24,-57,1.5708},l={{.6,.332395,"c16eece3c3aacbceeccec10aabac7bae4daabc4dc6eec10dcecdc7dec3a4cdede"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Quad: Stellplatz nach Tor",k="Quad",s={-19.92,-12.3,0},l={{.6,.332395,"cba3cac5dec9ec3eccdc3dc6a3c3a3c6ac8deaccdec4dc6bac5e3c5ac7dbca3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Quad: Tor nach Wenden, zurueck zum Tor",k="Quad",s={24,-57,1.5708},l={{.6,.41446,"acacaccde13deeceebcecaa"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Pickup: Tor nach Stellplatz",k="Pickup",s={24,-57,1.5708},l={{.9,.126591,"edeecde4c4edeecde5c6bac5baabc12baabac4a4ba3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Pickup: Stellplatz nach Tor",k="Pickup",s={-28.4,-37.8,1.5708},l={{.9,.126591,"cbca3ba5bdccdec4baba5cde3cbaaba5cabaac5bbcac6bc5dedeec4dac5abaccab"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Pickup: Tor nach Wenden, zurueck zum Tor",k="Pickup",s={24,-57,1.5708},l={{.9,.158763,"a6caae31dedc5ec3a3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Van: Tor nach Stellplatz",k="Van",s={24,-57,1.5708},l={{.9,.130208,"e4dc3de3cceedecdede3c6bac5aac7ba4deda5cacaaba"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Van: Stellplatz nach Tor",k="Van",s={-23.9,-37.75,1.5708},l={{.9,.130208,"ac4a3ccbac4ba4ccaacabdc6baca3ca4bc5b3c15deec11baca3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Van: Tor nach Wenden, zurueck zum Tor",k="Van",s={24,-57,1.5708},l={{.9,.163299,"a6bace24de8ccdc3aacaab"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Van: Tor nach Paletten Halle 1",k="Van",s={24,-57,1.5708},l={{.9,.130208,"ce4c11e3c10babc3abacca3c3dec3eec3ec10ba4ccbceedc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Van: Paletten nach Tor",k="Van",s={-1.6,8.25,1.5708},l={{.9,.130208,"ac4aaca11c10dc21a12c5bac11a3c7d4ccdc3dc15aac4aacaacabc3bc6de3ce4"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Lkw: Tor nach Stellplatz",k="Truck",s={24,-57,1.5708},l={{.9,.124249,"edeecdeeccdeedcecedede3dec7aabcedccbcbabaabaabaabaacababacc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Lkw: Stellplatz nach Tor",k="Truck",s={-19.4,-37.8,1.5708},l={{.91608,.099071,"cceedca3bababbaabababaabababacca4babbaabacbabc5aaccbceccaaccdedeecdec9bcababaac"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Lkw: Tor nach Wenden, zurueck zum Tor",k="Truck",s={24,-57,1.5708},l={{.9,.115589,"aba3c3ac20dc5ecec3ec3e3deece13c3bac5aabcdcde11de3ccecec13dccde5c4e5c6baacaabcba3bbc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Lkw: Tor nach Paletten Halle 1",k="Truck",s={24,-57,1.5708},l={{.91608,.099071,"cceedec4dedededdeceeccbacabababaab3c9edec8badc3aababaac8"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Lkw: Paletten nach Tor",k="Truck",s={-1.6,7.7,1.5708},l={{.9,.115589,"accbaccaaca9caac23dedca12ba4c28aabccac16ec3ac8baaba3c5eedde4cc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Sattelzug: Tor nach Stellplatz",k="TruckBig",s={24,-56,1.5708},l={{.9,.147008,"cba3cacec16a5e3ddceec11d3ccdc5dc36ac7"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0,b={46.4,30,0}},
 {n="Sattelzug: Stellplatz nach Tor",k="TruckBig",s={46.4,32.75,1.5708},l={{.9,.147008,"eec14e5de4c6ac3dc7dc6dc6de5ddeecde5c3bbcbc3bc12dac11dc5bc6dc15e3c3eccdcbcbac4dc16dec3dc7a3caabc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Sattelzug: Tor nach Wenden, zurueck zum Tor",k="TruckBig",s={24,-56,1.5708},l={{.9,.171519,"ec3ec4aac3a26bccabe3dceedccde"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Sattelzug: Tor nach Dock 1",k="TruckBig",s={24,-56,1.5708},l={{.9,.147008,"c5ba3bc4eede11cedeedeaa"}},x={},r=0,b={18.85,-34.2,1.5708}},
 {n="Sattelzug: Tor nach Dock 1, Nachbar belegt",k="TruckBig",s={24,-56,1.5708},l={{.9,.147008,"ccede9cdba24baee"}},x={{"Lieferwagen","Truck",30.5,-34.2,1.5708}},r=0,b={18.85,-34.2,1.5708}},
 {n="Sattelzug: Tor nach Dock 2",k="TruckBig",s={24,-56,1.5708},l={{.9,.147008,"c8ededcaba3ca10ccabdcb"}},x={},r=0,b={31.85,-34.2,1.5708}},
 {n="Sattelzug: Tor nach Dock 2, Nachbar belegt",k="TruckBig",s={24,-56,1.5708},l={{.9,.147008,"ca11c3beece6de4de12cdcac"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0,b={31.85,-34.2,1.5708}},
 {n="Sattelzug: Dock 1 nach Tor, Dock 2 belegt",k="TruckBig",s={16.1,-34.2,3.1416},l={{.9,.171519,"e15ceeccdeccaaca3c3ba4cd"}},x={{"Lieferwagen","Truck",33.2,-34.2,-1.5708}},r=0},
 {n="Sattelzug: Dock 2 nach Tor, Dock 1 belegt",k="TruckBig",s={34.6,-34.2,0},l={{.9,.147008,"aba12ba10c4e8cdeec4e"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Sattelzug: Tor nach Dock 2 (Blick West), Dock 1 belegt",k="TruckBig",s={24,-56,1.5708},l={{.9,.147008,"ca13ce9cece9de4dde3caa"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0,b={31.85,-34.2,1.5708}},
 {n="Sattelzug: Dock 2 (Blick West) nach Tor, Dock 1 belegt",k="TruckBig",s={29.1,-34.2,3.1416},l={{.9,.123827,"CBBe4cceedeede3ccdeddeccdc4aac3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=1},
 {n="Abhol-Lkw: Tor nach Platz",k="Truck",s={24,-57,1.5708},l={{.91608,.099071,"ccaabaccbabac18bacdedededcdeedeededcdeedededeedededec3dec6dedecede7deededcededc6ecec4eeccedec9dedcedcededeedededecdededeede3d4cec8b"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0,frei="Abhol"},
 {n="Abhol-Lkw: Platz nach Tor",k="Truck",s={46.4,-28.3,1.5708},l={{.91608,.099071,"eedcaaccdedededede5de3c13eccdcededeededede4deeccdec13dedededcedeeddceedec7baba5bacba"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0,frei="Abhol"},
 {n="Quad: Ring rechts herum",k="Quad",s={24,-57,1.5708},l={{.6,.332395,"c24bacacaabaceec7debaac9de3c3eec4bc26aaccdc4bcee"},{.6,.332395,"c27dedccacac14aac6eec14e3c4ecceec7eedc8bc3bc22decbc9acc"},{.6,.332395,"e4ce3cdccdcddc14ac4aac10aac3bac7ac15dc3deabbcbccbc19e3ccecec3e3c5"},{.6,.332395,"c19eeccbac8eec4ec6bac4ac4dc6dccaac13e3cceec4aac3dec5ebae3ccddc17"},{.6,.332395,"c5ac9aace3c7ec7aac3a3c4aac6a"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Quad: Ring links herum",k="Quad",s={24,-57,1.5708},l={{.6,.332395,"eceec8ece3c4ec35"},{.6,.332395,"c8bacabc14dec5ec4aaccaca3cbcbccbc26e3c3eec3ec5ac3ac3a4c26"},{.6,.332395,"c4ba3ccdc6aac18bc4accbcbc6bc20deec4dec6ec3ed3c4dc10dedecdba4ba6"},{.6,.332395,"caac6ddccdc17dc8bc16aac4baba3c6aaccdec16bc31dc12"},{.6,.332395,"c19ac8bac5dec4dc22aac4eccbac4bacdec6baccac7e3cce"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Pickup: Ring rechts herum",k="Pickup",s={24,-57,1.5708},l={{.9,.126591,"cba3c19baacaaccadede3c3eedeec14bcac7"},{.9,.126591,"dc3eec3bc7ac6abad3cdc14e4deedecce4ccddeec12dc7aac9"},{.9,.126591,"dedeac4bc4bc12bc6ba3de4de5de3deeceec21bc16"},{.9,.126591,"c7dec19de4dec4bc4baacab3c7e3cec3de5cdcddc3dceeccb"},{.9,.126591,"c10acbccec7aaba5caba4c3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Pickup: Ring links herum",k="Pickup",s={24,-57,1.5708},l={{.9,.126591,"edeede5deccec3eedc3ece3ccabaabbc3"},{.9,.126591,"c9ba3cbac9aaba3bbc4bbc9deedeeceec6ba3ba5c5dcec6"},{.9,.126591,"c4bc12abacdedc9e4ba4baaba7bcbbccbbac8bac3ddeec11bbc6"},{.9,.147697,"c37aba6caababbc28ec8baec4"},{.9,.126591,"c13bc27ba3c4baccaccbab4c4e5cedcee"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Van: Ring rechts herum",k="Van",s={24,-57,1.5708},l={{.9,.130208,"ca4c22baac6deeccdedec8dcec15"},{.9,.130208,"ecac9a3eedebcac3dc20edecde8ccddceec9eecbcaca3c4eceec4"},{.9,.130208,"c8bc4bc19bbc7eece9ddede3c4babc26aad"},{.9,.130208,"c3dec20e3ceece3c3eec3ebaaca4bbacbbc6de3ceddccededeec3eedea"},{.9,.130208,"c6aac6dec4dea6baca3ba3c3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Van: Ring links herum",k="Van",s={24,-57,1.5708},l={{.9,.130208,"e4ddece3cedcdeec3dccecceedc3aabac3"},{.9,.130208,"bc4babacbacbcacbaca3cbbc11deedc3dceedc3dedc6a7bcbba4c3edeecce"},{.9,.130208,"baabaceecec3bc28a11cbcbbcac22a3bceedeccdc3"},{.9,.130208,"cbc35a12babc22ec5dc8badc4"},{.9,.130208,"c5aabc3deccdccdc17ac11a4ccda3baac3de4ce5c"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Lkw: Ring rechts herum",k="Truck",s={24,-57,1.5708},l={{.91608,.099071,"ccaabac11bababababaadeedededec5decdededc19ee"},{.9,.115589,"bac8dedc5aac3bc5bac6dc7e8ce5ddcddccde3c5bac8aac7deed"},{.9,.115589,"c5bcbc5bc3baccdec11ba3de13ded3e3c5bcac23ec5"},{.91608,.099071,"c12abacbdcdccec14dc11edededeedededeededdeedec14bac11"},{.91608,.099071,"c4dedededc3aacbababaabababababaccbaabca"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Lkw: Ring links herum",k="Truck",s={24,-57,1.5708},l={{.9,.115589,"ede9cddecececddcece3cb3acbccbab"},{.9,.115589,"c4bac7decec14ba4ca7bacbbcbc3bc5babc10dec25"},{.9,.115589,"bc12bc7dceedccecaabcceeba3ba9bba3bccbc26ec10"},{.9,.115589,"c6bc5bc8deec3bcbcbcca8ccaaba5c5bc24dc15"},{.91608,.099071,"c11bc28baababccababababaccabddeede4deded"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Sattelzug: Ring rechts herum",k="TruckBig",s={24,-56,1.5708},l={{.9,.147008,"cba3cacec16a5e3ddceec5eecdeeccbabac7dc8"},{.9,.147008,"c8dccdeecaac13aaccbc3e3ca3ce4de4deedec3dccdcdc17e3acbcaac4"},{.9,.147008,"c4ec10bc13a3ccecdcdc3ece8cecdeceec9bcbc27"},{.9,.147008,"c6dc32bdc5bacbdcce3ce4deedcededdc21bc9"},{.9,.147008,"c13e4cca5caacabcabaacaabcaac3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Sattelzug: Ring links herum",k="TruckBig",s={24,-56,1.5708},l={{.9,.147008,"eece3ceececcde4c6ecdeecababcb3cc"},{.9,.147008,"c10dc21a3cbca3baabaac4bc50"},{.9,.147008,"c10aacaec3ec4dc3dedeecda3cbacacca7cabcbcacac7bac3deec21bc"},{.9,.147008,"c23eecbcbc3bcbccaacca5cabaabc5babaac3decdc6eecdc3eccbaac7dc4"},{.9,.147008,"c3bc17badec17aac4aacca4c6ec3ecedce4dcc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Lkw nach O von N nach N",k="Truck",s={-43.7,31.65,-1.5708},l={{.91608,.099071,"eededede4dece4dc4deec16dedeeddeededede3dcd"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Lkw nach O von N nach S",k="Truck",s={-43.7,31.65,-1.5708},l={{.91608,.099071,"eededede4deecdeddeccdeedeedcedda3cbbcbaabababababaaba4bbcbb"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Lkw nach O von S nach N",k="Truck",s={-43.7,9.65,1.5708},l={{.91608,.099071,"aabababa3caba5ccbbccbccbababaadeeccdeeceede3ceedede4d3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Lkw nach O von S nach S",k="Truck",s={-43.7,9.65,1.5708},l={{.91608,.099071,"aabababa4baabababc7bbccbac10baababababababbaab4"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Lkw nach W von N nach N",k="Truck",s={.1,31.65,-1.5708},l={{.91608,.099071,"aabababa4baababac3bcbcaac15babaacca3caaba3bbac"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Lkw nach W von N nach S",k="Truck",s={.1,31.65,-1.5708},l={{.91608,.099071,"aabababa4cba3babcbbccbccbcababac4dededededededeedede3deec"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Lkw nach W von S nach N",k="Truck",s={.1,9.65,1.5708},l={{.91608,.099071,"eededede4cde4dceccddc4dc6edc5aababababa5baabb"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Lkw nach W von S nach S",k="Truck",s={.1,9.65,1.5708},l={{.91608,.099071,"eededede4deedecd3cddeedec7babc6de4dedededece3dd"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Sattelzug nach O von N nach N",k="TruckBig",s={-43.7,33.65,-1.5708},l={{.9,.147008,"cce3cec3e5cdbdeddec17a3ce4deccdde5ddcdcdc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Sattelzug nach O von N nach S",k="TruckBig",s={-43.7,33.65,-1.5708},l={{.9,.147008,"cce3cedeccbeddc3eedecce5c4acaccbcbc7ba5ba3dcab3ccbaacc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Sattelzug nach O von S nach N",k="TruckBig",s={-43.7,7.65,1.5708},l={{.9,.147008,"c4ba5c3ea6c3bc3bc5bc10a3ce5de6dececec3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Sattelzug nach O von S nach S",k="TruckBig",s={-43.7,7.65,1.5708},l={{.9,.147008,"c4baca5caaca4c3babde4ccbdecbc3bbabcdccba3caba3baaccbbcac3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Sattelzug nach W von N nach N",k="TruckBig",s={.1,33.65,-1.5708},l={{.9,.147008,"ccaabacac3a5c3baca3c3dec20aacba8cbcd"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Sattelzug nach W von N nach S",k="TruckBig",s={.1,33.65,-1.5708},l={{.9,.147008,"ccaabacac6a4bacbbccbc7bc7aca3e10ace6ceccb"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Sattelzug nach W von S nach N",k="TruckBig",s={.1,7.65,1.5708},l={{.9,.147008,"c4eececceecce4ddec5dc5dc18aacaba3ca3baabce"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Sattelzug nach W von S nach S",k="TruckBig",s={.1,7.65,1.5708},l={{.9,.147008,"c5eecede9c9dc7bc4bcca3dede3dcde7ce3ca"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Lkw nach O von N nach N",k="Truck",s={.1,32.7,-1.5708},l={{.9,.115589,"cede10c3e3cec11ba3deccdde6ce4ddeedcecc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Lkw nach O von N nach S",k="Truck",s={.1,32.7,-1.5708},l={{.9,.115589,"cede3dde3ce3d4cdccdc4dc7dec6ba15bc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Lkw nach O von S nach N",k="Truck",s={.1,10.7,1.5708},l={{.9,.115589,"ccba10cab4abc16ba3de15ddcdc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Lkw nach O von S nach S",k="Truck",s={.1,10.7,1.5708},l={{.9,.115589,"ccba11bcbaac3ac23a5ca4ba5bc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Lkw nach W von N nach N",k="Truck",s={42.4,32.7,-1.5708},l={{.9,.115589,"cba14bc3bc16deeda10ca4b4"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Lkw nach W von N nach S",k="Truck",s={42.4,32.7,-1.5708},l={{.9,.115589,"cba3ca5ca3bbaccbccbcca4bcd3edc5ecce10cdeecdcdc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Lkw nach W von S nach N",k="Truck",s={42.4,10.7,1.5708},l={{.9,.115589,"ccede9cedeccddccdc5dc4dec5bacca10cab4"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Lkw nach W von S nach S",k="Truck",s={42.4,10.7,1.5708},l={{.9,.115589,"ccede13c13dcdc6baade11dded3cdd"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Sattelzug nach O von N nach N",k="TruckBig",s={.1,34.7,-1.5708},l={{.9,.147008,"c4eecdecce6dcddccec21de4c3bade3de4deeca"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Sattelzug nach O von N nach S",k="TruckBig",s={.1,34.7,-1.5708},l={{.9,.147008,"c4eecdecce6dcddccdc7dc11e3ca5ca3ca6cbbaadd"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Sattelzug nach O von S nach N",k="TruckBig",s={.1,8.7,1.5708},l={{.9,.147008,"c3eeba11cb3ccbc6bc20e3ccde5ce6ba"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Sattelzug nach O von S nach S",k="TruckBig",s={.1,8.7,1.5708},l={{.9,.147008,"c3eeba12b3c27ba3cdeca11c4"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Sattelzug nach W von N nach N",k="TruckBig",s={42.4,34.7,-1.5708},l={{.9,.147008,"c5ba4cba4cb3cbccbac4babcddcdce3deacaacaaba6cbabbcbaabdc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Sattelzug nach W von N nach S",k="TruckBig",s={42.4,34.7,-1.5708},l={{.9,.147008,"c4a3ccacba5ccbba3c4bccec4dc3dc9e3de7cdce3ccbc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Sattelzug nach W von S nach N",k="TruckBig",s={42.4,8.7,1.5708},l={{.9,.147008,"abade6dedeceed4c3dc6dc12e3ca4ba7babcbcbacc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Sattelzug nach W von S nach S",k="TruckBig",s={42.4,8.7,1.5708},l={{.9,.147008,"baade9cceecdde3c7dc3bccbcba4ceec3e10ceececec5"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Lkw nach O von N nach N",k="Truck",s={.1,1.8,-1.5708},l={{.9,.115589,"cede10c3e3dc16dc7e6ceceede5c"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Lkw nach O von N nach S",k="Truck",s={.1,1.8,-1.5708},l={{.9,.115589,"cede3dde3ce4cddcdcdc5dc6dec6ba13bacb"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Lkw nach O von S nach N",k="Truck",s={6.5,-20.2,1.5708},l={{.9,.115589,"cbca8baabacbbcbcbc5bc5dcabe11ce4c"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Lkw nach O von S nach S",k="Truck",s={6.5,-20.2,1.5708},l={{.9,.115589,"cbca12bc3bccbbac9abccba6ccaba3bbc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Lkw nach W von N nach N",k="Truck",s={42.4,1.8,-1.5708},l={{.9,.115589,"cba14ccaaccdccdc3deec5ecba3ca4ca7b4cb"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Lkw nach W von N nach S",k="Truck",s={42.4,1.8,-1.5708},l={{.9,.115589,"cba3ca7cabbaccbccbc5aabbadeece12ce3de"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Lkw nach W von S nach N",k="Truck",s={42.4,-20.2,1.5708},l={{.9,.115589,"ecde5ce6c3dcddc3dc3dc7deddba9ca4b4"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Lkw nach W von S nach S",k="Truck",s={42.4,-20.2,1.5708},l={{.9,.115589,"ecde13c9eec3ba3deece9de4cc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Sattelzug nach O von N nach N",k="TruckBig",s={.1,3.8,-1.5708},l={{.9,.147008,"c4eeccedeedce4dcdcdc4ec9eebcbbc3bc3ecce4de5deccb"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Sattelzug nach O von N nach S",k="TruckBig",s={.1,3.8,-1.5708},l={{.9,.147008,"c4eeccedeedce4dcdcdc7dc9bcdeeac3a3ca9bbaccbd"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Sattelzug nach O von S nach N",k="TruckBig",s={6.5,-22.2,1.5708},l={{.9,.147008,"eecea11bcab3ac17dc4deedcce3de7ba"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Sattelzug nach O von S nach S",k="TruckBig",s={6.5,-22.2,1.5708},l={{.9,.147008,"ec4bba9babccbac20bacbaaca5baaccbd"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Sattelzug nach W von N nach N",k="TruckBig",s={42.4,3.8,-1.5708},l={{.9,.147008,"c5ba6cacaacaacac13dc8eeca5ca5babcbaac3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Sattelzug nach W von N nach S",k="TruckBig",s={42.4,3.8,-1.5708},l={{.9,.147008,"c5acca8bbcbbccbc7bc7aabe6ceede9cac"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Sattelzug nach W von S nach N",k="TruckBig",s={42.4,-22.2,1.5708},l={{.9,.147008,"c5e4cce5cd3cdccdc5dc7e3ccabacbaacca7b3cbcac3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Sattelzug nach W von S nach S",k="TruckBig",s={42.4,-22.2,1.5708},l={{.9,.147008,"c5e3ce4cdded3eec16a3e7de3deecce3ba"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Lkw nach O von N nach N",k="Truck",s={-43.7,-7.7,-1.5708},l={{.91608,.099071,"eededede4deedededc3edc3ec14deededceddeededeede3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Lkw nach O von N nach S",k="Truck",s={-43.7,-7.7,-1.5708},l={{.91608,.099071,"eededec3dededdeceededec3dedededec7ec3dcaabaabababababaababa4baba"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Lkw nach O von S nach N",k="Truck",s={-43.7,-29.7,1.5708},l={{.91608,.099071,"aabababa3caba5c3bbcbc4bababaadeededededededeededededed"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Lkw nach O von S nach S",k="Truck",s={-43.7,-29.7,1.5708},l={{.91608,.099071,"aabababa4bacba3cbbcbabc25aabaababababababaacba"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Lkw nach W von N nach N",k="Truck",s={.1,-7.7,-1.5708},l={{.91608,.099071,"aabababa4baba3c3aabac14bc4abaabacbabababbaabb"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Lkw nach W von N nach S",k="Truck",s={.1,-7.7,-1.5708},l={{.91608,.099071,"aabababa4ca4bbc11aabababacdededededededeedede4d"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Lkw nach W von S nach N",k="Truck",s={6.5,-29.7,1.5708},l={{.91608,.099071,"eedededeeceedeedeedcddccdccdc4edec5babc4ac3babababaababa4b"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Lkw nach W von S nach S",k="Truck",s={6.5,-29.7,1.5708},l={{.91608,.099071,"eededede4deeddeedc3dc3ddec18dedeedeccdecdedecdeedd"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Sattelzug nach O von N nach N",k="TruckBig",s={-43.7,-5.7,-1.5708},l={{.9,.147008,"ccedceece6c3edec26e3c3dce9ab"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Sattelzug nach O von N nach S",k="TruckBig",s={-43.7,-5.7,-1.5708},l={{.9,.147008,"cce3ce3ceac4dec5e3dec6d3ccbc8deecabca5cbba5cacbabc4"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Sattelzug nach O von S nach N",k="TruckBig",s={-43.7,-31.7,1.5708},l={{.9,.147008,"cbacaacaac4bcbcaabbaccbccbc5bc17e13cca"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Sattelzug nach O von S nach S",k="TruckBig",s={-43.7,-31.7,1.5708},l={{.9,.147008,"cbacaacaabaabacabcac7aacecceec13eeccda8cba3bcba3bc3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Sattelzug nach W von N nach N",k="TruckBig",s={.1,-5.7,-1.5708},l={{.9,.147008,"ccaaccaba4cbabaabc27babbacbcba3bba4ce"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Sattelzug nach W von N nach S",k="TruckBig",s={.1,-5.7,-1.5708},l={{.9,.147008,"ccaabacbac5a4cac4ac16baccbade5cde3cde4cda"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Sattelzug nach W von S nach N",k="TruckBig",s={6.5,-31.7,1.5708},l={{.9,.147008,"ec5eec4eece5dec4dc31a3cbba4cabaac3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Sattelzug nach W von S nach S",k="TruckBig",s={6.5,-31.7,1.5708},l={{.9,.147008,"ec7e7ceceecdccec5e3c6eac3ba3c3a4ce5dce3de7cca"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Quad nach O von N nach S",k="Quad",s={-43.7,31.65,-1.5708},l={{.6,.332395,"e4cbc7dec19eddcdc5dc13bc3dc10a3cbaac8a"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Quad nach O von S nach N",k="Quad",s={-43.7,9.65,1.5708},l={{.6,.332395,"babc3bac6baac6ac6eec5eaabbccbc3bc21eedc3de3c8e"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Quad nach W von N nach S",k="Quad",s={.1,31.65,-1.5708},l={{.6,.332395,"abaac8bac20aac3bc4bc13dc4bc9e3c4ecdeec5"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Quad nach W von S nach N",k="Quad",s={.1,9.65,1.5708},l={{.6,.332395,"ccdeec4deec21eddcdc5dc25aac5bcabc6aaca"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Pickup nach O von N nach S",k="Pickup",s={-43.7,31.65,-1.5708},l={{.9,.126591,"edeeddccdecece4dcddcdccdc10dcce3da3ba4baaba4b3c"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Pickup nach O von S nach N",k="Pickup",s={-43.7,9.65,1.5708},l={{.9,.126591,"ccba3bacabbaaca3ccbccbccbc9bc10e4cde7cd"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Pickup nach W von N nach S",k="Pickup",s={.1,31.65,-1.5708},l={{.9,.126591,"a4bbcacca3c3bab4cbc3bc9bc5aae6de5cdeec"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Pickup nach W von S nach N",k="Pickup",s={.1,9.65,1.5708},l={{.9,.126591,"cce5cce3cceedecddcdc3dc10dc10a4ba4caabac"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Van nach O von N nach S",k="Van",s={-43.7,31.65,-1.5708},l={{.9,.130208,"e4c3e3dc4e3d3cdccdc5dc8e3daaba12bcaa"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Van nach O von S nach N",k="Van",s={-43.7,9.65,1.5708},l={{.9,.130208,"ccbabaabcbaababab4cbcac23e5dcde3ceed"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Van nach W von N nach S",k="Van",s={.1,31.65,-1.5708},l={{.9,.130208,"a4bcbac3abcbbaab3cbcbc7bc15e10cede"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 1/3 Van nach W von S nach N",k="Van",s={.1,9.65,1.5708},l={{.9,.130208,"cce4ceceeddcdeecd3cdccdc4dc17a6caabcabab"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Quad nach O von N nach S",k="Quad",s={.1,32.7,-1.5708},l={{.6,.332395,"cce3c11ec7eedcddc5dc6bcdc5bcdc5bcdc5bcdc3baac4aaca3c6"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Quad nach O von S nach N",k="Quad",s={.1,10.7,1.5708},l={{.6,.332395,"c5a3c5baac11bac11bc3bc25eecddcce3c7dec"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Quad nach W von N nach S",k="Quad",s={42.4,32.7,-1.5708},l={{.6,.332395,"ccaaccac5aac15aac3bc3bc4dcbc5dcbc5dcbc5dc6de3dec3dcececc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Quad nach W von S nach N",k="Quad",s={42.4,10.7,1.5708},l={{.6,.332395,"c3eec7e3c12dedccdc3dc33a3cdc6aca4bc4"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Pickup nach O von N nach S",k="Pickup",s={.1,32.7,-1.5708},l={{.9,.126591,"cceededeece4d6bdccdc9dc4e3baba5ba5baac4"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Pickup nach O von S nach N",k="Pickup",s={.1,10.7,1.5708},l={{.9,.126591,"ccba4baca3babacbcbc3bc9bccaacadede5de3de3d3cd"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Pickup nach W von N nach S",k="Pickup",s={42.4,32.7,-1.5708},l={{.9,.126591,"ba3bcca4cabacbacbcbc3bc5aba3deeccedce4deece3ced5c"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Pickup nach W von S nach N",k="Pickup",s={42.4,10.7,1.5708},l={{.9,.126591,"ccedeede4cdeedeccdcdccdc9dc6deba5ba5bacbbc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Van nach O von N nach S",k="Van",s={.1,32.7,-1.5708},l={{.9,.130208,"cce3ce3cde3decddcdcdc7dc9e3baba6ca6baabc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Van nach O von S nach N",k="Van",s={.1,10.7,1.5708},l={{.9,.130208,"c4a7ba3b3cbccbc6bc8a3beede6ce3deed4c"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Van nach W von N nach S",k="Van",s={42.4,32.7,-1.5708},l={{.9,.130208,"ca4bcbaabcca3b3cbccbc6bc8a3dede10dedeecc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Halle 4/2 Van nach W von S nach N",k="Van",s={42.4,10.7,1.5708},l={{.9,.130208,"c3e4ce6cecddcdcdc7dc16a12c3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Quad nach O von N nach S",k="Quad",s={.1,1.8,-1.5708},l={{.6,.332395,"cce3c14ececec3dcddc4dc34a3c6aac3aabcdc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Quad nach O von S nach N",k="Quad",s={6.5,-20.2,1.5708},l={{.6,.332395,"ccacac5bbc5abac6bbcbbc4bc24eec3e3c3dc5dec"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Quad nach W von N nach S",k="Quad",s={42.4,1.8,-1.5708},l={{.6,.332395,"ccaaccac5a3c5bacdec8dccaaeccbcbc4bc11eec4edeedec8"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Quad nach W von S nach N",k="Quad",s={42.4,-20.2,1.5708},l={{.6,.332395,"ceeccec11deec8decdc5dc32a3c7aabac3dacc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Pickup nach O von N nach S",k="Pickup",s={.1,1.8,-1.5708},l={{.9,.126591,"cceedede3ce3ddecdcdc3dc9dc6deba5ba5bca3c"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Pickup nach O von S nach N",k="Pickup",s={6.5,-20.2,1.5708},l={{.9,.126591,"c3a6ca5bbcbcbc3bc10bc3e4de5deecc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Pickup nach W von N nach S",k="Pickup",s={42.4,1.8,-1.5708},l={{.9,.126591,"cba3cbca7bbcbcbc3bc5abaacdede5de5deeccdee"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Pickup nach W von S nach N",k="Pickup",s={42.4,-20.2,1.5708},l={{.9,.126591,"ccedeedece6ddcdcddecbc15ddcca5baabababab3c"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Van nach O von N nach S",k="Van",s={.1,1.8,-1.5708},l={{.9,.130208,"cce4ce3dcdeedecdcdcdc7dc15a5ca8b"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Van nach O von S nach N",k="Van",s={6.5,-20.2,1.5708},l={{.9,.130208,"c3a8cacab4cbccbc5bc9e5cece6cc"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Van nach W von N nach S",k="Van",s={42.4,1.8,-1.5708},l={{.9,.130208,"ca4bcbaabda3b4cbccbc6bc4babe13de3d"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse Lager/Halle 4 Van nach W von S nach N",k="Van",s={42.4,-20.2,1.5708},l={{.9,.130208,"e4ccececeece3cdcdcdcdc6dc14a8bbabacb"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Quad nach O von N nach S",k="Quad",s={-43.7,-7.7,-1.5708},l={{.6,.332395,"ecdeec4dec6bcdc9bdc4bedecec12dc23ac3bac4ac4baac3aac3"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Quad nach O von S nach N",k="Quad",s={-43.7,-29.7,1.5708},l={{.6,.332395,"acba3cac11ac9eec6bc5abbcbc5bc15e3c7eec4ee"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Quad nach W von N nach S",k="Quad",s={.1,-7.7,-1.5708},l={{.6,.332395,"ba3c4ac16ac6ec7bbc4aac5bc9aac5e3cec3eeceeccaadee"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Quad nach W von S nach N",k="Quad",s={6.5,-29.7,1.5708},l={{.6,.332395,"dcdec3eccdcdeec6ec8bc4ac8dcdcdcdc4dc20bc3baccacbc4bac4ba"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Pickup nach O von N nach S",k="Pickup",s={-43.7,-7.7,-1.5708},l={{.9,.126591,"edeecdeeccbccedceecdeedc6de4dc7babaaccdccedcaca4ba5baaba"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Pickup nach O von S nach N",k="Pickup",s={-43.7,-29.7,1.5708},l={{.9,.126591,"abaabbccbcca6bbcbcbccbc10bc10e4dece4deed"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Pickup nach W von N nach S",k="Pickup",s={.1,-7.7,-1.5708},l={{.9,.126591,"a5dbac3a3cab3c11deda5bcaadeeccde4de5dee"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Pickup nach W von S nach N",k="Pickup",s={6.5,-29.7,1.5708},l={{.9,.126591,"eccde3c3ede3deed3ccdc11dc18aacaabaca4cabb"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Van nach O von N nach S",k="Van",s={-43.7,-7.7,-1.5708},l={{.9,.130208,"e4c5e3c5e6dec8baddc15bac4a10bba"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Van nach O von S nach N",k="Van",s={-43.7,-29.7,1.5708},l={{.9,.130208,"a6c6a3cacbbac3bcbc7bc11e3ceecce7"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Van nach W von N nach S",k="Van",s={.1,-7.7,-1.5708},l={{.9,.130208,"a4cacbc3ba4bbcca3c3dec3e3ccbaacbabc5de11c"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
 {n="Gasse vor Halle 1 Van nach W von S nach N",k="Van",s={6.5,-29.7,1.5708},l={{.9,.130208,"ec3e4c4e7dcdc6dc27a5cca6ba"}},x={{"Lieferwagen","Truck",17.5,-34.2,1.5708}},r=0},
}
-- KERN: reine Zahlen in Metern, x Ost, y Nord, Winkel gegen den Uhrzeigersinn ab Ost. Ohne Roblox pruefbar.
local WAGEN={ -- vorn, hinten, Breite mit Spiegeln, halber Radstand; TruckBig ist die Zugmaschine, dazu der Auflieger
 Quad={f=1.163,r=1.062,b=1.25,ax=.62,quer=3},Pickup={f=2.902,r=2.798,b=2.344,ax=1.8,quer=3},Van={f=2.688,r=3.11,b=2.19,ax=1.75,quer=3},
 Truck={f=3.065,r=4.412,b=2.536,ax=2.3,quer=2.2},TruckBig={f=2.849,r=2.05,b=2.636,ax=1.55,quer=2.2,t={f=3.955,r=4.05,b=2.4}}}
local TEMPO,ZURUECK,LANGSAM,BREMSE=7.8,2.2,1,2.4 -- m/s und m/s2: hoechstens 28 Studs/s, rueckwaerts 8
-- Weg aus den Lenkschritten: a bis e = voll rechts bis voll links, Grossbuchstabe = rueckwaerts, Zahl = Wiederholung.
local function weg(trip)
 local x,y,th=trip.s[1],trip.s[2],trip.s[3]
 local segs,seg={},nil
 for _,leg in trip.l do
  for c,n in leg[3]:gmatch("(%a)(%d*)") do
   local dir=if c==c:lower() then 1 else -1
   local k=(c:lower():byte()-99)/2*leg[2]
   if not seg or seg.dir~=dir then
    seg={dir=dir,p={{x=x,y=y,s=0,k=k}}}
    table.insert(segs,seg)
   end
   for _=1,tonumber(n) or 1 do
    for _=1,3 do
     local h=dir*leg[1]/3
     x+=h*math.cos(th) y+=h*math.sin(th) th+=h*k
    end
    local a=seg.p[#seg.p]
    table.insert(seg.p,{x=x,y=y,s=a.s+leg[1],k=k})
    a.k=if math.abs(k)>math.abs(a.k) then k else a.k
   end
  end
 end
 seg.ende=th
 return segs,{x=x,y=y,th=th}
end
-- Ein Schritt am Steuer: Kruemmung und Tempo zum Folgen, Rest des Stuecks und Abstand zur Linie. x,y ist die Hinterachse.
local function lenke(seg,m,x,y,th,v,quer)
 local p=seg.p
 m.i=m.i or 1
 local a,b,t
 while true do
  a,b=p[m.i],p[m.i+1]
  local dx,dy=b.x-a.x,b.y-a.y
  t=((x-a.x)*dx+(y-a.y)*dy)/(dx*dx+dy*dy)
  if t<1 or m.i>=#p-1 then break end
  m.i+=1
 end
 local len=b.s-a.s
 local ab=math.abs((b.x-a.x)*(y-a.y)-(b.y-a.y)*(x-a.x))/len
 local at=a.s+math.max(t,0)*len
 local rest=p[#p].s-at
 local far=at+math.clamp(1.5+.3*math.abs(v),1.6,4)
 local j=m.i
 while j<#p-1 and p[j+1].s<far do j+=1 end
 a,b=p[j],p[j+1]
 local u=(far-a.s)/(b.s-a.s) -- hinter dem Ende geht es gerade weiter
 local gx,gy=a.x+(b.x-a.x)*u-x,a.y+(b.y-a.y)*u-y
 local ly=-gx*math.sin(th)+gy*math.cos(th)
 local k=2*ly/(gx*gx+gy*gy)
 local tempo=if seg.dir>0 then TEMPO else ZURUECK
 for n=m.i,#p do
  local d=math.max(p[n].s-at,0)
  if d>16 then break end
  tempo=math.min(tempo,math.sqrt(quer/math.max(math.abs(p[n].k),.01)+2*BREMSE*math.max(d-1,0)))
 end
 tempo=math.min(tempo,math.sqrt(LANGSAM^2+2*BREMSE*math.max(rest-.6,0)))
 return k,tempo,rest,ab
end
local function ecken(x,y,a,f,r,b)
 local c,s=math.cos(a),math.sin(a)
 local function e(u,w) return {x+u*c-w*s,y+u*s+w*c} end
 return {e(f,b/2),e(-r,b/2),e(-r,-b/2),e(f,-b/2)}
end
local function strecke(p,a,b)
 local dx,dy=b[1]-a[1],b[2]-a[2]
 local t=math.clamp(((p[1]-a[1])*dx+(p[2]-a[2])*dy)/(dx*dx+dy*dy),0,1)
 return math.sqrt((a[1]+dx*t-p[1])^2+(a[2]+dy*t-p[2])^2)
end
-- Abstand zweier Vierecke, 0 bei Ueberschneidung.
local function abstand(A,B)
 local getrennt=false
 for _,P in {A,B} do
  for i=1,4 do
   local a,b=P[i],P[i%4+1]
   local nx,ny=b[2]-a[2],a[1]-b[1]
   local a0,a1,b0,b1=math.huge,-math.huge,math.huge,-math.huge
   for n=1,4 do
    local q=A[n][1]*nx+A[n][2]*ny a0=math.min(a0,q) a1=math.max(a1,q)
    q=B[n][1]*nx+B[n][2]*ny b0=math.min(b0,q) b1=math.max(b1,q)
   end
   if a1<b0 or b1<a0 then getrennt=true break end
  end
  if getrennt then break end
 end
 if not getrennt then return 0 end
 local d=math.huge
 for i=1,4 do for n=1,4 do d=math.min(d,strecke(A[i],B[n],B[n%4+1]),strecke(B[i],A[n],A[n%4+1])) end end
 return d
end
-- Umrisse des Fahrzeugs: Mitte der Achsen und Richtung, beim Sattelzug auch die Mitte des Aufliegers.
local function umriss(art,x,y,th,tx,ty,tt)
 local c=WAGEN[art]
 local l={{x,y,th,c.f,c.r,c.b}}
 if c.t then table.insert(l,{tx,ty,tt,c.t.f,c.t.r,c.t.b}) end
 return l
end
-- Alle festen Dinge einer Fahrt als {Name,x,y,Laenge,Breite,Hoehe,Winkel}, mit Ecken fuer die Luft.
local function dinge(trip)
 local l={}
 for _,o in FEST do table.insert(l,{o[1],o[2],o[3],o[4],o[5],o[6],0}) end
 local function parkt(name,art,x,y,a)
  local th=a+math.pi/2
  local hoch=({Quad=1.2,Pickup=1.9,Van=2.4,Truck=3.2,TruckBig=3.6})[art]
  local dx,dy=math.cos(th),math.sin(th)
  local teile=if art=="TruckBig" then umriss(art,x+4.3*dx,y+4.3*dy,th,x,y,th) else umriss(art,x,y,th)
  for i,t in teile do
   local mitte=(t[4]-t[5])/2
   table.insert(l,{name..(if i==2 then "-Auflieger" else ""),t[1]+mitte*dx,t[2]+mitte*dy,t[4]+t[5],t[6],hoch,th})
  end
 end
 for name,p in PLATZ do if name~=(trip.frei or trip.k) then parkt("Platz-"..name,if name=="Abhol" then "Truck" else name,p[1],p[2],p[3]) end end
 for _,p in trip.x do parkt(p[1],p[2],p[3],p[4],p[5]) end
 for _,o in l do
  o.e=ecken(o[2],o[3],o[7],o[4]/2,o[4]/2,o[5]) o.R=math.sqrt(o[4]^2+o[5]^2)/2
 end
 return l
end
-- Kleinste Luft in Metern bis zum naechsten festen Ding, hoechstens 3.
local function luft(teile,l)
 local best,name=3,nil
 for _,t in teile do
  local E=ecken(t[1],t[2],t[3],t[4],t[5],t[6])
  local R=math.sqrt(math.max(t[4],t[5])^2+t[6]^2/4)
  for _,o in l do
   if math.sqrt((o[2]-t[1])^2+(o[3]-t[2])^2)-R-o.R<best then
    local d=abstand(E,o.e)
    if d<best then best=d name=o[1] end
   end
  end
 end
 return best,name
end
-- KERN ENDE
return function(von,bis,spuren)
 local lager=game:GetService("ServerStorage")
 if von=="liste" then
  local l={}
  for i,t in FAHRTEN do l[i]=("%d %s"):format(i,t.n) end
  return table.concat(l,"\n")
 end
 if von=="weg" then
  for _,o in workspace:GetChildren() do if o.Name=="YardTest" then o:Destroy() end end
  local n=0
  for _,o in lager:GetChildren() do if o.Name:find("^WMYardTest") then o:Destroy() n+=1 end end
  return n.." Ergebnisse entfernt"
 end
 assert(game:GetService("RunService"):IsRunning() and game:GetService("RunService"):IsServer(),"nur auf dem Server einer laufenden Sitzung")
 local spieler=assert(game:GetService("Players"):GetPlayers()[1],"kein Spieler in der Sitzung")
 assert(not workspace:FindFirstChild("YardTest"),"ein Teil laeuft noch, sonst zuerst \"weg\" aufrufen")
 local V=require(game.ServerScriptService.WM02Game.Quad)
 local PS=game:GetService("PhysicsService")
 local takt=game:GetService("RunService").Heartbeat
 local M=.28
 von=math.max(1,von or 1) bis=math.min(#FAHRTEN,bis or #FAHRTEN) spuren=math.clamp(spuren or 8,1,12)
 local wert=Instance.new("StringValue")
 wert.Name=("WMYardTest_%d_%d"):format(von,bis)
 local alt=lager:FindFirstChild(wert.Name) if alt then alt:Destroy() end
 local ordner=Instance.new("Folder") ordner.Name="YardTest"
 local zeilen,offen,fehler,start={},bis-von+1,0,time()
 local function melde()
  local l={("%s: Fahrten %d bis %d, offen %d, nicht bestanden %d, %.0f s"):format(if offen==0 then "FERTIG" else "LAEUFT",von,bis,offen,fehler,time()-start)}
  for i=von,bis do if zeilen[i] then table.insert(l,zeilen[i]) end end
  wert.Value=table.concat(l,"\n")
  wert:SetAttribute("Fertig",offen==0) wert:SetAttribute("Offen",offen) wert:SetAttribute("Fehler",fehler)
 end
 melde()
 wert.Parent=lager ordner.Parent=workspace
 local function fahre(trip,spur)
  local platz=Instance.new("Model") platz.Name="Arena"..spur
  platz.WorldPivot=CFrame.new(4600+(spur-1)*520,1500,9000)
  local pivot=platz:GetPivot()
  local fest=Instance.new("Folder") fest.Name="Fest" fest.Parent=platz
  local function quader(name,x,y,z,w,d,h,a,wo)
   local p=Instance.new("Part")
   p.Name=name p.Anchored=true p.CanTouch=false p.CastShadow=false p.TopSurface=Enum.SurfaceType.Smooth
   p.Size=Vector3.new(w,h,d)/M p.CFrame=pivot*CFrame.new(x/M,(z+h/2)/M,-y/M)*CFrame.Angles(0,a,0) p.Parent=wo
   return p
  end
  local boden=quader("Boden",0,-4,-.98,118,140,1,0,platz)
  boden.Color=Color3.fromRGB(86,93,100) boden.CustomPhysicalProperties=PhysicalProperties.new(1,1,0,1,1)
  if PS:IsCollisionGroupRegistered("WMFloor") then boden.CollisionGroup="WMFloor" end
  local l=dinge(trip)
  for _,o in l do quader(o[1],o[2],o[3],.02,o[4],o[5],o[6],o[7],fest) end
  platz.Parent=ordner
  local segs,ziel=weg(trip)
  local rig=V.spawn(spieler,platz,platz,trip.k)
  local c=rig.Chassis
  local hinten=(rig:GetAttribute("Behind") or 0)
  local dx,dy=math.cos(trip.s[3]),math.sin(trip.s[3])
  local vor=WAGEN[trip.k].ax-hinten*M
  V.put(rig,V.place(platz,trip.k,rig,{trip.s[1]+vor*dx,trip.s[2]+vor*dy,trip.s[3]-math.pi/2}))
  local bed=if rig:FindFirstChild("Trailer") then V.bed(rig) else nil
  local mitte=bed and bed.CFrame:ToObjectSpace(c.CFrame*CFrame.new(0,0,hinten))
  V.doors(rig,false)
  for _,o in rig:GetDescendants() do
   if o:IsA("BasePart") then o.Anchored=false elseif o:IsA("ProximityPrompt") then o.Enabled=false end
  end
  V.own(rig,nil)
  local koerper={}
  for _,o in rig:GetDescendants() do if o:IsA("BasePart") and o.CanCollide then table.insert(koerper,o) end end
  local suche=OverlapParams.new()
  suche.FilterType=Enum.RaycastFilterType.Include suche.FilterDescendantsInstances={fest}
  local function lage(cf)
   local r=pivot:ToObjectSpace(cf)
   return r.X*M,-r.Z*M,math.atan2(-r.LookVector.Z,r.LookVector.X)
  end
  local t0=time()
  repeat V.drive(rig,0,0) takt:Wait() until time()-t0>.8
  t0=time()
  local n,merk,treffer,arten=1,{},{},0
  local knapp,wo,auf,weit,rueck,amRueck,schnell,bild=3,"",1,0,0,false,0,0
  local still,stand,grund=time(),nil,nil
  local x,y,th
  while true do
   if not rig.Parent or not c.Parent then grund="abgebrochen" break end
   local cx,cy
   cx,cy,th=lage(c.CFrame)
   local ax=WAGEN[trip.k].ax
   x,y=cx-ax*math.cos(th),cy-ax*math.sin(th)
   local v=c.AssemblyLinearVelocity:Dot(c.CFrame.LookVector)*M
   local seg=segs[n]
   local k,tempo,rest,ab=lenke(seg,merk,x,y,th,v,WAGEN[trip.k].quer)
   auf=math.min(auf,c.CFrame.UpVector.Y) weit=math.max(weit,ab) schnell=math.max(schnell,math.abs(v))
   if v<-.3 then if not amRueck then rueck+=1 amRueck=true end elseif v>.1 then amRueck=false end
   bild+=1
   if bild%5==1 then
    local tx,ty,tt
    if bed then tx,ty,tt=lage(bed.CFrame*mitte) end
    local d,name=luft(umriss(trip.k,cx,cy,th,tx,ty,tt),l)
    if d<knapp then knapp=d wo=("%s, Wagen bei %.0f/%.0f"):format(name,cx,cy) end
    for _,o in koerper do
     for _,q in workspace:GetPartBoundsInBox(o.CFrame,o.Size+Vector3.one*.1,suche) do
      if not treffer[q.Name] then treffer[q.Name]=("%s an %s bei %.0f/%.0f"):format(q.Name,o.Name,cx,cy) arten+=1 end
     end
    end
   end
   if not stand or math.abs(stand-rest)>.3 then stand=rest still=time() end
   if rest<.15 then
    V.drive(rig,0,0)
    if math.abs(v)<.15 then
     if n==#segs then break end
     n+=1 merk={} stand=nil
    end
   else
    local tief=pivot:PointToObjectSpace(c.Position).Y
    if tief<-20 then grund="abgestuerzt" elseif auf<.5 then grund="umgekippt" elseif time()-still>5 then grund="haengt fest"
    elseif ab>4 then grund="vom Weg ab" elseif time()-t0>115 then grund="zu langsam" end
    if grund then break end
    local lock=V.lock(rig,math.abs(v)/M)
    local ein=math.clamp(-math.atan(2*ax*k)/lock,-1,1)
    local gas
    if seg.dir>0 then gas=if v>tempo+.8 then -.5 else tempo/M/rig:GetAttribute("Top")
    else gas=if v>.5 then -.5 else -math.min(1,tempo/M/RUECK[trip.k]) end
    V.drive(rig,gas,ein)
   end
   takt:Wait()
  end
  local dauer=time()-t0
  local text
  if grund=="abgebrochen" then text="abgebrochen"
  else
   V.drive(rig,0,0)
   local fern=math.sqrt((x-ziel.x)^2+(y-ziel.y)^2)
   local schief=math.abs((th-ziel.th+math.pi)%(2*math.pi)-math.pi)
   local zx=("Ziel %.2f m %.0f Grad"):format(fern,math.deg(schief))
   local da=not grund and fern<1.2 and schief<math.rad(20)
   -- Stellplatz und Dock des Sattelzugs: gleiche Grenze wie L.docked, Mitte des Aufliegers auf 2,2 m und 30 Grad.
   if trip.b and bed and not grund then
    local tx,ty,tt=lage(bed.CFrame*mitte)
    local f=math.sqrt((tx-trip.b[1])^2+(ty-trip.b[2])^2)
    local s=math.abs((tt-trip.b[3]-math.pi/2+math.pi/2)%math.pi-math.pi/2)
    da=f<=2.2 and s<=math.rad(30)
    zx=("Auflieger %.2f m %.0f Grad vom Platz"):format(f,math.deg(s))
   end
   local h={} for _,q in treffer do table.insert(h,q) end
   local gut=da and arten==0 and auf>.9 and rueck<=trip.r
   if not gut then fehler+=1 end
   text=("%s | %s %s | %.1f s | rueckwaerts %d (Plan %d) | Beruehrung %s | Luft %.2f m (%s) | aufrecht %.2f | Spur %.2f m | max %.0f Studs/s"):format(if gut then "OK" else "NEIN",
    if da then "angekommen" else "NICHT da"..(if grund then " ("..grund..(" bei %.0f/%.0f"):format(x,y)..")" else ""),zx,dauer,rueck,trip.r,if arten==0 then "keine" else table.concat(h,"; "),knapp,wo,auf,weit,schnell/M)
  end
  platz:Destroy()
  return text
 end
 local naechste,aktiv=von,spuren
 for spur=1,spuren do
  task.spawn(function()
   while naechste<=bis and ordner.Parent do
    local i=naechste naechste+=1
    local gut,text=pcall(fahre,FAHRTEN[i],spur)
    if not gut then
     fehler+=1 text="NEIN | Skriptfehler: "..tostring(text)
     local rest=ordner:FindFirstChild("Arena"..spur) if rest then rest:Destroy() end
    end
    zeilen[i]=("%d %s | %s"):format(i,FAHRTEN[i].n,text) offen-=1
    melde()
   end
   aktiv-=1
   if aktiv==0 then ordner:Destroy() end
  end)
 end
 return "laeuft, Ergebnis in ServerStorage."..wert.Name
end
