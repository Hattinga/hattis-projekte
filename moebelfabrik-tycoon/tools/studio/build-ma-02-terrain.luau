-- MA-02: the town on a slope. Edit datamodel only; in Studio as ServerStorage.ToolRun.MA02Terrain next to MA02Plan.
-- Returns run(mode): mode "apply" (default) or "revert". Re-runnable: apply always reverts an earlier run first.
--
-- Game geometry changes here, protocolled per part: every moved or resized part keeps its starting state in the attribute
-- MA02Original, every new part carries MA02Added. Roads are cut into level and sloped pieces (the first piece keeps the
-- original part, the others are clones with the same look); A/B stay 2D (y = 0) so the route runner keeps its graph.
-- Yards with their zones, stands and fixtures, lots, the square and the destinations move to their terrace height.
-- Buildings stand on plinths, trees and signs follow the ground, retaining walls hold the terraces, and Roblox terrain
-- replaces the flat town ground. Requires MA-01 to be reverted first (CityArt is rebuilt from the moved greybox).
local ServerStorage = game:GetService("ServerStorage")
local http = game:GetService("HttpService")

return function(mode: string?): {[string]: any}
	assert(game.PlaceId == 79033653140107 and game.GameId == 10776116608, "Wrong test place")
	assert(not game:GetService("RunService"):IsRunning(), "Run in Edit")
	assert(not workspace:FindFirstChild("CityArt"), "Revert MA-01 first (workspace MA01Mode = revert), rebuild it afterwards")
	local Plan = require(script.Parent.MA02Plan) :: any
	local city = workspace:FindFirstChild("CityGreybox") :: Model
	assert(city, "CityGreybox missing")
	local S = (city:GetAttribute("MetersToStuds") :: number?) or 25 / 7
	local O = city:GetAttribute("OriginStuds") :: Vector3
	local ORIGINAL, ADDED = "MA02Original", "MA02Added"
	local EXTRA_ATTRIBUTES = {"HeightA", "HeightB", "MA02Piece", "MA02Level", "MA02Lift"}
	local started = os.clock()

	-- 1. Revert. ------------------------------------------------------------------------------------------------------
	local function vec(v: Vector3): {number} return {v.X, v.Y, v.Z} end
	local function remember(part: BasePart)
		if part:GetAttribute(ORIGINAL) ~= nil then return end
		local data: {[string]: any} = {cf = {part.CFrame:GetComponents()}, s = vec(part.Size), t = part.Transparency,
			cc = part.CanCollide, cq = part.CanQuery, ct = part.CanTouch}
		local a, b = part:GetAttribute("A"), part:GetAttribute("B")
		if typeof(a) == "Vector3" and typeof(b) == "Vector3" then data.a, data.b = vec(a), vec(b) end
		part:SetAttribute(ORIGINAL, http:JSONEncode(data))
	end
	local function revert(): {[string]: number}
		local destroyed, restored = 0, 0
		local doomed: {Instance} = {}
		for _, item in workspace:GetDescendants() do
			if item:GetAttribute(ADDED) then table.insert(doomed, item) end
		end
		for _, item in doomed do
			if item.Parent then item:Destroy(); destroyed += 1 end
		end
		local count = 0
		for _, item in workspace:GetDescendants() do
			if item:GetAttribute("MA02Lift") ~= nil then item:SetAttribute("MA02Lift", nil) end
			local saved = item:GetAttribute(ORIGINAL)
			if item:IsA("BasePart") and type(saved) == "string" then
				local data = http:JSONDecode(saved)
				item.Size = Vector3.new(data.s[1], data.s[2], data.s[3])
				item.CFrame = CFrame.new(table.unpack(data.cf))
				item.Transparency, item.CanCollide, item.CanQuery, item.CanTouch = data.t, data.cc, data.cq, data.ct
				if data.a then
					item:SetAttribute("A", Vector3.new(data.a[1], data.a[2], data.a[3]))
					item:SetAttribute("B", Vector3.new(data.b[1], data.b[2], data.b[3]))
				end
				for _, name in EXTRA_ATTRIBUTES do item:SetAttribute(name, nil) end
				item:SetAttribute(ORIGINAL, nil)
				restored += 1
				count += 1
				if count % 400 == 0 then task.wait() end
			end
		end
		local archive = ServerStorage:FindFirstChild("MapPrototypes")
		local returned = 0
		if archive then
			for _, model in archive:GetChildren() do
				if model:GetAttribute("MA02From") == "Workspace" then
					model:SetAttribute("MA02From", nil)
					model.Parent = workspace
					returned += 1
				end
			end
		end
		workspace.Terrain:Clear()
		for _, key in {"MA02Applied", "MA02Builder", "MA02Stats"} do city:SetAttribute(key, nil) end
		return {destroyed = destroyed, restored = restored, returned = returned}
	end
	local reverted = revert()
	if mode == "revert" then return {mode = "revert", reverted = reverted, seconds = os.clock() - started} end

	-- 2. Plan. --------------------------------------------------------------------------------------------------------
	local NO_WALKS = {Hintergasse = true, Holzweg = true}
	local segments = {}
	local roadParts: {[string]: BasePart} = {}
	for _, part in city.RoadSegments:GetChildren() do
		local a, b = part:GetAttribute("A"), part:GetAttribute("B")
		if part:IsA("BasePart") and typeof(a) == "Vector3" and typeof(b) == "Vector3" then
			local street = part:GetAttribute("Street") :: string
			roadParts[part.Name] = part
			table.insert(segments, {name = part.Name, street = street, a = {x = a.X, z = a.Z}, b = {x = b.X, z = b.Z},
				width = math.floor(part.Size.X / S * 100 + 0.5) / 100, walks = not (NO_WALKS[street] or street:match("^Zufahrt_") ~= nil)})
		end
	end
	local plan = Plan.solve(segments)
	local prep = Plan.prepare(plan)
	local T = plan.terraceHeight
	assert(math.abs(T.West) < 1e-9, "Starter terrace must stay at 0")
	local terraceByYard: {[string]: string} = {}
	for _, t in Plan.TERRACES do if t.yard then terraceByYard[t.yard] = t.name end end

	local made = 0
	local function pace() made += 1; if made % 200 == 0 then task.wait() end end
	local function localOf(v: Vector3): (number, number, number) return (v.X - O.X) / S, (v.Y - O.Y) / S, (v.Z - O.Z) / S end
	local function lift(part: BasePart, dy: number)
		remember(part)
		part.CFrame = part.CFrame + Vector3.new(0, dy * S, 0)
		pace()
	end
	-- Keep the top face, extend downwards to the given thickness (level parts only).
	local function thicken(part: BasePart, thickness: number)
		remember(part)
		local top = part.Position.Y + part.Size.Y / 2
		part.Size = Vector3.new(part.Size.X, thickness * S, part.Size.Z)
		part.CFrame = part.CFrame + Vector3.new(0, top - thickness * S / 2 - part.Position.Y, 0)
	end
	-- A slab whose top face runs from a (top height ta) to b (top height tb) along its length.
	local function slab(part: BasePart, ax: number, az: number, ta: number, bx: number, bz: number, tb: number, width: number,
		thickness: number, extra: number)
		local from = O + Vector3.new(ax, ta, az) * S
		local to = O + Vector3.new(bx, tb, bz) * S
		local frame = CFrame.lookAt((from + to) / 2, to)
		part.Size = Vector3.new(width * S, thickness * S, (to - from).Magnitude + extra * S)
		part.CFrame = frame * CFrame.new(0, -thickness * S / 2, 0)
		pace()
	end
	local function addClone(original: BasePart, name: string): BasePart
		local copy = original:Clone()
		copy:SetAttribute(ORIGINAL, nil)
		copy:SetAttribute(ADDED, true)
		copy.Name = name
		copy.Parent = original.Parent
		return copy
	end

	-- 3. Roads: one slab per piece, 0.5 m deep so the terrain can run in under the surface. ---------------------------
	local ROAD_DEPTH = 0.5
	local bySegment: {[string]: {any}} = {}
	for _, piece in plan.pieces do
		bySegment[piece.segment] = bySegment[piece.segment] or {}
		table.insert(bySegment[piece.segment], piece)
	end
	local addedRoads = 0
	for name, list in bySegment do
		table.sort(list, function(p, q) return p.index < q.index end)
		local part = roadParts[name]
		local _, y = localOf(part.Position)
		local top = y + part.Size.Y / S / 2 -- original top above the flat ground
		remember(part)
		for i, piece in list do
			local target = if i == 1 then part else addClone(part, name .. string.char(96 + i))
			if i > 1 then addedRoads += 1 end
			slab(target, piece.a.x, piece.a.z, piece.ha + top, piece.b.x, piece.b.z, piece.hb + top, piece.width, ROAD_DEPTH, 0.20)
			target:SetAttribute("A", Vector3.new(piece.a.x, 0, piece.a.z))
			target:SetAttribute("B", Vector3.new(piece.b.x, 0, piece.b.z))
			target:SetAttribute("HeightA", piece.ha)
			target:SetAttribute("HeightB", piece.hb)
			target:SetAttribute("MA02Piece", piece.index)
			target:SetAttribute("MA02Level", piece.flat)
		end
	end

	-- 4. Junction pads: level at their node height, 0.5 m deep.
	local nodeList: {{x: number, z: number, h: number}} = {}
	for k, h in plan.nodeHeight do
		local x, z = k:match("^(.-),(.*)$")
		table.insert(nodeList, {x = tonumber(x) :: number, z = tonumber(z) :: number, h = h})
	end
	local function nodeAt(x: number, z: number): number?
		local best, bd = nil, 0.15
		for _, n in nodeList do
			local d = math.sqrt((n.x - x) ^ 2 + (n.z - z) ^ 2)
			if d < bd then best, bd = n.h, d end
		end
		return best
	end
	local missingCaps = 0
	for _, cap in city.Junctions:GetChildren() do
		if cap:IsA("BasePart") then
			local x, y, z = localOf(cap.Position)
			local h = nodeAt(x, z)
			if h then
				remember(cap)
				local top = y + cap.Size.X / S / 2 -- cylinder: X is the height axis
				cap.Size = Vector3.new(ROAD_DEPTH * S, cap.Size.Y, cap.Size.Z)
				cap.CFrame = (cap.CFrame - cap.Position) + (O + Vector3.new(x, h + top - ROAD_DEPTH / 2, z) * S)
			else
				missingCaps += 1
			end
		end
	end

	-- 5. Sidewalks: follow the pieces of their street segment.
	local addedWalks, unmatchedWalks = 0, 0
	for _, walk in city.Sidewalks:GetChildren() do
		if walk:IsA("BasePart") then
			local street = walk.Name:gsub("^Walk_", "")
			local cx, cy, cz = localOf(walk.Position)
			local look = walk.CFrame.LookVector
			local found, side, along, L, seg = false, 0, 0, 0, nil
			for _, s in segments do
				if s.street == street then
					local dx, dz = s.b.x - s.a.x, s.b.z - s.a.z
					local len = math.sqrt(dx * dx + dz * dz)
					local ux, uz = dx / len, dz / len
					local rx, rz = cx - s.a.x, cz - s.a.z
					local t = rx * ux + rz * uz
					local lateral = rx * uz - rz * ux
					if math.abs(look.X * ux + look.Z * uz) > 0.999 and t >= 0 and t <= len
						and math.abs(math.abs(lateral) - (s.width / 2 + 0.75)) < 0.05 then
						found, side, along, L, seg = true, lateral, t, len, s
						break
					end
				end
			end
			if not found or not seg then
				unmatchedWalks += 1
			else
				remember(walk)
				local width, depth, length = walk.Size.X / S, 0.5, walk.Size.Z / S - 0.06
				local top = cy + walk.Size.Y / S / 2
				local s0, s1 = along - length / 2, along + length / 2
				local dx, dz = (seg.b.x - seg.a.x) / L, (seg.b.z - seg.a.z) / L
				local nx, nz = dz, -dx -- lateral = r . (uz, -ux)
				local count = 0
				for _, piece in bySegment[seg.name] do
					local p0, p1 = piece.t0 * L, piece.t1 * L
					local a, b = math.max(s0, p0), math.min(s1, p1)
					if b - a > 0.3 then
						count += 1
						local target = if count == 1 then walk else addClone(walk, walk.Name)
						if count > 1 then addedWalks += 1 end
						local function height(s: number): number
							return piece.ha + (piece.hb - piece.ha) * (s - p0) / (p1 - p0)
						end
						slab(target, seg.a.x + dx * a + nx * side, seg.a.z + dz * a + nz * side, height(a) + top,
							seg.a.x + dx * b + nx * side, seg.a.z + dz * b + nz * side, height(b) + top, width, depth, 0.06)
					end
				end
			end
		end
	end

	-- 6. Terraces: lots, yards with everything on them, the square, destination markers.
	-- A lot shrinks to the part of its terrace that stays level where a street at another height cuts in (Plan.levelRect).
	local terraceByName: {[string]: any} = {}
	for _, t in Plan.TERRACES do terraceByName[t.name] = t end
	local lotsClipped: {[string]: string} = {}
	for _, lot in city.WorkshopLots:GetChildren() do
		if lot:IsA("BasePart") then
			local terrace = terraceByYard[(lot.Name:gsub("_Yard$", ""))]
			assert(terrace, "Lot without terrace: " .. lot.Name)
			lift(lot, T[terrace])
			local cx, _, cz = localOf(lot.Position)
			local hw, hd = lot.Size.X / S / 2, lot.Size.Z / S / 2
			local x0, x1, z0, z1 = Plan.levelRect(prep, terraceByName[terrace], cx - hw, cx + hw, cz - hd, cz + hd, T[terrace])
			if x0 > cx - hw + 1e-6 or x1 < cx + hw - 1e-6 or z0 > cz - hd + 1e-6 or z1 < cz + hd - 1e-6 then
				lot.Size = Vector3.new((x1 - x0) * S, lot.Size.Y, (z1 - z0) * S)
				lot.CFrame = CFrame.new(O.X + (x0 + x1) / 2 * S, lot.Position.Y, O.Z + (z0 + z1) / 2 * S)
				lotsClipped[lot.Name] = string.format("x %.2f..%.2f z %.2f..%.2f", x0, x1, z0, z1)
			end
			thicken(lot, 0.4)
		end
	end
	for _, yard in city.DeliveryYards:GetChildren() do
		if yard:IsA("BasePart") then
			local terrace = terraceByYard[yard.Name]
			assert(terrace, "Yard without terrace: " .. yard.Name)
			for _, item in yard:GetDescendants() do
				if item:IsA("BasePart") then lift(item, T[terrace]) end
			end
			lift(yard, T[terrace]); thicken(yard, 0.4)
		end
	end
	for _, part in city.TownSquare:GetDescendants() do
		if part:IsA("BasePart") then lift(part, T.Markt) end
	end
	local paving = city.TownSquare:FindFirstChild("MarketPaving")
	if paving and paving:IsA("BasePart") then thicken(paving, 0.4) end
	for _, marker in city.Destinations:GetChildren() do
		if marker:IsA("BasePart") then lift(marker, T[terraceByYard[marker.Name]]) end
	end

	-- 7. Buildings: on their terrace, or on a pad with a plinth down to the lowest ground under them.
	local buildingLift: {[string]: number} = {}
	local plinths, tallestPlinth, tallestName, deepestCut = 0, 0, "", 0
	for _, model in city.Buildings:GetChildren() do
		if model:IsA("Model") and not model:GetAttribute("StarterWorkshop") then
			local body = model:FindFirstChild("Body") :: BasePart
			local plinth = model:FindFirstChild("Plinth") :: BasePart
			local center, size = model:GetAttribute("FootprintCenter") :: Vector3, model:GetAttribute("FootprintSize") :: Vector3
			assert(body and plinth and center and size, "Building parts missing: " .. model.Name)
			local terrace = nil
			for _, t in Plan.TERRACES do if Plan.inRect(t, {x = center.X, z = center.Z}, 0) then terrace = t.name end end
			local right, front = body.CFrame.RightVector, body.CFrame.LookVector
			local pad = {x = center.X, z = center.Z, ux = right.X, uz = right.Z, w = size.X, d = size.Z, level = 0}
			local level, low, high = Plan.houseLevel(prep, pad, front.X, front.Z)
			-- On a terrace the building stands at terrace level; elsewhere at its own pad level.
			level = if terrace then T[terrace] else math.floor(level * 100 + 0.5) / 100
			pad.level = level
			Plan.addPad(prep, pad)
			buildingLift[model.Name] = level
			model:SetAttribute("MA02Lift", level)
			for _, part in model:GetDescendants() do
				if part:IsA("BasePart") then lift(part, level) end
			end
			-- Plinth: top stays 0.10 above the building's ground level, bottom 0.3 under the lowest ground.
			local _, y = localOf(plinth.Position)
			local top = y + plinth.Size.Y / S / 2
			local bottom = math.min(low, level) - 0.3
			plinth.Size = Vector3.new(plinth.Size.X, (top - bottom) * S, plinth.Size.Z)
			plinth.CFrame = plinth.CFrame + Vector3.new(0, (top + bottom) / 2 * S + O.Y - plinth.Position.Y, 0)
			plinths += 1
			if top - bottom > tallestPlinth then tallestPlinth, tallestName = top - bottom, model.Name end
			deepestCut = math.max(deepestCut, high - level)
		end
	end
	local starter = city.Buildings:FindFirstChild("Tischlerei_West")
	assert(starter and starter:GetAttribute("StarterWorkshop"), "Starter workshop missing")
	buildingLift.Tischlerei_West = 0

	-- 8. Trees and signs follow the ground.
	local treeLift: {[string]: number} = {}
	local function spot(x: number, z: number): string return string.format("%.1f,%.1f", x, z) end
	local trees = 0
	for _, part in city.Greenery:GetChildren() do
		if part:IsA("BasePart") and part.Name == "Trunk" then
			local x, _, z = localOf(part.Position)
			local h = Plan.height(prep, x, z)
			for _, o in {{0.4, 0}, {-0.4, 0}, {0, 0.4}, {0, -0.4}} do h = math.min(h, (Plan.height(prep, x + o[1], z + o[2]))) end
			treeLift[spot(x, z)] = h - 0.1
			lift(part, h - 0.1)
			trees += 1
		end
	end
	for _, part in city.Greenery:GetChildren() do
		if part:IsA("BasePart") and part.Name ~= "Trunk" then
			local x, _, z = localOf(part.Position)
			local dy = treeLift[spot(x, z)]
			if not dy then dy = Plan.height(prep, x, z) - 0.1 end
			lift(part, dy)
		end
	end
	for _, sign in city.Signs:GetChildren() do
		if sign:IsA("BasePart") then
			local dy = buildingLift[sign.Name]
			if not dy and terraceByYard[sign.Name] then dy = T[terraceByYard[sign.Name]] end
			if not dy then
				local x, _, z = localOf(sign.Position)
				dy = Plan.height(prep, x, z)
			end
			lift(sign, dy)
		end
	end

	-- 9. The flat town ground, the baseplate and the two probes outside the town make way for the terrain.
	local land = city.Ground:FindFirstChild("TownLand") :: BasePart
	remember(land)
	land.Transparency, land.CanCollide, land.CanQuery, land.CanTouch = 1, false, false, false
	local baseplate = workspace:FindFirstChild("Baseplate") :: BasePart?
	if baseplate then
		remember(baseplate)
		baseplate.CFrame = CFrame.new(O.X, O.Y + Plan.FLOOR * S - baseplate.Size.Y / 2, O.Z)
	end
	local archive = ServerStorage:FindFirstChild("MapPrototypes")
	if not archive then
		archive = Instance.new("Folder")
		archive.Name = "MapPrototypes"
		archive.Parent = ServerStorage
	end
	local archived = {}
	for _, name in {"FableWorkshop", "P02Greybox"} do
		local model = workspace:FindFirstChild(name)
		if model then
			model:SetAttribute("MA02From", "Workspace")
			model.Parent = archive
			table.insert(archived, name)
		end
	end

	-- 10. Retaining walls along terrace edges where the ground outside differs by more than WALL_STEP.
	local walls = Instance.new("Folder")
	walls.Name = "MA02Walls"
	walls:SetAttribute(ADDED, true)
	walls.Parent = city
	local wallCount, wallLength, tallestWall = 0, 0, 0
	local STONE = Color3.fromRGB(146, 138, 124)
	for _, t in Plan.TERRACES do
		local level = T[t.name]
		local x0, x1, z0, z1 = t.x - t.w / 2, t.x + t.w / 2, t.z - t.d / 2, t.z + t.d / 2
		-- Edges: start point, direction, length, outward normal.
		local edges = {
			{x0, z0, 1, 0, t.w, 0, -1}, {x0, z1, 1, 0, t.w, 0, 1},
			{x0, z0, 0, 1, t.d, -1, 0}, {x1, z0, 0, 1, t.d, 1, 0},
		}
		for _, e in edges do
			local sx, sz, dx, dz, len, nx, nz = table.unpack(e)
			local n = math.max(1, math.floor(len + 0.5))
			local step = len / n
			local flags, outsides = {}, {}
			for i = 1, n do
				local s = (i - 0.5) * step
				local wall, outside = Plan.wallAt(prep, t, sx + dx * s, sz + dz * s)
				flags[i], outsides[i] = wall, outside
			end
			local i = 1
			while i <= n do
				if flags[i] then
					local j = i
					while j < n and flags[j + 1] and (j + 1 - i) * step < 4 do j += 1 end
					local a, b = (i - 1) * step, j * step
					if i == 1 then a -= Plan.WALL_THICKNESS end
					if j == n then b += Plan.WALL_THICKNESS end
					local hi, lo = level, level
					for k = i, j do hi = math.max(hi, outsides[k]); lo = math.min(lo, outsides[k]) end
					local top, bottom = hi + 0.25, lo - 0.6
					local mid = (a + b) / 2
					local cx = sx + dx * mid + nx * Plan.WALL_THICKNESS / 2
					local cz = sz + dz * mid + nz * Plan.WALL_THICKNESS / 2
					local part = Instance.new("Part")
					part.Name = "RetainingWall_" .. t.name
					part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, true, true, false, true
					part.Material, part.Color = Enum.Material.Cobblestone, STONE
					part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
					local alongX = dx ~= 0
					part.Size = Vector3.new(if alongX then (b - a) else Plan.WALL_THICKNESS, top - bottom, if alongX then Plan.WALL_THICKNESS else (b - a)) * S
					part.CFrame = CFrame.new(O + Vector3.new(cx, (top + bottom) / 2, cz) * S)
					part:SetAttribute(ADDED, true)
					part:SetAttribute("Terrace", t.name)
					part.Parent = walls
					pace()
					wallCount += 1
					wallLength += b - a
					tallestWall = math.max(tallestWall, hi - lo)
					i = j + 1
				else
					i += 1
				end
			end
		end
	end

	-- Retaining walls along streets of another height that run into a terrace (Plan: corridor wall zone), in runs of at
	-- most 4 m on each street side, standing just outside the sidewalk or road edge.
	local corridorWalls, corridorMeters, tallestCorridorWall = 0, 0, 0
	for _, t in Plan.TERRACES do
		local level = T[t.name]
		for _, piece in prep.crossing[t.name] do
			local dx, dz = piece.b.x - piece.a.x, piece.b.z - piece.a.z
			local L = math.sqrt(dx * dx + dz * dz)
			local ux, uz = dx / L, dz / L
			local off = piece.width / 2 + (if piece.walks then 1.5 else 0) + Plan.WALL_THICKNESS / 2
			for _, side in {-1, 1} do
				local nx, nz = -uz * side, ux * side
				local n = math.max(1, math.ceil(L / 0.5))
				local flags = {}
				for i = 0, n do
					local s = i / n
					local x, z = piece.a.x + dx * s + nx * off, piece.a.z + dz * s + nz * off
					local R = piece.ha + (piece.hb - piece.ha) * s
					local _, tag = Plan.height(prep, x, z)
					flags[i] = Plan.inRect(t, {x = x, z = z}, 0) and math.abs(R - level) > Plan.WALL_STEP and tag ~= "road"
				end
				local i = 0
				while i <= n do
					if flags[i] then
						local j = i
						while j < n and flags[j + 1] and (j + 1 - i) * L / n < 4 do j += 1 end
						local s0, s1 = i / n, j / n
						if (s1 - s0) * L > 0.2 then
							local lo, hi = math.huge, -math.huge
							for _, s in {s0, s1} do
								local R = piece.ha + (piece.hb - piece.ha) * s
								lo, hi = math.min(lo, level, R), math.max(hi, level, R)
							end
							local top, bottom = hi + 0.25, lo - 0.6
							local sm = (s0 + s1) / 2
							local center = O + Vector3.new(piece.a.x + dx * sm + nx * off, (top + bottom) / 2, piece.a.z + dz * sm + nz * off) * S
							local part = Instance.new("Part")
							part.Name = "RetainingWall_" .. t.name .. "_" .. piece.segment
							part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, true, true, false, true
							part.Material, part.Color = Enum.Material.Cobblestone, STONE
							part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
							part.Size = Vector3.new(Plan.WALL_THICKNESS, top - bottom, (s1 - s0) * L + 0.1) * S
							part.CFrame = CFrame.lookAt(center, center + Vector3.new(ux, 0, uz))
							part:SetAttribute(ADDED, true)
							part:SetAttribute("Terrace", t.name)
							part:SetAttribute("Street", piece.street)
							part.Parent = walls
							pace()
							corridorWalls += 1
							corridorMeters += (s1 - s0) * L
							tallestCorridorWall = math.max(tallestCorridorWall, hi - lo)
						end
						i = j + 1
					else
						i += 1
					end
				end
			end
		end
	end

	-- 11. Terrain: heightmap with smooth occupancy, water in the brook. ---------------------------------------------
	local terrain = workspace.Terrain
	terrain:Clear()
	local VOX = 4
	local E = Plan.EXTENT
	local gx0 = math.floor((O.X - E * S) / VOX) * VOX
	local gz0 = math.floor((O.Z - E * S) / VOX) * VOX
	local columns = math.ceil(2 * E * S / VOX)
	local yBottom = math.floor((O.Y + Plan.FLOOR * S) / VOX) * VOX
	local yTop = math.ceil((O.Y + 36 * S) / VOX) * VOX
	local layers = (yTop - yBottom) // VOX
	local M = Enum.Material
	local CHUNK = 32
	local materialCount: {[string]: number} = {}
	local maxSurface, minSurface = -math.huge, math.huge
	local function townish(x: number, z: number): boolean return math.abs(x) < 132 and z > -110 and z < 108 end
	for ci = 0, columns - 1, CHUNK do
		for cj = 0, columns - 1, CHUNK do
			local ni, nj = math.min(CHUNK, columns - ci), math.min(CHUNK, columns - cj)
			-- heights with a one-column border for slopes
			local hs, tags = {}, {}
			for i = -1, ni do
				hs[i], tags[i] = {}, {}
				for j = -1, nj do
					local wx = gx0 + (ci + i + 0.5) * VOX
					local wz = gz0 + (cj + j + 0.5) * VOX
					local h, tag = Plan.height(prep, (wx - O.X) / S, (wz - O.Z) / S)
					hs[i][j], tags[i][j] = h, tag
				end
			end
			local materials, occupancy = {}, {}
			for i = 1, ni do
				materials[i], occupancy[i] = {}, {}
				for k = 1, layers do materials[i][k], occupancy[i][k] = {}, {} end
				for j = 1, nj do
					local h, tag = hs[i - 1][j - 1], tags[i - 1][j - 1]
					local x = (gx0 + (ci + i - 0.5) * VOX - O.X) / S
					local z = (gz0 + (cj + j - 0.5) * VOX - O.Z) / S
					local g = math.sqrt(((hs[i][j - 1] - hs[i - 2][j - 1]) / (2 * VOX / S)) ^ 2 + ((hs[i - 1][j] - hs[i - 1][j - 2]) / (2 * VOX / S)) ^ 2)
					local top: Enum.Material
					if tag == "road" then top = M.Ground
					elseif tag == "bed" then top = M.Rock
					elseif tag == "bank" and h < Plan.waterLevel(x) + 1.2 then top = M.Mud
					elseif g > 0.95 then top = M.Rock
					elseif g > 0.55 then top = M.Ground
					elseif not townish(x, z) and math.sin(x / 13) * math.cos(z / 17) > 0.25 then top = M.LeafyGrass
					else top = M.Grass end
					materialCount[top.Name] = (materialCount[top.Name] or 0) + 1
					maxSurface, minSurface = math.max(maxSurface, h), math.min(minSurface, h)
					local surface = O.Y + h * S
					local water = O.Y + Plan.waterLevel(x) * S
					local wet = tag == "bed" or tag == "bank"
					-- Roblox draws the surface of the topmost filled voxel at its bottom + VOX / 2 + occupancy * VOX (measured in
					-- Studio: exactly 2 studs above the plain fill fraction at every fraction), hence the half-voxel shift.
					for k = 1, layers do
						local y0 = yBottom + (k - 1) * VOX
						local solid = math.clamp((surface - y0) / VOX - 0.5, 0, 1)
						if solid > 0 then
							materials[i][k][j] = if surface - y0 > 2 * VOX then M.Ground else top
							occupancy[i][k][j] = solid
						elseif wet and water - y0 > VOX / 2 then
							materials[i][k][j] = M.Water
							occupancy[i][k][j] = math.clamp((water - y0) / VOX - 0.5, 0, 1)
						else
							materials[i][k][j] = M.Air
							occupancy[i][k][j] = 0
						end
					end
				end
			end
			local min = Vector3.new(gx0 + ci * VOX, yBottom, gz0 + cj * VOX)
			local max = min + Vector3.new(ni * VOX, layers * VOX, nj * VOX)
			terrain:WriteVoxels(Region3.new(min, max), VOX, materials, occupancy)
			task.wait()
		end
	end

	-- 12. Report. ------------------------------------------------------------------------------------------------------
	local stats = {
		pieces = plan.stats.pieces, segments = plan.stats.segments, addedRoads = addedRoads, addedWalks = addedWalks,
		unmatchedWalks = unmatchedWalks, missingCaps = missingCaps,
		maxSlope = plan.stats.maxSlope, maxRouteSlope = plan.stats.maxRouteSlope, roadMin = plan.stats.minRoad,
		roadMax = plan.stats.maxRoad, residual = plan.stats.residual, terraces = T,
		buildings = plinths, tallestPlinth = tallestPlinth, tallestPlinthAt = tallestName, deepestCut = deepestCut,
		trees = trees, walls = wallCount, wallMeters = wallLength, tallestWall = tallestWall, archived = archived, lotsClipped = lotsClipped,
		corridorWalls = corridorWalls, corridorMeters = corridorMeters, tallestCorridorWall = tallestCorridorWall,
		terrainColumns = columns * columns, terrainLayers = layers, surfaceMin = minSurface, surfaceMax = maxSurface,
		materials = materialCount, reverted = reverted, seconds = os.clock() - started,
	}
	city:SetAttribute("MA02Applied", true)
	city:SetAttribute("MA02Builder", "tools/studio/build-ma-02-terrain.luau")
	city:SetAttribute("MA02Stats", http:JSONEncode({pieces = stats.pieces, maxSlope = stats.maxSlope,
		maxRouteSlope = stats.maxRouteSlope, roadMin = stats.roadMin, roadMax = stats.roadMax, walls = wallCount}))
	return {mode = "apply", stats = stats}
end
