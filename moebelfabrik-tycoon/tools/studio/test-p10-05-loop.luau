--!strict
-- P10-05 full loop with both recipes. In a fresh Play server: P06LoadingDemo=true, P1005Mode, ToolRun.LineDemo, this
-- probe, then ToolRun.Drive (Workshop -> Supplier -> Workshop -> Dealer -> Private -> Supplier).
--   plain  (start 180)                     no equipment: assembly 8 s (stool) and 14 s (table); the stool goes to the
--                                          dealer (100), the table to the private buyer (seed 0: 112); new table wood.
--   jig    (start 400, P0906Funds=true)    the assembly jig is bought first: assembly 6 s and 10 s; the table goes to
--                                          the dealer (140), the stool to the private buyer (seed 20: 100); new stool wood.
-- One stool package and one table package are bought (recipe chosen before each purchase), travel as wood, are made by
-- hand into cartons through the four real stations, travel as cartons and are settled. Every confirmed batch is compared
-- with the expected place, stage and recipe at each step (Soll-Ist). The scheduled and measured station times, the size
-- and height of every ware at every place (pads, trailer, hand), the prices and the HUD comparison go into the result:
-- JSON in ServerStorage.P1005Result.
assert(game.PlaceId == 79033653140107 and game.GameId == 10776116608)
local runService = game:GetService("RunService")
assert(runService:IsStudio() and runService:IsServer() and runService:IsRunning())
local storage = game:GetService("ServerStorage")
local http = game:GetService("HttpService")
local lineTest = storage:FindFirstChild("P0509LineTest") :: BindableFunction
local lineState = storage:FindFirstChild("P0509LineState") :: BindableFunction
local purchase = storage:FindFirstChild("P060405Purchase") :: BindableFunction
local saleTest = storage:FindFirstChild("P07SaleTest") :: BindableFunction
local selectRecipe = storage:FindFirstChild("P1003Select") :: BindableFunction
local equip = storage:FindFirstChild("P1004Equip") :: BindableFunction
assert(lineTest and lineState and purchase and saleTest and selectRecipe and equip, "Start a fresh P06 loading demo first")
assert(not storage:FindFirstChild("P1005Result") and not storage:FindFirstChild("P0708Stop"), "P10-05 probe already active")
local mode = workspace:GetAttribute("P1005Mode")
assert(mode == "plain" or mode == "jig", "Set P1005Mode to plain or jig")

local player = assert(game:GetService("Players"):GetPlayers()[1])
local character = assert(player.Character)
local root = character:FindFirstChild("HumanoidRootPart") :: BasePart
local humanoid = character:FindFirstChildOfClass("Humanoid") :: Humanoid
assert(root and humanoid and not humanoid.SeatPart)
local factory = game:GetService("ServerScriptService").Factory
local State = require(factory.State)
local Recipes = require(factory.Recipes)
local HandMoves = require(factory.HandMoves)
local Vehicles = require(factory.Vehicles)
local vehicle = workspace.P02Vehicle
local chassis = vehicle.Quad.Chassis :: BasePart
local seat = vehicle.Quad.Seat :: VehicleSeat
local binding = assert(Vehicles.bind(vehicle, "Quad1"))
local slotA, slotB = binding.slotIds[1], binding.slotIds[2]
local yards = workspace.CityGreybox.DeliveryYards
local zones = {Workshop = yards.Tischlerei_West.LoadZone.Volume, Supplier = yards.Holzlieferant.LoadZone.Volume,
	Dealer = yards.Moebelhandel.LoadZone.Volume, Private = yards.Privatkunden.LoadZone.Volume}
local line = workspace.P02Line
local pickup = yards.Holzlieferant.P05Pickup
local demo = workspace.P0509LineDemo
local wares = demo.Wares
local gui = player.PlayerGui:FindFirstChild("BetriebHud") :: ScreenGui
assert(gui, "The management HUD is missing")
local SCALE = 25 / 7
local FLAT = Vector3.new(1, 0, 1)
local HOCKER, TISCH, JIG = "Hocker01", "Beistelltisch01", "Montagevorrichtung"
local HAND = "Demo.Hand"

