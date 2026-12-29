-- Every key in all seven languages, no empty cell, same placeholders. test.mjs also checks that keys used in the code exist.
local Text=require("../../src/shared/Text")
local problems={}
local total=0
for key,row in Text.rows do
 total+=1
 for i,code in Text.codes do
  local cell=row[i]
  if type(cell)~="string" or cell=="" then table.insert(problems,key.." has no "..code) continue end
  local function marks(s) local out={} for m in string.gmatch(s,"%%%a") do table.insert(out,m) end table.sort(out) return table.concat(out) end
  if type(row[1])=="string" and marks(cell)~=marks(row[1]) then table.insert(problems,key.." has other placeholders in "..code) end
 end
 if #row>#Text.codes then table.insert(problems,key.." has too many cells") end
end
assert(#problems==0,"\n"..table.concat(problems,"\n"))
assert(Text.region("AT","en-us")=="de" and Text.region("CH","it-it")=="it" and Text.region("JP","ja-jp")=="en" and Text.region(nil,"pl-pl")=="pl")
print("text: "..total.." keys in "..#Text.codes.." languages")
