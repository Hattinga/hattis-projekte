-- What is stored for a player. After every change of the shape: raise version, add the step to migrate, add an old save to tools/tests/save.luau.
-- As long as nobody but you has ever played, just change version 1 and its example in the test instead.
local function amount(v) return type(v)=="number" and v==v and v>=0 and v<1e15 end
return table.freeze({
 version=1,
 new=function()
  return {money=0,receipts={},settings={music=true}}
 end,
 migrate={
  -- [1]=function(data) data.gems=0 return data end,
 },
 valid=function(d)
  return amount(d.money) and type(d.receipts)=="table" and type(d.settings)=="table"
 end,
})
