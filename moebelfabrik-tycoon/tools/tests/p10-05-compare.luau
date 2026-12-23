--!strict
-- P10-05 comparison suite: the decision between stool and table as numbers, with and without the assembly jig.
-- The figures must match TABLE.md; no recipe may lead every metric. Pure functions, no backend or engine.
return function(State: any, Recipes: any, Equipment: any, Compare: any, Overview: any): any
	local passed: {string} = {}
	local failures: {{name: string, error: string}} = {}
	local function test(name: string, body: () -> ())
		local ok, problem = xpcall(function(): boolean body(); return true end, function(problem: any): string
			return debug.traceback(tostring(problem), 2)
		end)
		if ok then table.insert(passed, name) else table.insert(failures, {name = name, error = tostring(problem)}) end
	end
	local function near(value: number, expected: number): boolean return math.abs(value - expected) < 1e-9 end
	local HOCKER, TISCH, JIG = "Hocker01", "Beistelltisch01", "Montagevorrichtung"
	local OWNED = {version = 1, selectedRecipeId = HOCKER, selectedRecipeVersion = 1, equipment = {[JIG] = {revision = 1, price = 150}}}
	local PLAIN = {version = 1, selectedRecipeId = HOCKER, selectedRecipeVersion = 1}

	test("01 without equipment the figures are those of TABLE.md", function()
		local rows = Compare.rows(PLAIN)
		local stool, side = Compare.get(rows, HOCKER), Compare.get(rows, TISCH)
		assert(#rows == 2 and stool and side)
		assert(stool.price == 60 and stool.dealer == 100 and stool.profit == 40 and stool.assemblySeconds == 8 and stool.perPlace == 40)
		assert(near(stool.perSecond, 5) and near(stool.perMoney, 40 / 60))
		assert(side.price == 80 and side.dealer == 140 and side.profit == 60 and side.assemblySeconds == 14 and side.perPlace == 60)
		assert(Compare.number(side.perSecond) == "4,29" and Compare.number(side.perMoney) == "0,75" and Compare.number(stool.perMoney) == "0,67")
		assert(stool.privateMin == 80 and stool.privateMax == 120 and side.privateMin == 112 and side.privateMax == 168)
		assert(Compare.get(rows, "Regal01") == nil)
	end)

	test("02 the jig shortens the assembly of both recipes and changes only the per-second figure", function()
		local rows = Compare.rows(OWNED)
		local stool, side = Compare.get(rows, HOCKER), Compare.get(rows, TISCH)
		assert(stool.assemblySeconds == 6 and side.assemblySeconds == 10)
		assert(Compare.number(stool.perSecond) == "6,67" and Compare.number(side.perSecond) == "6,00")
		assert(stool.profit == 40 and side.profit == 60 and stool.perPlace == 40 and side.perPlace == 60)
	end)

	test("03 the stool leads per assembly second, the table per place and per play money, with and without the jig", function()
		for _, progress in {PLAIN, OWNED} do
			local leaders = Compare.leaders(Compare.rows(progress))
			assert(leaders.perSecond == HOCKER and leaders.perPlace == TISCH and leaders.perMoney == TISCH,
				tostring(leaders.perSecond) .. "/" .. tostring(leaders.perPlace) .. "/" .. tostring(leaders.perMoney))
			assert(not Compare.dominated(Compare.rows(progress)), "No recipe may lead every metric")
		end
	end)

	test("04 a tie has no leader and a recipe leading everything is reported as dominating", function()
		local function row(id: string, perSecond: number, perPlace: number, perMoney: number): any
			return {recipeId = id, name = id, price = 1, dealer = 2, privateMin = 1, privateMax = 3, profit = 1, assemblySeconds = 1,
				perSecond = perSecond, perPlace = perPlace, perMoney = perMoney}
		end
		local tied = Compare.leaders({row("a", 5, 40, 1), row("b", 5, 60, 2)})
		assert(tied.perSecond == nil and tied.perPlace == "b" and tied.perMoney == "b")
		assert(Compare.dominated({row("a", 9, 9, 9), row("b", 1, 1, 1)}), "One recipe leads all three")
		assert(not Compare.dominated({row("a", 5, 40, 1), row("b", 5, 60, 2)}), "A tie is no domination")
		assert(not Compare.dominated({row("a", 9, 1, 9), row("b", 1, 9, 1)}))
		assert(not Compare.dominated({row("a", 9, 9, 1), row("b", 1, 1, 9)}), "Two of three metrics are not enough")
	end)

	test("05 numbers are written with a German decimal comma and two places", function()
		assert(Compare.number(5) == "5,00" and Compare.number(4.2857142857) == "4,29" and Compare.number(6.6666) == "6,67")
		assert(Compare.number(0.75) == "0,75" and Compare.number(10) == "10,00")
	end)

	test("06 the panel lines name price, dealer value, profit, assembly time and the leaders", function()
		local lines = Compare.lines(Compare.rows(PLAIN))
		assert(#lines == 3)
		assert(lines[1].label == "Hocker" and lines[1].value == "Einkauf 60, Händler 100, Gewinn 40 · Montage 8 s = 5,00 je s", lines[1].value)
		assert(lines[2].label == "Beistelltisch" and lines[2].value == "Einkauf 80, Händler 140, Gewinn 60 · Montage 14 s = 4,29 je s", lines[2].value)
		assert(lines[3].label == "Vorn" and lines[3].value == "je Montage-Sekunde Hocker, je Platz Beistelltisch, je Spielgeld Beistelltisch", lines[3].value)
		local fitted = Compare.lines(Compare.rows(OWNED))
		assert(fitted[1].value == "Einkauf 60, Händler 100, Gewinn 40 · Montage 6 s = 6,67 je s", fitted[1].value)
		assert(fitted[2].value == "Einkauf 80, Händler 140, Gewinn 60 · Montage 10 s = 6,00 je s", fitted[2].value)
	end)

	test("07 the switch line says what changes per charge, place and assembly second", function()
		local rows = Compare.rows(PLAIN)
		assert(Compare.switchLine(rows, HOCKER, TISCH) == "Gewinn je Charge und Platz 60 statt 40, je Montage-Sekunde 4,29 statt 5,00")
		assert(Compare.switchLine(rows, TISCH, HOCKER) == "Gewinn je Charge und Platz 40 statt 60, je Montage-Sekunde 5,00 statt 4,29")
		assert(Compare.switchLine(rows, HOCKER, "Regal01") == nil and Compare.switchLine(rows, "x", TISCH) == nil)
	end)

	test("08 every private range covers the dealer value and stays above the material price", function()
		for _, row in Compare.rows(PLAIN) do
			assert(row.privateMin > row.price and row.privateMin <= row.dealer and row.dealer <= row.privateMax, row.recipeId)
			assert(row.profit > 0 and row.assemblySeconds > 0)
		end
	end)

	test("09 the overview carries the comparison and lists it before the bottleneck row", function()
		local overview = Overview.compute(State.newProfile(101), HOCKER, 1000, false, OWNED)
		assert(#overview.compare == 2 and Compare.get(overview.compare, HOCKER).assemblySeconds == 6)
		local labels: {string} = {}
		for _, row in Overview.rows(overview) do table.insert(labels, row.label) end
		local text = table.concat(labels, "|")
		assert(text:find("Hocker|Beistelltisch|Vorn|Engpass", 1, true), text)
		assert(labels[#labels] == "Engpass")
		local without = Overview.compute(State.newProfile(101), HOCKER, 1000)
		assert(Compare.get(without.compare, HOCKER).assemblySeconds == 8, "Without progress nothing is owned")
	end)

	test("10 computing the comparison never changes the progress", function()
		local progress = {version = 1, selectedRecipeId = TISCH, selectedRecipeVersion = 1, equipment = {[JIG] = {revision = 3, price = 150}}}
		Compare.rows(progress)
		Compare.lines(Compare.rows(progress))
		assert(progress.equipment[JIG].revision == 3 and progress.equipment[JIG].price == 150 and progress.selectedRecipeId == TISCH)
		assert(table.isfrozen(Compare))
	end)

	return {total = #passed + #failures, passed = passed, failures = failures}
end
