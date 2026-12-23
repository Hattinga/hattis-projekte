--!strict
-- MA-01: townscape as a visual layer over Workspace.CityGreybox. Edit datamodel only, re-runnable.
-- Never moves or resizes a greybox part: roads, junctions, yards, lots, sidewalks, building bodies and zones keep their
-- geometry, so the route runner, the zones and every probe keep working. Existing parts only change Material, Color and
-- Transparency (the original is kept in the attribute MA01Original). Everything new lives in Workspace.CityArt and has
-- CanCollide, CanQuery and CanTouch off.
-- workspace attribute MA01Mode = "revert" only restores the greybox look and removes CityArt.
-- Skipped on purpose: Tischlerei_West (the enterable starter hall, MA-02).
assert(game.PlaceId == 79033653140107 and game.GameId == 10776116608, "Wrong test place")
assert(not game:GetService("RunService"):IsRunning(), "Run in Edit")
local city = workspace:FindFirstChild("CityGreybox") :: Model
assert(city, "CityGreybox missing")
local http = game:GetService("HttpService")
local lighting = game:GetService("Lighting")
local S = (city:GetAttribute("MetersToStuds") :: number?) or 25 / 7
local ORIGINAL = "MA01Original"
local function rgb(r: number, g: number, b: number): Color3 return Color3.fromRGB(r, g, b) end

-- 1. Undo an earlier run. ---------------------------------------------------------------------------------------------
local function remember(item: Instance)
	if item:GetAttribute(ORIGINAL) ~= nil then return end
	if item:IsA("BasePart") then
		item:SetAttribute(ORIGINAL, http:JSONEncode({m = item.Material.Name, c = {item.Color.R, item.Color.G, item.Color.B},
			t = item.Transparency, r = item.Reflectance}))
	elseif item:IsA("Texture") then
		item:SetAttribute(ORIGINAL, http:JSONEncode({t = item.Transparency}))
	end
end
local function restore(item: Instance)
	local saved = item:GetAttribute(ORIGINAL)
	if type(saved) ~= "string" then return end
	local data = http:JSONDecode(saved)
	if item:IsA("BasePart") then
		item.Material = (Enum.Material :: any)[data.m]
		item.Color = Color3.new(data.c[1], data.c[2], data.c[3])
		item.Transparency = data.t
		item.Reflectance = data.r or 0
	elseif item:IsA("Texture") then
		item.Transparency = data.t
	end
	item:SetAttribute(ORIGINAL, nil)
end
local restored = 0
for _, root in {city, workspace:FindFirstChild("Baseplate")} do
	if root then
		for _, item in root:GetDescendants() do
			if item:GetAttribute(ORIGINAL) ~= nil then restore(item); restored += 1 end
		end
		if root:GetAttribute(ORIGINAL) ~= nil then restore(root); restored += 1 end
	end
end
local LIGHTING_KEYS = {"Brightness", "Ambient", "OutdoorAmbient", "ColorShift_Top", "ColorShift_Bottom", "EnvironmentDiffuseScale",
	"EnvironmentSpecularScale", "ShadowSoftness", "ExposureCompensation"}
local function encode(value: any): any
	if typeof(value) == "Color3" then return {value.R, value.G, value.B} end
	return value
end
local function decode(key: string, value: any): any
	if type(value) == "table" then return Color3.new(value[1], value[2], value[3]) end
	return value
end
local savedLighting = lighting:GetAttribute(ORIGINAL)
if type(savedLighting) == "string" then
	for key, value in http:JSONDecode(savedLighting) do
		pcall(function() (lighting :: any)[key] = decode(key, value) end)
	end
	lighting:SetAttribute(ORIGINAL, nil)
end
local atmosphere = lighting:FindFirstChildOfClass("Atmosphere")
if atmosphere and type(atmosphere:GetAttribute(ORIGINAL)) == "string" then
	for key, value in http:JSONDecode(atmosphere:GetAttribute(ORIGINAL) :: string) do
		pcall(function() (atmosphere :: any)[key] = decode(key, value) end)
	end
	atmosphere:SetAttribute(ORIGINAL, nil)