type Sale = {index: number, buyer: string, yard: string, amount: number, dealer: number, min: number, max: number, seed: number?}
type Plan = {funds: number, jig: boolean, assembly: {[string]: number}, dealer: Sale, private: Sale, rebuy: string,
	rows: {[string]: string}}
local LEADERS = "je Montage-Sekunde Hocker, je Platz Beistelltisch, je Spielgeld Beistelltisch"
local PLANS: {[string]: Plan} = {
	plain = {funds = 180, jig = false, assembly = {[HOCKER] = 8, [TISCH] = 14},
		dealer = {index = 1, buyer = "Dealer", yard = "Moebelhandel", amount = 100, dealer = 100, min = 100, max = 100},
		private = {index = 2, buyer = "Private", yard = "Privatkunden", amount = 112, dealer = 140, min = 112, max = 168, seed = 0},
		rebuy = TISCH,
		rows = {Hocker = "Einkauf 60, Händler 100, Gewinn 40 · Montage 8 s = 5,00 je s",
			Beistelltisch = "Einkauf 80, Händler 140, Gewinn 60 · Montage 14 s = 4,29 je s", Vorn = LEADERS}},
	jig = {funds = 400, jig = true, assembly = {[HOCKER] = 6, [TISCH] = 10},
		dealer = {index = 2, buyer = "Dealer", yard = "Moebelhandel", amount = 140, dealer = 140, min = 140, max = 140},
		private = {index = 1, buyer = "Private", yard = "Privatkunden", amount = 100, dealer = 100, min = 80, max = 120, seed = 20},
		rebuy = HOCKER,
		rows = {Hocker = "Einkauf 60, Händler 100, Gewinn 40 · Montage 6 s = 6,67 je s",
			Beistelltisch = "Einkauf 80, Händler 140, Gewinn 60 · Montage 10 s = 6,00 je s", Vorn = LEADERS,
			["Ausrüstung"] = JIG}},
}
local plan = PLANS[mode :: string]

local initial = lineState:Invoke()
assert(initial.valid and initial.money == plan.funds and next(initial.batches) == nil and next(initial.reservations) == nil,
	"Expected an empty workshop with " .. plan.funds .. " (P0906Funds for jig), found " .. tostring(initial.money))
assert(Vehicles.zone(binding, zones) == "Workshop" and seat.Occupant == nil)
local result = Instance.new("StringValue")
result.Name = "P1005Result"
result.Parent = storage
local stop = Instance.new("BindableFunction")
stop.Name = "P0708Stop" -- the route runner hands over to this name (Workshop, Supplier, Workshop, Dealer, Private, Supplier)

type Transit = {slots: {[string]: string}, views: {[string]: Model}, relative: {[string]: Vector3}, stage: State.Stage,
	revision: number, money: number, samples: number, distance: number, maxDrift: number, lastPoint: Vector3, lastSample: number}
local transit: Transit? = nil
local batches: {string} = {}
local recipeOf: {[string]: string} = {}
local started = os.clock()
local savedRoot, savedAnchored = root.CFrame, root.Anchored
local stage = 0
local report: any = {status = "ready", task = "P10-05", mode = mode, checkpoints = {}, legs = {}, sales = {}, protocol = {},
	fit = {}, initialMoney = initial.money}
local function protocol(recipeId: string): any
	local entry = report.protocol[recipeId]
	if not entry then
		entry = {stations = {}}
		report.protocol[recipeId] = entry
	end
	return entry
end

local function publish() result.Value = http:JSONEncode(report) end
local function finish(status: string, failure: string?)
	if report.status == "passed" or report.status == "failed" then return end
	report.status, report.failure, report.seconds = status, failure, os.clock() - started
	root.CFrame, root.Anchored = savedRoot, savedAnchored
	publish()
end
local function park() root.CFrame = savedRoot + Vector3.new(0, 20, 0) end
local function r3(value: number): number return math.floor(value * 1000 + 0.5) / 1000 end

