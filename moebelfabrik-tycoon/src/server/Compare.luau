--!strict
-- P10-05: the decision between the recipes as numbers. Per recipe: material price, dealer value, profit per charge,
-- the assembly run it occupies (with owned equipment), profit per assembly second, per place and per play money.
-- Pure and read-only; the values come from Recipes and Equipment, so the HUD, the tests and TABLE.md share one source.
local Equipment = require(script.Parent.Equipment)
local Recipes = require(script.Parent.Recipes)

export type Row = {recipeId: string, name: string, price: number, dealer: number, privateMin: number, privateMax: number,
	profit: number, assemblySeconds: number, perSecond: number, perPlace: number, perMoney: number}
export type Leaders = {perSecond: string?, perPlace: string?, perMoney: string?}

local Compare = {}
local ASSEMBLY_STATION = "Montage"

-- A charge occupies exactly one place in the raw store, on the trailer and in the finished store (TABLE.md, decision 2),
-- so the profit per place equals the profit per charge.
function Compare.rows(progress: any): {Row}
	local rows: {Row} = {}
	for _, recipe in Recipes.LIST do
		local timing = Recipes.timing(recipe.id, ASSEMBLY_STATION)
		assert(timing, "Every recipe has an assembly run")
		local seconds = Equipment.seconds(progress, ASSEMBLY_STATION, recipe.id, timing.durationSeconds)
		local profit = recipe.dealer - recipe.price
		table.insert(rows, {recipeId = recipe.id, name = recipe.name, price = recipe.price, dealer = recipe.dealer,
			privateMin = recipe.privateMin, privateMax = recipe.privateMax, profit = profit, assemblySeconds = seconds,
			perSecond = profit / seconds, perPlace = profit, perMoney = profit / recipe.price})
	end
	return rows
end

-- The recipe that leads a metric; nil on a tie.
function Compare.leaders(rows: {Row}): Leaders
	local function best(metric: string): string?
		local winner: string? = nil
		local top = -math.huge
		local tied = false
		for _, row in rows do
			local value = (row :: any)[metric] :: number
			if value > top then winner, top, tied = row.recipeId, value, false
			elseif value == top then tied = true end
		end
		return if tied then nil else winner
	end
	return {perSecond = best("perSecond"), perPlace = best("perPlace"), perMoney = best("perMoney")}
end

-- True when one recipe leads every metric: the decision would be none. TABLE.md keeps this false.
function Compare.dominated(rows: {Row}): boolean
	local leaders = Compare.leaders(rows)
	return leaders.perSecond ~= nil and leaders.perSecond == leaders.perPlace and leaders.perSecond == leaders.perMoney
end

-- German decimal with two places: 4.2857 becomes "4,29".
function Compare.number(value: number): string
	return (string.format("%.2f", value):gsub("%.", ","))
end

function Compare.get(rows: {Row}, recipeId: string): Row?
	for _, row in rows do if row.recipeId == recipeId then return row end end
	return nil
end

-- One line per recipe for the HUD panel and one for the leaders.
function Compare.lines(rows: {Row}): {{label: string, value: string}}
	local lines: {{label: string, value: string}} = {}
	for _, row in rows do
		table.insert(lines, {label = row.name, value = "Einkauf " .. row.price .. ", Händler " .. row.dealer .. ", Gewinn " .. row.profit
			.. " · Montage " .. row.assemblySeconds .. " s = " .. Compare.number(row.perSecond) .. " je s"})
	end
	local leaders = Compare.leaders(rows)
	local function name(id: string?): string
		local row = if id then Compare.get(rows, id) else nil
		return if row then row.name else "gleich"
	end
	table.insert(lines, {label = "Vorn", value = "je Montage-Sekunde " .. name(leaders.perSecond) .. ", je Platz " .. name(leaders.perPlace)
		.. ", je Spielgeld " .. name(leaders.perMoney)})
	return lines
end

-- The card line when switching from one recipe to another: what changes per charge, place and assembly second.
function Compare.switchLine(rows: {Row}, fromId: string, toId: string): string?
	local from, to = Compare.get(rows, fromId), Compare.get(rows, toId)
	if not from or not to then return nil end
	return "Gewinn je Charge und Platz " .. to.profit .. " statt " .. from.profit .. ", je Montage-Sekunde "
		.. Compare.number(to.perSecond) .. " statt " .. Compare.number(from.perSecond)
end

return table.freeze(Compare)