end
local grade = lighting:FindFirstChild("MA01Grade")
if grade then grade:Destroy() end
local old = workspace:FindFirstChild("CityArt")
if old then old:Destroy() end
if workspace:GetAttribute("MA01Mode") == "revert" then
	return {mode = "revert", restored = restored}
end

-- 2. Helpers. ---------------------------------------------------------------------------------------------------------
local art = Instance.new("Folder")
art.Name = "CityArt"
art:SetAttribute("TaskId", "MA-01")
art:SetAttribute("Builder", "tools/studio/build-ma-01-townscape.luau")
art.Parent = workspace -- parented first, so each part is a small insert (a late parent would insert thousands at once)
local made = 0
local counts: {[string]: number} = {}
local restyled = 0
local function folder(name: string): Folder
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = art
	return f
end
local houses, streets, trees = folder("Houses"), folder("Streets"), folder("Trees")
local currentGroup = "Streets"

local function piece(parent: Instance, name: string, sizeM: Vector3, cf: CFrame, color: Color3, material: Enum.Material,
	shadow: boolean?, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Name = name
	if shape then p.Shape = shape end
	p.Size = sizeM * S
	p.CFrame = cf
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = shadow == true
	p.Color = color
	p.Material = material
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	made += 1
	counts[currentGroup] = (counts[currentGroup] or 0) + 1
	if made % 300 == 0 then task.wait() end
	return p
end
local function wedge(parent: Instance, name: string, sizeM: Vector3, cf: CFrame, color: Color3, material: Enum.Material, shadow: boolean?): WedgePart
	local p = Instance.new("WedgePart")
	p.Name = name
	p.Size = sizeM * S
	p.CFrame = cf
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = shadow == true
	p.Color = color
	p.Material = material
	p.Parent = parent
	made += 1
	counts[currentGroup] = (counts[currentGroup] or 0) + 1
	return p
end
-- Offsets in meters inside a frame.
local function at(cf: CFrame, x: number, y: number, z: number): CFrame return cf * CFrame.new(x * S, y * S, z * S) end
local function style(part: BasePart, material: Enum.Material, color: Color3, transparency: number?)
	remember(part)
	part.Material = material
	part.Color = color
	if transparency ~= nil then part.Transparency = transparency end
	restyled += 1
end
local function hash(text: string): number
	local h = 7
	for i = 1, #text do h = (h * 31 + string.byte(text, i)) % 2147483647 end
	return h
end
local function pick<T>(list: {T}, seed: number, salt: number): T return list[(seed // salt) % #list + 1] end

-- Palette (ART.md: wall white #E8E0D1, wood #C59664, steel #34383C, green #788678, safety orange #D88B3D).
local WALLS = {rgb(232, 224, 209), rgb(236, 221, 190), rgb(226, 203, 160), rgb(198, 207, 188), rgb(228, 196, 178),
	rgb(208, 213, 214), rgb(240, 234, 222), rgb(219, 210, 190)}
local ROOFS: {{material: Enum.Material, color: Color3}} = {
	{material = Enum.Material.ClayRoofTiles, color = rgb(166, 86, 60)},
	{material = Enum.Material.ClayRoofTiles, color = rgb(140, 70, 52)},
	{material = Enum.Material.RoofShingles, color = rgb(74, 76, 80)},
	{material = Enum.Material.ClayRoofTiles, color = rgb(124, 82, 64)},
	{material = Enum.Material.ClayRoofTiles, color = rgb(176, 104, 70)},
}
local TRIM = rgb(244, 241, 234)
local GLASS = rgb(58, 74, 88)
local STONE = rgb(196, 190, 178)
local PLINTH = rgb(120, 116, 110)
local METAL = rgb(108, 112, 116)
local SHUTTERS = {rgb(120, 134, 120), rgb(139, 104, 72), rgb(92, 110, 128), rgb(146, 72, 60)}
local DOORS = {rgb(110, 76, 50), rgb(84, 104, 91), rgb(128, 54, 46), rgb(58, 70, 88), rgb(150, 112, 74)}
local STEEL = rgb(52, 56, 60)
local ORANGE = rgb(216, 139, 61)

-- 3. Ground, roads, sidewalks, yards, square. ---------------------------------------------------------------------------
currentGroup = "Streets"
local baseplate = workspace:FindFirstChild("Baseplate")
if baseplate and baseplate:IsA("BasePart") then
	style(baseplate, Enum.Material.Grass, rgb(92, 118, 70))
	for _, texture in baseplate:GetChildren() do
		if texture:IsA("Texture") then remember(texture); texture.Transparency = 1 end
	end
end
for _, part in city.Ground:GetDescendants() do
	if part:IsA("BasePart") then style(part, Enum.Material.Grass, rgb(104, 132, 76)) end
end
local ASPHALT = rgb(62, 64, 66)
for _, part in city.RoadSegments:GetChildren() do
	if part:IsA("BasePart") then style(part, Enum.Material.Asphalt, ASPHALT) end
end
for _, part in city.Junctions:GetChildren() do
	if part:IsA("BasePart") then style(part, Enum.Material.Asphalt, ASPHALT) end
end
for _, part in city.Sidewalks:GetChildren() do
	if part:IsA("BasePart") then style(part, Enum.Material.Pavement, rgb(178, 172, 160)) end
end
for _, part in city.WorkshopLots:GetChildren() do
	if part:IsA("BasePart") then style(part, Enum.Material.Concrete, rgb(162, 158, 148)) end
end
for _, part in city.DeliveryYards:GetChildren() do
	if part:IsA("BasePart") and part:GetAttribute("Role") ~= nil then style(part, Enum.Material.Concrete, rgb(172, 168, 158)) end
end
local paving = city.TownSquare:FindFirstChild("MarketPaving")
if paving and paving:IsA("BasePart") then style(paving, Enum.Material.Cobblestone, rgb(186, 170, 146)) end
for _, part in city.TownSquare:GetChildren() do
	if part:IsA("BasePart") and part.Name:match("^Bench") then
		style(part, if part.Name == "BenchLeg" then Enum.Material.Metal else Enum.Material.WoodPlanks,
			if part.Name == "BenchLeg" then STEEL else rgb(150, 112, 74))
	end
end

-- Centre dashes on the wider streets, away from junctions. Flat, 1 cm above the road, never queried.
local degree: {[string]: number} = {}
local function key(v: Vector3): string return string.format("%.2f,%.2f", v.X, v.Z) end
for _, road in city.RoadSegments:GetChildren() do
	local a, b = road:GetAttribute("A") :: Vector3?, road:GetAttribute("B") :: Vector3?
	if a and b then
		degree[key(a)] = (degree[key(a)] or 0) + 1
		degree[key(b)] = (degree[key(b)] or 0) + 1
	end
end
local markings = Instance.new("Folder")
markings.Name = "Markings"
markings.Parent = streets
local LINE = rgb(232, 230, 222)
for _, road in city.RoadSegments:GetChildren() do
	local a, b = road:GetAttribute("A") :: Vector3?, road:GetAttribute("B") :: Vector3?
	if road:IsA("BasePart") and a and b and road.Size.X / S >= 6.0 then
		local length = (b - a).Magnitude
		local startTrim = if (degree[key(a)] or 0) >= 3 then 6 else 0.5
		local endTrim = if (degree[key(b)] or 0) >= 3 then 6 else 0.5
		local top = road.Size.Y / 2 + 0.012 * S
		local along = road.CFrame -- looks from a to b, length along -Z
		local offset = startTrim
		while offset + 2.5 <= length - endTrim do
			local z = length / 2 - (offset + 1.25) -- from the segment start (+Z end) towards b (-Z)
			piece(markings, "Dash", Vector3.new(0.12, 0.01, 2.5), along * CFrame.new(0, top, z * S), LINE, Enum.Material.SmoothPlastic)
			offset += 6
		end
	end
end
-- Kerbs on both long edges of every sidewalk strip: the road side and the garden side.
local kerbs = Instance.new("Folder")
kerbs.Name = "Kerbs"
kerbs.Parent = streets
for _, walk in city.Sidewalks:GetChildren() do
	if walk:IsA("BasePart") then
		local width, height, length = walk.Size.X / S, walk.Size.Y / S, walk.Size.Z / S
		for _, side in {-1, 1} do
			piece(kerbs, "Kerb", Vector3.new(0.14, height + 0.06, length), at(walk.CFrame, side * (width / 2 - 0.06), -0.02, 0),
				rgb(204, 200, 190), Enum.Material.Concrete)
		end
	end
end

-- 4. Trees: fuller crowns and real bark. ---------------------------------------------------------------------------
currentGroup = "Trees"
local CROWNS = {rgb(78, 112, 62), rgb(92, 126, 70), rgb(70, 104, 66), rgb(104, 128, 64), rgb(84, 118, 78)}
local index = 0
for _, part in city.Greenery:GetChildren() do
	if part:IsA("BasePart") then
		if part.Name == "Trunk" then
			style(part, Enum.Material.Wood, rgb(104, 80, 58))
		elseif part.Name == "Crown" then
			index += 1
			local color = CROWNS[index % #CROWNS + 1]
			style(part, Enum.Material.LeafyGrass, color)
			local radius = part.Size.X / S / 2
			for lobe = 1, 3 do
				local angle = lobe * 2.1 + index
				local size = radius * (1.25 + (lobe % 2) * 0.2)
				local offset = Vector3.new(math.cos(angle) * radius * 0.55, (lobe - 2) * 0.35 + 0.2, math.sin(angle) * radius * 0.55)
				piece(trees, "Lobe", Vector3.one * size, part.CFrame * CFrame.new(offset * S),
					color:Lerp(rgb(130, 150, 80), 0.08 * lobe), Enum.Material.LeafyGrass, true, Enum.PartType.Ball)
			end
		end
	end
end

-- 5. Buildings. -----------------------------------------------------------------------------------------------------
currentGroup = "Houses"
type Facade = {frame: CFrame, length: number, front: boolean, gable: boolean}
-- frame: origin on the wall surface at the bottom of the body, X along the wall, Y up, outward is -Z.
local function facades(body: BasePart): {Facade}
	local base = body.CFrame * CFrame.new(0, -body.Size.Y / 2, 0)
	local W, D = body.Size.X / S, body.Size.Z / S
	return {
		{frame = base * CFrame.new(0, 0, -D / 2 * S), length = W, front = true, gable = false},
		{frame = base * CFrame.Angles(0, math.pi, 0) * CFrame.new(0, 0, -D / 2 * S), length = W, front = false, gable = false},
		{frame = base * CFrame.Angles(0, math.pi / 2, 0) * CFrame.new(0, 0, -W / 2 * S), length = D, front = false, gable = true},
		{frame = base * CFrame.Angles(0, -math.pi / 2, 0) * CFrame.new(0, 0, -W / 2 * S), length = D, front = false, gable = true},
	}
end

type WindowStyle = {frame: Color3, shutters: Color3?, mullions: boolean, sill: Color3}
local function window(parent: Instance, f: CFrame, x: number, y: number, w: number, h: number, look: WindowStyle, proud: number?)
	local z = proud or 0
	piece(parent, "WindowFrame", Vector3.new(w + 0.16, h + 0.16, 0.04), at(f, x, y, -z - 0.02), look.frame, Enum.Material.SmoothPlastic)
	local glass = piece(parent, "Glass", Vector3.new(w, h, 0.02), at(f, x, y, -z - 0.045), GLASS, Enum.Material.SmoothPlastic)
	glass.Reflectance = 0.12
	if look.mullions then
		piece(parent, "Mullion", Vector3.new(0.05, h, 0.02), at(f, x, y, -z - 0.065), look.frame, Enum.Material.SmoothPlastic)
		piece(parent, "Transom", Vector3.new(w, 0.05, 0.02), at(f, x, y + h * 0.18, -z - 0.065), look.frame, Enum.Material.SmoothPlastic)
	end
	piece(parent, "Sill", Vector3.new(w + 0.26, 0.05, 0.14), at(f, x, y - h / 2 - 0.1, -z - 0.07), look.sill, Enum.Material.Concrete)
	if look.shutters then
		for _, side in {-1, 1} do
			piece(parent, "Shutter", Vector3.new(w * 0.48, h + 0.06, 0.03), at(f, x + side * (w / 2 + 0.1 + w * 0.24), y, -z - 0.035),
				look.shutters, Enum.Material.WoodPlanks)
		end
	end
end

local function door(parent: Instance, f: CFrame, x: number, color: Color3, canopy: Color3?)
	piece(parent, "DoorFrame", Vector3.new(1.3, 2.3, 0.04), at(f, x, 1.0, -0.02), TRIM, Enum.Material.SmoothPlastic)
	piece(parent, "Door", Vector3.new(1.05, 2.12, 0.05), at(f, x, 0.96, -0.045), color, Enum.Material.WoodPlanks)
	piece(parent, "Handle", Vector3.new(0.06, 0.2, 0.06), at(f, x + 0.36, 0.95, -0.09), STEEL, Enum.Material.Metal)
	piece(parent, "Step", Vector3.new(1.6, 0.12, 0.5), at(f, x, -0.04, -0.25), STONE, Enum.Material.Concrete)
	if canopy then piece(parent, "Canopy", Vector3.new(1.7, 0.08, 0.75), at(f, x, 2.45, -0.375), canopy, Enum.Material.SmoothPlastic, true) end
end

-- Roof from the greybox slabs: same pitch and ridge, 0.5 m gable overhang, longer eaves, ridge cap, verges, gutters.
local function roof(parent: Instance, model: Model, body: BasePart, look: {material: Enum.Material, color: Color3}, verge: Color3)
	local W, H, D = body.Size.X / S, body.Size.Y / S, body.Size.Z / S
	local rise = 0
	for _, slab in model:GetChildren() do
		if slab:IsA("BasePart") and slab.Name == "Roof" then
			local side = if body.CFrame:PointToObjectSpace(slab.Position).Z >= 0 then 1 else -1
			local length = slab.Size.Z / S + 0.2
			local width = W + 1.0
			local frame = slab.CFrame * CFrame.new(0, 0.02 * S, side * 0.1 * S)
			piece(parent, "RoofSlab", Vector3.new(width, 0.18, length), frame, look.color, look.material, true)
			for _, g in {-1, 1} do
				piece(parent, "Verge", Vector3.new(0.06, 0.26, length), frame * CFrame.new(g * width / 2 * S, -0.03 * S, 0), verge, Enum.Material.WoodPlanks)
			end
			piece(parent, "Gutter", Vector3.new(width, 0.12, 0.14), frame * CFrame.new(0, -0.1 * S, side * (length / 2 + 0.04) * S), METAL, Enum.Material.Metal)
			rise = math.max(rise, (body.CFrame:PointToObjectSpace(slab.Position).Y + body.Size.Y / 2) / S - H)
		end
	end
	rise *= 2 -- slab centres sit at half the rise
	local base = body.CFrame * CFrame.new(0, -body.Size.Y / 2, 0)
	piece(parent, "Ridge", Vector3.new(W + 1.0, 0.14, 0.34), at(base, 0, H + rise + 0.07, 0), look.color:Lerp(Color3.new(0, 0, 0), 0.25), look.material, true)
	return rise
end

local function chimney(parent: Instance, body: BasePart, rise: number, seed: number)
	local W, H, D = body.Size.X / S, body.Size.Y / S, body.Size.Z / S
	local base = body.CFrame * CFrame.new(0, -body.Size.Y / 2, 0)
	local x = (if seed % 2 == 0 then 0.28 else -0.28) * W
	local z = (if seed % 4 < 2 then 0.12 else -0.12) * D
	local roofAt = H + rise * (1 - math.abs(z) / (D / 2))
	piece(parent, "Chimney", Vector3.new(0.55, 1.5, 0.55), at(base, x, roofAt + 0.45, z), rgb(150, 92, 72), Enum.Material.Brick, true)
	piece(parent, "ChimneyCap", Vector3.new(0.72, 0.08, 0.72), at(base, x, roofAt + 1.24, z), STEEL, Enum.Material.Concrete, true)
end

local function baseBand(parent: Instance, f: Facade, height: number, color: Color3, material: Enum.Material)
	piece(parent, "Base", Vector3.new(f.length + 0.08, height, 0.04), at(f.frame, 0, height / 2, -0.02), color, material)
end

local function hideGreybox(model: Model, body: BasePart, wall: Color3, wallMaterial: Enum.Material)
	for _, child in model:GetChildren() do
		if child:IsA("BasePart") then
			if child == body then
				style(child, wallMaterial, wall)
			elseif child.Name == "Gable" then
				style(child, wallMaterial, wall)
			elseif child.Name == "Plinth" then
				style(child, Enum.Material.Concrete, PLINTH)
			else
				style(child, child.Material, child.Color, 1) -- Roof, Window, UpperWindow, Door: replaced by the art layer
			end
		end
	end
end

local function windowsAlong(f: Facade, spacing: number, skipCentre: number?): {number}
	local count = math.max(1, math.floor((f.length - 0.8) / spacing))
	local xs = {}
	for i = 1, count do
		local x = -f.length / 2 + (i - 0.5) * f.length / count
		if not skipCentre or math.abs(x) >= skipCentre then table.insert(xs, x) end
	end
	return xs
end

local built: {[string]: string} = {}
local function residential(model: Model, body: BasePart, shop: boolean)
	local seed = hash(model.Name)
	local wall = pick(WALLS, seed, 1)
	local roofLook = pick(ROOFS, seed, 7)
	local look: WindowStyle = {frame = TRIM, mullions = true, sill = STONE,
		shutters = if seed % 3 == 0 then pick(SHUTTERS, seed, 11) else nil}
	hideGreybox(model, body, wall, Enum.Material.Plaster)
	local group = Instance.new("Model")
	group.Name = model.Name
	group.Parent = houses
	local H = body.Size.Y / S
	-- Window rows: ground floor, then either a low knee-wall row (1.5 storeys, 4.0 to 6.0 m) or full upper floors.
	local rows: {{y: number, h: number}} = {{y = 1.55, h = 1.3}}
	if H >= 7.8 then
		table.insert(rows, {y = 4.35, h = 1.3})
		table.insert(rows, {y = math.min(7.15, H - 0.95), h = 1.1})
	elseif H >= 6.0 then
		table.insert(rows, {y = 4.35, h = 1.3})
	elseif H >= 4.0 then
		table.insert(rows, {y = H - 0.85, h = 0.9})
	end
	for _, f in facades(body) do
		baseBand(group, f, 0.5, rgb(150, 144, 134), Enum.Material.Concrete)
		for row, spec in rows do
			local y = spec.y
			if shop and f.front and row == 1 then
				-- Shop front: one wide window, a door and an awning.
				local w = math.min(f.length * 0.56, 5.0)
				piece(group, "ShopFrame", Vector3.new(w + 0.2, 2.1, 0.05), at(f.frame, -0.7, 1.35, -0.025), STEEL, Enum.Material.Metal)
				local glass = piece(group, "ShopGlass", Vector3.new(w, 1.9, 0.02), at(f.frame, -0.7, 1.35, -0.06), GLASS, Enum.Material.SmoothPlastic)
				glass.Reflectance = 0.18
				door(group, f.frame, f.length / 2 - 1.1, pick(DOORS, seed, 13), nil)
				-- A wedge is tall at its +Z side: that side touches the wall, the slope falls outwards (-Z).
				wedge(group, "Awning", Vector3.new(f.length * 0.9, 0.55, 1.1), at(f.frame, 0, 2.75, -0.55),
					pick({ORANGE, rgb(120, 134, 120), rgb(150, 72, 62), rgb(70, 96, 120)}, seed, 17), Enum.Material.Fabric, true)
			else
				local skip = if f.front and row == 1 then 1.1 else nil
				for _, x in windowsAlong(f, if f.gable then 2.6 else 2.3, skip) do
					window(group, f.frame, x, y, 1.0, spec.h, look)
				end
			end
		end
		if f.front and not shop then door(group, f.frame, 0, pick(DOORS, seed, 13), pick(ROOFS, seed, 7).color) end
		local rise = 0.18 * body.Size.Z / S -- the city builder's roof rule
		if f.gable and rise >= 1.0 then
			-- Attic window in the gable triangle; the gable wedge stands 6 cm proud of the wall.
			local h = math.min(0.8, rise * 0.5)
			window(group, f.frame, 0, H + rise * 0.36, 0.6, h, look, 0.06)
		end
	end
	local rise = roof(group, model, body, roofLook, TRIM)
	if seed % 3 ~= 1 then chimney(group, body, rise, seed) end
	built[model.Name] = if shop then "shop" else "house"
end

-- Workshops, the timber yard and the furniture store: larger halls with gates and window bands.
local function hall(model: Model, body: BasePart, kind: "workshop" | "timber" | "store")
	local seed = hash(model.Name)
	local wall = if kind == "timber" then rgb(176, 136, 94) elseif kind == "store" then rgb(238, 234, 226)
		else pick({rgb(206, 200, 186), rgb(196, 204, 198), rgb(214, 204, 184)}, seed, 3)
	local wallMaterial = if kind == "timber" then Enum.Material.WoodPlanks else Enum.Material.Plaster
	hideGreybox(model, body, wall, wallMaterial)
	local group = Instance.new("Model")
	group.Name = model.Name
	group.Parent = houses
	local H = body.Size.Y / S
	local look: WindowStyle = {frame = STEEL, mullions = false, sill = STONE}
	for _, f in facades(body) do
		baseBand(group, f, 1.0, rgb(150, 86, 66), Enum.Material.Brick)
		if f.front and kind == "store" then
			-- Display windows on the ground floor, the entrance in the middle, a brand band, office windows above.
			for _, x in {-f.length * 0.3, f.length * 0.3} do
				piece(group, "DisplayFrame", Vector3.new(f.length * 0.32, 2.5, 0.05), at(f.frame, x, 1.55, -0.025), STEEL, Enum.Material.Metal)
				local glass = piece(group, "DisplayGlass", Vector3.new(f.length * 0.32 - 0.2, 2.3, 0.02), at(f.frame, x, 1.55, -0.06), GLASS, Enum.Material.SmoothPlastic)
				glass.Reflectance = 0.2
			end
			piece(group, "EntranceFrame", Vector3.new(2.4, 2.7, 0.05), at(f.frame, 0, 1.25, -0.025), STEEL, Enum.Material.Metal)
			local entrance = piece(group, "EntranceGlass", Vector3.new(2.2, 2.55, 0.02), at(f.frame, 0, 1.2, -0.06), GLASS, Enum.Material.SmoothPlastic)
			entrance.Reflectance = 0.2
			piece(group, "BrandBand", Vector3.new(f.length + 0.08, 0.45, 0.06), at(f.frame, 0, 3.2, -0.03), ORANGE, Enum.Material.SmoothPlastic)
			if H > 6 then for _, x in windowsAlong(f, 2.6) do window(group, f.frame, x, 4.6, 1.4, 1.3, look) end end
		elseif f.front then
			-- Sectional gate with panel joints and a steel frame, a side door, a high window band beside the gate.
			piece(group, "GateFrame", Vector3.new(4.4, 3.9, 0.05), at(f.frame, 0, 1.85, -0.025), STEEL, Enum.Material.Metal)
			piece(group, "Gate", Vector3.new(4.0, 3.6, 0.04), at(f.frame, 0, 1.7, -0.06), rgb(196, 198, 196), Enum.Material.Metal)
			for joint = 1, 5 do
				piece(group, "GateJoint", Vector3.new(4.0, 0.04, 0.02), at(f.frame, 0, -0.1 + joint * 0.6, -0.085), rgb(150, 152, 150), Enum.Material.Metal)
			end
			piece(group, "GateBand", Vector3.new(4.0, 0.12, 0.02), at(f.frame, 0, 3.35, -0.09), ORANGE, Enum.Material.SmoothPlastic)
			door(group, f.frame, if f.length > 12 then -f.length / 2 + 2.0 else 3.4, rgb(84, 104, 91), nil)
			for _, x in windowsAlong(f, 3.2, 3.0) do window(group, f.frame, x, 3.3, 1.8, 1.0, look) end
		elseif kind == "store" then
			for _, x in windowsAlong(f, 3.2) do window(group, f.frame, x, 1.8, 1.8, 1.0, look) end
			if H > 6 then for _, x in windowsAlong(f, 3.2) do window(group, f.frame, x, 4.6, 1.4, 1.3, look) end end
		else
			for _, x in windowsAlong(f, 3.2) do window(group, f.frame, x, 3.3, 1.8, 1.0, look) end
		end
	end
	local roofLook = if kind == "store" then {material = Enum.Material.RoofShingles, color = rgb(70, 72, 76)}
		else {material = Enum.Material.Metal, color = pick({rgb(78, 82, 86), rgb(96, 70, 60), rgb(84, 98, 90)}, seed, 5)}
	local rise = roof(group, model, body, roofLook, if kind == "timber" then rgb(120, 88, 60) else STEEL)
	-- Two skylight strips per roof side of the workshops.
	if kind ~= "store" then
		for _, slab in group:GetChildren() do
			if slab:IsA("BasePart") and slab.Name == "RoofSlab" then
				for _, x in {-0.25, 0.25} do
					local sky = piece(group, "Skylight", Vector3.new(body.Size.X / S * 0.18, 0.04, slab.Size.Z / S * 0.5),
						slab.CFrame * CFrame.new(x * body.Size.X, slab.Size.Y / 2 + 0.02 * S, 0), rgb(150, 176, 190), Enum.Material.Glass)
					sky.Transparency = 0.2
				end
			end
		end
	end
	built[model.Name] = kind
	return rise
end

local SHOPS = {Werkzeugladen = true, Baeckerei = true, Cafe = true, Ladenhaus = true}
local skipped: {string} = {}
for _, model in city.Buildings:GetChildren() do
	if model:IsA("Model") then
		local body = model:FindFirstChild("Body")
		if not body or not body:IsA("BasePart") then
			table.insert(skipped, model.Name)
		elseif model.Name:match("^Tischlerei_") then
			hall(model, body, "workshop")
		elseif model.Name == "Holzhandel" then
			hall(model, body, "timber")
		elseif model.Name == "Moebelhandel" then
			hall(model, body, "store")
		else
			residential(model, body, SHOPS[model.Name] == true)
		end
	end
end

-- 6. Light: warm afternoon sun, soft haze, slight grade. Originals are kept on Lighting and Atmosphere.
local originalLighting = {}
for _, k in LIGHTING_KEYS do
	local ok, value = pcall(function() return (lighting :: any)[k] end)
	if ok then originalLighting[k] = encode(value) end
end
lighting:SetAttribute(ORIGINAL, http:JSONEncode(originalLighting))
local wanted = {Brightness = 2.4, Ambient = rgb(78, 76, 82), OutdoorAmbient = rgb(132, 128, 128), ColorShift_Top = rgb(255, 240, 220),
	ColorShift_Bottom = rgb(0, 0, 0), EnvironmentDiffuseScale = 0.9, EnvironmentSpecularScale = 0.6, ShadowSoftness = 0.3,
	ExposureCompensation = 0.1}
local lightFailures: {string} = {}
for k, value in wanted do
	if not pcall(function() (lighting :: any)[k] = value end) then table.insert(lightFailures, k) end
end
if atmosphere then
	local before = {}
	for _, k in {"Density", "Offset", "Color", "Decay", "Glare", "Haze"} do before[k] = encode((atmosphere :: any)[k]) end
	atmosphere:SetAttribute(ORIGINAL, http:JSONEncode(before))
	atmosphere.Density, atmosphere.Offset, atmosphere.Glare, atmosphere.Haze = 0.24, 0.1, 0.15, 0.9
	atmosphere.Color, atmosphere.Decay = rgb(204, 214, 226), rgb(120, 130, 148)
end
local gradeEffect = Instance.new("ColorCorrectionEffect")
gradeEffect.Name = "MA01Grade"
gradeEffect.Brightness, gradeEffect.Contrast, gradeEffect.Saturation = 0.01, 0.08, 0.06
gradeEffect.TintColor = rgb(255, 250, 242)
gradeEffect.Parent = lighting

art:SetAttribute("Parts", made)
local kinds: {[string]: number} = {}
for _, kind in built do kinds[kind] = (kinds[kind] or 0) + 1 end
return {mode = "build", restoredBefore = restored, artParts = made, perGroup = counts, restyled = restyled, buildings = kinds,
	skipped = skipped, lightFailures = lightFailures}