-- Every confirmed batch must be one of ours, at the expected place, stage and recipe: {location, stage}.
local function checkpoint(label: string, expected: {[string]: {string}}): any
	local snapshot = lineState:Invoke()
	assert(snapshot.valid, "Invalid profile at " .. label)
	local count = 0
	for id, batch in snapshot.batches do
		count += 1
		local want = expected[id]
		assert(want and batch.locationId == want[1] and batch.stage == want[2] and batch.quantity == 1
			and batch.recipeId == recipeOf[id] and batch.ownerUserId == player.UserId,
			label .. ": unexpected " .. id .. " at " .. batch.locationId .. " as " .. batch.stage .. "/" .. tostring(batch.recipeId))
	end
	local wanted = 0
	for _ in expected do wanted += 1 end
	assert(count == wanted, label .. ": expected " .. wanted .. " batches, found " .. count)
	table.insert(report.checkpoints, {label = label, money = snapshot.money, revision = snapshot.revision, batches = count})
	publish()
	return snapshot
end

local function placeOf(locationId: string): Instance
	local group, slot = locationId:match("^(%w+)%.(%w+)$")
	assert(group and slot, locationId)
	local place = if group == "Supplier" then pickup elseif group == "RawStore" then line.Stores.Rohstofflager
		elseif group == "FinishedStore" then line.Stores.Fertiglager else line.Stations[group]
	return place
end

local function stand(locationId: string)
	local mount = binding.mounts[locationId]
	if mount then
		local pad = mount.Parent :: BasePart
		local target = mount.WorldPosition
		for _, side in {1, -1} do
			local foot = target + pad.CFrame.RightVector * side * 3.5
			local position = Vector3.new(foot.X, target.Y - pad.Size.Y / 2 + 2.5, foot.Z)
			root.CFrame = CFrame.lookAt(position, Vector3.new(target.X, position.Y, target.Z))
			if HandMoves.checkReach(player, {point = mount}, true) == nil then return end
		end
		error("Neither side of the parked trailer is reachable at " .. locationId)
	end
	local group = locationId:match("^(%w+)%.")
	local slot = locationId:match("%.(%w+)$") :: string
	local place = placeOf(locationId)
	local marker = (place :: any).Standpoints[slot] :: BasePart
	local point = (place :: any)[slot].Transfer :: Attachment
	local toward = ((point.WorldPosition - marker.Position) * FLAT).Unit
	local buffer = if group == "Supplier" or group == "RawStore" then 0.35
		elseif group == "FinishedStore" then 0.20 * SCALE else 0.15 * SCALE
	local position = marker.Position - toward * buffer + Vector3.new(0, humanoid.HipHeight + root.Size.Y / 2, 0)
	root.CFrame = CFrame.lookAt(position, position + toward)
end

local function standAtPad(yardName: string)
	local annahme = yards[yardName].Annahme
	local marker = annahme.Standpoint :: BasePart
	local point = annahme.Pad.Transfer :: Attachment
	local toward = ((point.WorldPosition - marker.Position) * FLAT).Unit
	local position = marker.Position + Vector3.new(0, humanoid.HipHeight + root.Size.Y / 2, 0)
	root.CFrame = CFrame.lookAt(position, position + toward)
end

-- Fit in the game (TABLE.md): the visible ware's box in its own pivot frame (load straps left out), its top above the
-- solid ground below it, the gap to the pad surface and the smallest distance of its footprint to the pad edge.
local function extents(view: Model): (CFrame, Vector3)
	local pivot = view:GetPivot()
	local low, high = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, part in view:GetDescendants() do
		if part:IsA("BasePart") and part.Transparency < 1 and not part.Name:match("^LoadStrap") then
			local half = part.Size / 2
			for _, sx in {-1, 1} do
				for _, sy in {-1, 1} do
					for _, sz in {-1, 1} do
						local corner = pivot:PointToObjectSpace(part.CFrame:PointToWorldSpace(Vector3.new(sx * half.X, sy * half.Y, sz * half.Z)))
						low, high = low:Min(corner), high:Max(corner)
					end
				end
			end
		end
	end
	assert(low.X < math.huge, "The ware view has no visible part")
	return pivot * CFrame.new((low + high) / 2), high - low
end

local function groundBelow(point: Vector3): number
	local skip: {Instance} = {demo, character, vehicle, line, pickup}
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	for _ = 1, 30 do
		params.FilterDescendantsInstances = skip
		local hit = workspace:Raycast(point, Vector3.new(0, -80, 0), params)
		assert(hit, "No ground below the ware")
		local part = hit.Instance
		-- MA-02b: roads and sidewalks are invisible collision under the Blender street mesh (attribute HiddenGround)
		if part.CanCollide and (part.Transparency < 1 or part:GetAttribute("HiddenGround")) then return hit.Position.Y end
		table.insert(skip, part)
	end
	error("No solid ground below the ware")
