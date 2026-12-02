--!strict
-- P10-05: recipe choice and equipment across a real server change with the DataStore. Two separate Studio Play starts
-- with the same new P0607ResumeScope (DataStore FactoryP0607_Test).
--   A: P06LoadingDemo=true, P0906Funds=true, the scope, ToolRun.LineDemo, then require this module and call it with "A".
--      Buys the assembly jig (400 -> 250), selects the side table, buys table wood (-> 170) and releases the session.
--   B: P06LoadingDemo=true and the same scope only (no funds attribute), ToolRun.LineDemo, then call it with "B" and A's
--      result. The table choice, the jig, the money, the revision and the table wood must come back from the store;
--      the next purchase must again be table wood for 80.
-- Result: returned and kept as JSON in ServerStorage.P1005Rejoin.
return function(phase: string, previous: any?): any
	assert(game.PlaceId == 79033653140107 and game.GameId == 10776116608)
	local rs = game:GetService("RunService")
	assert(rs:IsStudio() and rs:IsServer() and rs:IsRunning())
	assert(type(workspace:GetAttribute("P0607ResumeScope")) == "string", "Set a P0607ResumeScope first")
	assert(phase == "A" or (phase == "B" and type(previous) == "table"))
	local storage = game:GetService("ServerStorage")
	assert(not storage:FindFirstChild("P1005Rejoin"), "Probe already ran in this server")
	local http = game:GetService("HttpService")
	local result = Instance.new("StringValue")
	result.Name = "P1005Rejoin"
	result.Parent = storage
	local player = assert(game:GetService("Players"):GetPlayers()[1])
	local character = assert(player.Character)
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart
	local humanoid = character:FindFirstChildOfClass("Humanoid") :: Humanoid
	local gui = player.PlayerGui:FindFirstChild("BetriebHud") :: ScreenGui
	assert(gui, "The management HUD is missing")
	local read = storage.P0509LineState :: BindableFunction
	local purchase = storage.P060405Purchase :: BindableFunction
	local select = storage.P1003Select :: BindableFunction
	local equip = storage.P1004Equip :: BindableFunction
	local release = storage.P0607Release :: BindableFunction
	local pickup = workspace.CityGreybox.DeliveryYards.Holzlieferant.P05Pickup
	local HOCKER, TISCH, JIG = "Hocker01", "Beistelltisch01", "Montagevorrichtung"
	local ROWS = {Hocker = "Einkauf 60, Händler 100, Gewinn 40 · Montage 6 s = 6,67 je s",
		Beistelltisch = "Einkauf 80, Händler 140, Gewinn 60 · Montage 10 s = 6,00 je s", ["Ausrüstung"] = JIG}
	local report: any = {phase = phase, status = "running", checks = {}}
	local savedRoot, savedAnchored = root.CFrame, root.Anchored
	local function publish() result.Value = http:JSONEncode(report) end
	local function check(label: string, condition: any, detail: any?)
		assert(condition, label .. (if detail ~= nil then " -> " .. tostring(detail) else ""))
		table.insert(report.checks, label)
		publish()
	end
	local function rows(): {[string]: string}
		task.wait(0.4)
		local found: {[string]: string} = {}
		for _, child in (gui.Panel.Body :: Instance):GetChildren() do
			if child:IsA("TextLabel") then
				local label, value = child.Text:match("^<b>(.-)</b>%s*(.*)$")
				if label then found[label] = value end
			end
		end
		return found
	end
	local function hudShowsTableAndJig(label: string)
		local shown = rows()
		for key, want in ROWS do check(label .. ": row " .. key, shown[key] == want, shown[key]) end
		local recipeButton = (gui.Bar.Recipe :: TextButton).Text
		check(label .. ": the recipe button names the table and offers the stool",
			recipeButton == "Rezept: Beistelltisch  ⇄  Hocker" and gui:GetAttribute("FollowingId") == HOCKER, recipeButton)
		check(label .. ": no equipment on offer", gui:GetAttribute("OfferId") == nil and not (gui.Panel.Equip :: GuiObject).Visible)
		local shelf = workspace.P0509LineDemo:FindFirstChild("Equipment")
		check(label .. ": the jig stands at the assembly bench", shelf and shelf:FindFirstChild(JIG) ~= nil)
		check(label .. ": the buy button asks for table wood for 80", (gui.Bar.Buy :: TextButton).Text == "Kaufen\nTischholzpaket · 80",
			(gui.Bar.Buy :: TextButton).Text)
	end
	local function standAtSupplier()
		local marker = pickup.Standpoints.Slot1 :: BasePart
		local point = pickup.Slot1.Transfer :: Attachment
		local toward = ((point.WorldPosition - marker.Position) * Vector3.new(1, 0, 1)).Unit
		local position = marker.Position - toward * 0.35 + Vector3.new(0, humanoid.HipHeight + root.Size.Y / 2, 0)
		root.CFrame = CFrame.lookAt(position, position + toward)
	end
	local function buyTable(before: any): (any, string)
		standAtSupplier()
		local bought = purchase:Invoke()
		check("purchase accepted", bought.ok, bought.code)
		local after = read:Invoke()
		for id, batch in after.batches do
			if not before.batches[id] then
				check("the new package is table wood for 80", batch.recipeId == TISCH and batch.stage == "Holzpaket"
					and after.money == before.money - 80, tostring(batch.recipeId) .. "/" .. after.money)
				return after, id
			end
		end
		error("The purchase created no batch")
	end
	root.Anchored = true
	local ok, failure = xpcall(function()
		if phase == "A" then
			local start = read:Invoke()
			check("fresh scope: 400, revision 0, nothing in stock", start.valid and start.money == 400 and start.revision == 0
				and next(start.batches) == nil, start.money)
			local bought = equip:Invoke(JIG)
			check("jig bought", bought.ok and bought.code == "BOUGHT", bought.code)
			local chosen = select:Invoke(TISCH)
			check("table selected", chosen.ok and chosen.code == "SELECTED", chosen.code)
			local selected = read:Invoke()
			check("money and revision after jig and choice", selected.money == 250 and selected.revision == 2, selected.revision)
			local after, batchId = buyTable(selected)
			hudShowsTableAndJig("A")
			local released = release:Invoke()
			check("session released for the server change", released.ok and released.status == "Released", released.code)
			report.money, report.revision, report.batchId = after.money, after.revision, batchId
			report.batch = after.batches[batchId]
		else
			local prior = previous :: any
			local snapshot = read:Invoke()
			check("money and revision come back from the store", snapshot.valid and snapshot.money == prior.money
				and snapshot.revision == prior.revision, tostring(snapshot.money) .. "/" .. tostring(snapshot.revision))
			local kept = snapshot.batches[prior.batchId]
			local count = 0
			for _ in snapshot.batches do count += 1 end
			check("the table wood is still there, with its recipe", count == 1 and kept and kept.recipeId == TISCH
				and kept.stage == "Holzpaket" and kept.locationId == prior.batch.locationId, kept and kept.locationId)
			hudShowsTableAndJig("B")
			local again = equip:Invoke(JIG)
			check("the jig is owned: a second purchase charges nothing", again.code == "OWNED"
				and read:Invoke().money == prior.money, again.code)
			local same = select:Invoke(TISCH)
			check("the table is still selected", same.ok and same.code == "ALREADY_SELECTED"
				and read:Invoke().revision == prior.revision, same.code)
			local after, batchId = buyTable(read:Invoke())
			check("the next purchase follows the stored choice", after.money == prior.money - 80 and after.batches[batchId].locationId ~= prior.batch.locationId)
			local released = release:Invoke()
			check("session released", released.ok, released.code)
			report.money, report.revision, report.batchId = after.money, after.revision, batchId
		end
	end, function(message: any): string return debug.traceback(tostring(message), 2) end)
	root.CFrame, root.Anchored = savedRoot, savedAnchored
	report.status, report.failure = if ok then "passed" else "failed", failure
	publish()
	return report
end
