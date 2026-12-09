--!strict
-- MA-04: HQ series 1 (assets/hq) as the visible layer of the wares and of the first belt.
-- The measured greybox views stay the ware's body: their parts keep names, attributes, envelope, signs and welds
-- (probes, status signs, vehicle slots); they only turn invisible. The HQ model from ServerStorage.HQ1Import (scaled
-- and repaired once in Studio, pivot = centre of its underside) is cloned into the view as "Art" at the same pivot.
-- Every HQ ware lies inside its greybox envelope (also in Roblox's bounding box, see thicken), so bounds, gaps and
-- fits stay as measured.
-- Without the template (HQ1Import missing) the greybox stays visible. Beistelltisch01 has no HQ series yet.
local ServerStorage = game:GetService("ServerStorage")
local WareArt = {}
local SCALE = 25 / 7
local PAD_HEIGHT = 0.90 -- DIMENSIONS: transfer surface above the floor; the HQ belt stands on the floor
local WARES: {[string]: string} = {
	Holzpaket = "Holzpaket01",
	Bausatz = "Hocker01_Kit",
	Rohhocker = "Hocker01_Raw",
	Fertig = "Hocker01_Finish",
	Karton = "Hockerkarton01",
}
local BELT_KEEP = {Puffermarke = true} -- the buffer mark stays a visible hint on the HQ belt

local function template(name: string): Model?
	local import = ServerStorage:FindFirstChild("HQ1Import")
	local found = import and import:FindFirstChild(name)
	return if found and found:IsA("Model") then found else nil
end

local function place(source: Model, pivot: CFrame, parent: Instance): Model
	local art = source:Clone()
	art.Name = "Art"
	art:PivotTo(pivot)
	for _, item in art:GetDescendants() do
		if item:IsA("BasePart") then
			item.Anchored = true
			item.CanCollide, item.CanTouch, item.CanQuery = false, false, false
			item.Massless = true
			item:SetAttribute("ArtPiece", true)
		end
	end
	art.Parent = parent
	return art
end

local function hide(part: BasePart)
	part.Transparency = 1
	part.CastShadow = false
end

-- Model:GetBoundingBox counts every part at least MIN_BOX studs thick. The HQ label plates are 1.2 mm thin; the one on
-- the kit sits on the front edge and would push the ware's box 3 mm past its envelope. Thin parts of a ware therefore
-- grow inward to MIN_BOX along their thin axis; the outer face stays where it is, the extra depth lies inside the ware.
local MIN_BOX = 0.05
local function thicken(art: Model)
	local centre = art:GetPivot().Position
	for _, item in art:GetDescendants() do
		if not item:IsA("BasePart") then continue end
		local size, frame = item.Size, item.CFrame
		for _, axis in {"X", "Y", "Z"} do
			local thin = (size :: any)[axis] :: number
			if thin >= MIN_BOX then continue end
			local direction = if axis == "X" then frame.RightVector elseif axis == "Y" then frame.UpVector else frame.LookVector
			local outward = if (frame.Position - centre):Dot(direction) >= 0 then 1 else -1
			frame += direction * (-outward * (MIN_BOX - thin) / 2)
			size = Vector3.new(if axis == "X" then MIN_BOX else size.X, if axis == "Y" then MIN_BOX else size.Y,
				if axis == "Z" then MIN_BOX else size.Z)
		end
		item.Size, item.CFrame = size, frame
	end
end

-- Dresses a fresh ware view; returns the art model or nil when the greybox stays visible.
function WareArt.dressWare(view: Model, support: CFrame, stage: string, recipeId: string?): Model?
	if recipeId == "Beistelltisch01" then return nil end
	local name = WARES[stage]
	local source = if name then template(name) else nil
	if not source then return nil end
	for _, item in view:GetDescendants() do
		if item:IsA("BasePart") then
			hide(item)
		elseif item:IsA("Frame") then
			item.Visible = false -- greybox carton pictogram; the HQ carton prints its own, batch text stays
		end
	end
	local art = place(source, support, view)
	thicken(art)
	return art
end

-- Dresses the first belt (BeltRoute.spawn): Band01_030 for the 0.30 m gap, Band01_1m for a 1 m gap.
-- `bridge` is the belt frame at the pad surface (X along the flow), `length` the gap in studs.
function WareArt.dressBelt(model: Model, bridge: CFrame, length: number): Model?
	local meters = length / SCALE
	local name = if math.abs(meters - 0.30) < 0.02 then "Band01_030" elseif math.abs(meters - 1.0) < 0.02 then "Band01_1m" else nil
	local source = if name then template(name) else nil
	if not source then return nil end
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") and not BELT_KEEP[item.Name] then hide(item) end
	end
	return place(source, bridge * CFrame.new(0, -PAD_HEIGHT * SCALE, 0), model)
end

return table.freeze(WareArt)