end

local function padFor(locationId: string): BasePart?
	local mount = binding.mounts[locationId]
	if mount then return mount.Parent :: BasePart end
	if locationId == HAND then return nil end
	local slot = locationId:match("%.(%w+)$") :: string
	return (placeOf(locationId) :: any)[slot] :: BasePart
end

type Limit = {top: number?, margin: number?}
local function measure(label: string, batchId: string, locationId: string, limit: Limit?): any
	local view = wares:FindFirstChild(batchId)
	assert(view and view:IsA("Model"), "Missing ware view at " .. label)
	local box, size = extents(view)
	assert(box.UpVector.Y > 0.999, label .. ": the ware is not upright")
	local top = box.Position.Y + size.Y / 2
	local bottom = box.Position.Y - size.Y / 2
	local ground = groundBelow(box.Position)
	local entry: any = {label = label, recipeId = recipeOf[batchId], stage = view:GetAttribute("Signature"), locationId = locationId,
		sizeM = {r3(size.X / SCALE), r3(size.Y / SCALE), r3(size.Z / SCALE)}, topM = r3((top - ground) / SCALE),
		bottomM = r3((bottom - ground) / SCALE)}
	local pad = padFor(locationId)
	if pad then
		local base = pad.CFrame:PointToObjectSpace(box:PointToWorldSpace(Vector3.new(0, -size.Y / 2, 0)))
		entry.gapM = r3((base.Y - pad.Size.Y / 2) / SCALE)
		local margin = math.huge
		for _, sx in {-1, 1} do
			for _, sz in {-1, 1} do
				local corner = pad.CFrame:PointToObjectSpace(box:PointToWorldSpace(Vector3.new(sx * size.X / 2, -size.Y / 2, sz * size.Z / 2)))
				margin = math.min(margin, pad.Size.X / 2 - math.abs(corner.X), pad.Size.Z / 2 - math.abs(corner.Z))
			end
		end
		entry.marginM = r3(margin / SCALE)
		entry.padM = {r3(pad.Size.X / SCALE), r3(pad.Size.Z / SCALE)}
		assert(math.abs(entry.gapM) <= 0.01, label .. ": the ware floats or sinks by " .. entry.gapM .. " m")
		assert(entry.marginM >= ((limit and limit.margin) or 0), label .. ": the footprint leaves the pad, margin " .. entry.marginM .. " m")
	end
	if limit and limit.top then
		assert(entry.topM <= limit.top + 0.005, label .. ": top " .. entry.topM .. " m above the limit " .. limit.top .. " m")
	end
	table.insert(report.fit, entry)
	publish()
	return entry
end

-- TABLE.md and DIMENSIONS.md: pads 0.70 x 0.60 m with a 0.05 m rim, free ware space up to 1.45 m, trailer hull 1.15 m,
-- the carried load stays inside the avatar hull (1.56 m).
local PAD_LIMIT: Limit = {top = 1.45, margin = 0.045}
local TRAILER_LIMIT: Limit = {top = 1.15, margin = 0}
local HAND_LIMIT: Limit = {top = 1.56}

local function move(locationId: string, direction: "Take" | "Put")
	stand(locationId)
	local moveResult = lineTest:Invoke(locationId, direction).result
	assert(moveResult.ok, locationId .. " " .. direction .. " -> " .. moveResult.code)
end

local function waitFor(batchId: string, locationId: string, wareStage: string, seconds: number)
	local deadline = os.clock() + seconds
	repeat
		local batch = lineState:Invoke().batches[batchId]
		if batch and batch.locationId == locationId and batch.stage == wareStage then return end
		task.wait(0.25)
	until os.clock() > deadline or report.status == "failed"
	error("Timed out waiting for " .. wareStage .. " at " .. locationId)
end

