-- Fixed values of the game. saveName and saveScope must never change after the first real player, or all saves are gone.
return table.freeze({
 title="__NAME__", -- a name, the only visible text outside Text.luau
 saveName="__SPEICHER__",
 saveScope="Live",
 music={}, -- asset ids of the tracks, for example {123,456}
 musicVolume=.2,
})