-- The recipe is chosen first, so the purchase pays that recipe's price and delivers its package.
local function buy(recipeId: string): string
	local recipe = assert(Recipes.get(recipeId))
	local chosen = selectRecipe:Invoke(recipeId)
	assert(chosen.ok, "Recipe choice failed: " .. chosen.code)
	stand("Supplier.Slot1")
	local before = lineState:Invoke()
	local bought = purchase:Invoke()
	assert(bought.ok, "Supplier purchase failed: " .. bought.code)
	local after = lineState:Invoke()
	assert(after.money == before.money - recipe.price, "Unexpected material debit for " .. recipeId)
	for id, batch in after.batches do
		if not before.batches[id] then
			assert(batch.recipeId == recipeId and batch.stage == "Holzpaket", "The package does not belong to " .. recipeId)
			recipeOf[id] = recipeId
			protocol(recipeId).paid = recipe.price
			measure("Lieferant · Holzpaket", id, batch.locationId)
			return id
		end
	end
	error("Purchase created no batch")
end

local function cargoView(slotId: string, batchId: string, wareStage: State.Stage): Model
	local view = wares:FindFirstChild(batchId)
	assert(view and view:IsA("Model") and view:GetAttribute("Signature") == wareStage .. "@" .. slotId, "Missing cargo view")
	assert(view:GetAttribute("RecipeId") == recipeOf[batchId], "The cargo view lost its recipe")
	local strap = view:FindFirstChild("LoadStrapTop")
	assert(strap and strap:IsA("BasePart") and strap.Transparency < 1, "Missing visible load strap")
	for _, part in view:GetDescendants() do
		if part:IsA("BasePart") then
			local weld = part:FindFirstChildWhichIsA("WeldConstraint")
			assert(not part.Anchored and weld and weld.Part0 == binding.mounts[slotId].Parent, "Cargo is not welded to its slot")
		end
	end
	return view
end

local function armTransit(slots: {[string]: string}, wareStage: State.Stage, snapshot: any)
	local views, relative = {}, {}
	for slotId, batchId in slots do
		local view = cargoView(slotId, batchId, wareStage)
		views[slotId] = view
		relative[slotId] = binding.mounts[slotId].WorldCFrame:PointToObjectSpace(view:GetPivot().Position)
	end
	transit = {slots = slots, views = views, relative = relative, stage = wareStage, revision = snapshot.revision,
		money = snapshot.money, samples = 0, distance = 0, maxDrift = 0, lastPoint = chassis.Position * FLAT, lastSample = os.clock()}
	park()
end

local function sampleTravel(active: Transit)
	local snapshot = lineState:Invoke()
	assert(snapshot.revision == active.revision and snapshot.money == active.money, "Travel changed the confirmed inventory")
	for slotId, batchId in active.slots do
		local batch = snapshot.batches[batchId]
		assert(batch and batch.locationId == slotId and batch.stage == active.stage, "Cargo left its slot during travel")
		local view = cargoView(slotId, batchId, active.stage)
		assert(view == active.views[slotId], "Cargo was recreated during travel")
		local relative = binding.mounts[slotId].WorldCFrame:PointToObjectSpace(view:GetPivot().Position)
		active.maxDrift = math.max(active.maxDrift, (relative - active.relative[slotId]).Magnitude)
	end
	assert(active.maxDrift <= 0.05, "Cargo drifted off the mount")
	local _, serverOwned = Vehicles.motion(vehicle, binding, chassis)
	assert(serverOwned and not seat.Occupant, "Lost server physics or an avatar occupied the test seat")
	local point, now = chassis.Position * FLAT, os.clock()
	local distance, delta = (point - active.lastPoint).Magnitude, now - active.lastSample
	assert(delta <= 1.5 and distance <= 12 * SCALE * delta + 1.5, "Gap or position jump while hauling cargo")
	active.lastPoint, active.lastSample = point, now
	active.distance += distance
	active.samples += 1
end

local function finishTransit(leg: any): any
	local active = assert(transit, "Missing cargo observer")
	sampleTravel(active)
	assert(active.samples >= 10 and active.distance / SCALE >= 0.75 * leg.roadM, "Too little measured cargo travel")
	transit = nil
	return {stage = active.stage, revision = active.revision, money = active.money, distanceM = active.distance / SCALE,
		samples = active.samples, maxDriftStuds = active.maxDrift}
end

-- The HUD rows of the comparison and the places, read from the player's gui after the next render.
local function hudRows(): {[string]: string}
	task.wait(0.4)
	local rows: {[string]: string} = {}
	for _, child in (gui.Panel.Body :: Instance):GetChildren() do
		if child:IsA("TextLabel") then
			local label, value = child.Text:match("^<b>(.-)</b>%s*(.*)$")
			if label then rows[label] = value end
		end
	end
	return rows
end

-- The recipe card offers the other recipe with its numbers (P10-05 switch line).
local function cardText(): {title: string, detail: string, following: string?}
	task.wait(0.4)
	return {title = (gui.Card.Title :: TextLabel).Text, detail = (gui.Card.Detail :: TextLabel).Text,
		following = gui:GetAttribute("FollowingId") :: string?}
end

local function sell(sale: Sale): any
	local slotId = binding.slotIds[sale.index]
	stand(slotId)
	local opened = saleTest:Invoke("open", slotId, sale.seed).result
	assert(opened.ok and opened.code == "OPEN", "Sale open at " .. sale.buyer .. " -> " .. opened.code)
	local open = lineState:Invoke()
	local pending = open.pendingSale
	assert(pending and pending.buyer == sale.buyer and pending.slotId == slotId, "Missing open sale")
	assert(pending.dealerValue == sale.dealer and pending.quoteMin == sale.min and pending.quoteMax == sale.max,
		"The offer does not follow the recipe of the carton")
	measure("Hand · Karton beim Käufer", pending.batchId, HAND, HAND_LIMIT)
	standAtPad(sale.yard)
	local sold = saleTest:Invoke("settle", sale.buyer).result
	assert(sold.ok and sold.code == "SOLD", "Settlement at " .. sale.buyer .. " -> " .. sold.code)
	local after = lineState:Invoke()
	local saleId, receipt = nil, nil
	for id, kept in after.saleReceipts do if kept.batchId == pending.batchId then saleId, receipt = id, kept end end
	assert(receipt and receipt.amount == sale.amount and receipt.quantity == 1 and receipt.buyer == sale.buyer
		and (receipt.repaid or 0) == 0 and after.advance == nil
		and after.money == open.money + sale.amount and after.batches[pending.batchId] == nil, "Wrong settlement at " .. sale.buyer)
	local recipeId = recipeOf[pending.batchId]
	protocol(recipeId).sold = {buyer = sale.buyer, amount = sale.amount, dealerValue = receipt.dealerValue,
		quoteMin = receipt.quoteMin, quoteMax = receipt.quoteMax}
	table.insert(report.sales, {saleId = saleId, buyer = sale.buyer, batchId = pending.batchId, recipeId = recipeId, slotId = slotId,
		amount = sale.amount, quoteMin = receipt.quoteMin, quoteMax = receipt.quoteMax, dealerValue = receipt.dealerValue,
		moneyBefore = open.money, moneyAfter = after.money, revision = after.revision,
		toast = {title = gui:GetAttribute("ToastTitle"), detail = gui:GetAttribute("ToastDetail")}})
	publish()
	park()
	return after
end

local jigCost = if plan.jig then 150 else 0
local afterBuying = plan.funds - jigCost - 60 - 80
local expectedStops = {"Supplier", "Workshop", "Dealer", "Private", "Supplier"}
local expectedRoutes = {{"Tischlerei_West", "Holzlieferant"}, {"Holzlieferant", "Tischlerei_West"},
	{"Tischlerei_West", "Moebelhandel"}, {"Moebelhandel", "Privatkunden"}, {"Privatkunden", "Holzlieferant"}}
stop.OnInvoke = function(index: number, leg: any): any
	if report.status == "failed" or report.status == "passed" then return false end
	local ok, failure = xpcall(function()
		assert(index == stage + 1 and expectedStops[index], "Unexpected route stop")
		local route = expectedRoutes[index]
		assert(leg.from == route[1] and leg.to == route[2], "Wrong road segment")
		assert(leg.zone.slotsInZone and leg.offPaved == 0 and leg.obstacleSamples == 0 and leg.zoneItemSamples == 0,
			"Route arrived with a missed zone or a contact")
		local still, serverOwned = Vehicles.motion(vehicle, binding, chassis)
		assert(still and serverOwned and Vehicles.zone(binding, zones) == expectedStops[index], "Rig is not parked in the expected zone")
		stage = index
		report.status = "running"
		local cargo = if transit then finishTransit(leg) else nil
		table.insert(report.legs, {from = leg.from, to = leg.to, roadM = leg.roadM, seconds = leg.seconds, zone = leg.zone, cargo = cargo})
		if index == 1 then
			if plan.jig then
				local bought = equip:Invoke(JIG)
				assert(bought.ok and bought.code == "BOUGHT", "Jig purchase -> " .. tostring(bought.code))
				local owned = lineState:Invoke()
				assert(owned.money == plan.funds - jigCost, "The jig did not cost 150")
				assert(demo:FindFirstChild("Equipment") and demo.Equipment:FindFirstChild(JIG), "The jig model is missing")
				report.jig = {money = owned.money, revision = owned.revision, toast = gui:GetAttribute("ToastDetail")}
			end
			batches[1] = buy(HOCKER)
			batches[2] = buy(TISCH)
			local bought = checkpoint("a stool package and a table package at the supplier",
				{[batches[1]] = {"Supplier.Slot1", "Holzpaket"}, [batches[2]] = {"Supplier.Slot2", "Holzpaket"}})
			assert(bought.money == afterBuying, "Material prices differ from 60 and 80")
			local rows = hudRows()
			for label, want in plan.rows do assert(rows[label] == want, label .. ": " .. tostring(rows[label])) end
			-- The table is selected, so the card offers the stool with the numbers of both recipes.
			local card = cardText()
			local stool, side = plan.assembly[HOCKER], plan.assembly[TISCH]
			local perStool, perSide = if plan.jig then "6,67" else "5,00", if plan.jig then "6,00" else "4,29"
			assert(card.following == HOCKER and card.title == "Zu Hocker wechseln?", card.title)
			assert(card.detail == "Einkauf 60 · Händler 100 · Montage " .. stool .. " s.\nGewinn je Charge und Platz 40 statt 60, "
				.. "je Montage-Sekunde " .. perStool .. " statt " .. perSide .. "\nVorhandenes Holz und Ware behalten ihr Rezept.", card.detail)
			assert(side > stool)
			report.comparison = {rows = rows, card = card}
			local loaded, expected = {}, {}
			for i, id in batches do
				local slot = binding.slotIds[i]
				move("Supplier.Slot" .. i, "Take")
				measure("Hand · Holzpaket", id, HAND, HAND_LIMIT)
				move(slot, "Put")
				measure("Anhänger · Holzpaket", id, slot, TRAILER_LIMIT)
				loaded[slot], expected[id] = id, {slot, "Holzpaket"}
			end
			armTransit(loaded, "Holzpaket", checkpoint("wood loaded", expected))
			assert(hudRows()["Anhänger"] == "2/2 belegt · 0 frei", "The trailer shows its two taken places")
		elseif index == 2 then
			local expected = {}
			for i, id in batches do expected[id] = {binding.slotIds[i], "Holzpaket"} end
			local arrived = checkpoint("wood at the workshop", expected)
			local raw: {[string]: string} = {}
			for id, reservation in arrived.reservations do
				if reservation.kind == "Delivery" then raw[reservation.batchId] = id end
			end
			for i, id in batches do
				assert(raw[id], "Missing delivery target")
				move(binding.slotIds[i], "Take"); move(raw[id], "Put")
				measure("Rohstofflager · Holzpaket", id, raw[id], PAD_LIMIT)
				expected[id] = {raw[id], "Holzpaket"}
			end
			local unloaded = checkpoint("wood unloaded", expected)
			assert(next(unloaded.reservations) == nil, "Delivery reservations did not release")
			for i, batchId in batches do
				local shelf = "FinishedStore.Slot" .. i
				local recipeId = recipeOf[batchId]
				local from = raw[batchId]
				for _, rule in State.STATIONS do
					local timing = assert(Recipes.timing(recipeId, rule.id), "Missing station timing")
					local want = if rule.id == "Montage" then plan.assembly[recipeId] else timing.durationSeconds
					move(from, "Take")
					local putAt = os.time()
					move(rule.input, "Put")
					local t0 = os.clock()
					local lock
					repeat
						lock = lineState:Invoke().reservations[rule.output]
						if lock and lock.kind == "Production" and lock.batchId == batchId then break end
						task.wait(0.1)
					until os.clock() - t0 > 4
					assert(lock and lock.kind == "Production" and lock.batchId == batchId, rule.id .. " never started")
					local scheduled = lock.finishAt - putAt
					assert(scheduled >= want and scheduled <= want + 1, recipeId .. " " .. rule.id .. " scheduled " .. scheduled
						.. " s instead of " .. want)
					waitFor(batchId, rule.output, timing.outputStage, want + 4)
					local took = os.clock() - t0
					assert(took >= want - 1 and took <= want + 3.5, recipeId .. " " .. rule.id .. " took " .. took .. " s instead of " .. want)
					protocol(recipeId).stations[rule.id] = {expected = want, scheduled = scheduled, measured = math.floor(took * 10) / 10,
						output = timing.outputStage}
					measure(rule.id .. " · " .. timing.outputStage, batchId, rule.output, PAD_LIMIT)
					from = rule.output
				end
				move(from, "Take")
				move(shelf, "Put")
				measure("Fertiglager · Karton", batchId, shelf, PAD_LIMIT)
				expected[batchId] = {shelf, "Karton"}
			end
			checkpoint("cartons stored", expected)
			assert(hudRows()["Fertiglager"] == "2/4 belegt", "The finished store shows its two taken places")
			local loaded = {}
			for i, id in batches do
				local slot = binding.slotIds[i]
				move(expected[id][1], "Take")
				measure("Hand · Karton", id, HAND, HAND_LIMIT)
				move(slot, "Put")
				measure("Anhänger · Karton", id, slot, TRAILER_LIMIT)
				loaded[slot], expected[id] = id, {slot, "Karton"}
			end
			armTransit(loaded, "Karton", checkpoint("cartons loaded", expected))
		elseif index == 3 then
			checkpoint("cartons at the dealer", {[batches[1]] = {slotA, "Karton"}, [batches[2]] = {slotB, "Karton"}})
			task.wait(0.75)
			local after = sell(plan.dealer)
			assert(after.money == afterBuying + plan.dealer.amount)
			local left = batches[plan.private.index]
			local leftSlot = binding.slotIds[plan.private.index]
			armTransit({[leftSlot] = left}, "Karton", after)
		elseif index == 4 then
			local left = batches[plan.private.index]
			checkpoint("the last carton at the private buyer", {[left] = {binding.slotIds[plan.private.index], "Karton"}})
			task.wait(0.75)
			local after = sell(plan.private)
			assert(after.money == afterBuying + plan.dealer.amount + plan.private.amount)
			checkpoint("everything sold", {})
		else
			local again = buy(plan.rebuy)
			local final = checkpoint("new wood bought from the proceeds", {[again] = {"Supplier.Slot1", "Holzpaket"}})
			local rebuyPrice = assert(Recipes.get(plan.rebuy)).price
			report.final = {money = final.money, revision = final.revision, newBatch = again, recipeId = plan.rebuy}
			assert(final.money == afterBuying + plan.dealer.amount + plan.private.amount - rebuyPrice, "Unexpected final balance")
			finish("passed", nil)
		end
	end, function(message: any): string return debug.traceback(tostring(message), 2) end)
	if not ok then finish("failed", failure) end
	return ok and report.status ~= "failed"
end

root.Anchored = true
park()
stop.Parent = storage
publish()
task.spawn(function()
	while report.status == "ready" or report.status == "running" do
		task.wait(0.20)
		if report.status == "passed" or report.status == "failed" then break end
		if os.clock() - started > 560 then finish("failed", "P10-05 proof timed out"); break end
		local routeResult = storage:FindFirstChild("P0602Result")
		if routeResult and routeResult:IsA("StringValue") and routeResult.Value ~= "" then
			local legReport = http:JSONDecode(routeResult.Value)
			if legReport.status == "aborted" then finish("failed", "Physical route runner aborted"); break end
		end
		local active = transit
		if active then
			local ok, failure = pcall(sampleTravel, active)
			if not ok then finish("failed", tostring(failure)) end
		end
	end
end)
return {started = true, ready = true, mode = mode, result = result.Name}
