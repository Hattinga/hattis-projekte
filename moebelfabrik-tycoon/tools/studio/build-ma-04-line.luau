-- MA-04: HQ series 1 stations as the visible layer of the production line. Edit datamodel only; in Studio as
-- ServerStorage.ToolRun.MA04Line. Returns run(mode): "apply" (default), "revert" or "measure". Re-runnable.
--
-- The four HQ stations (ServerStorage.HQ1Import: Saege01, Montagebank01, Finishplatz01, Packtisch01, scaled and
-- repaired in Studio, pivot = centre of the footprint on the floor) stand in Workspace.P02LineArt exactly over the
-- greybox station bodies of Workspace.P02Line: their pads at 0.90 m meet the greybox pads, inlet -X along the flow
-- (greybox Input -> Output), operator side -Z on the side of the station sign. The greybox body and the three pads
-- keep collision, query and the Transfer attachments but turn invisible; every changed part keeps its starting state
-- in MA04Original. Stores, signs, floor marks and routes stay as they are. The wares and the first belt get their HQ
-- look at run time (src/server/WareArt.luau).
local ServerStorage = game:GetService("ServerStorage")
local http = game:GetService("HttpService")

local STATIONS: {[string]: string} = {Saege = "Saege01", Montage = "Montagebank01", Finish = "Finishplatz01", Packen = "Packtisch01"}
local HIDE = {Body = true, Input = true, Process = true, Output = true}

return function(mode: string?): {[string]: any}
	assert(game.PlaceId == 79033653140107 and game.GameId == 10776116608, "Wrong test place")
	assert(not game:GetService("RunService"):IsRunning(), "Run in Edit")
	mode = mode or "apply"
	local line = workspace:FindFirstChild("P02Line") :: Model
	assert(line and line:FindFirstChild("Stations"), "Workspace.P02Line.Stations missing")
	local S = (line:GetAttribute("MetersToStuds") :: number?) or 25 / 7
	local ORIGINAL, ADDED = "MA04Original", "MA04Added"
	local import = ServerStorage:FindFirstChild("HQ1Import")

	local function measure(): {[string]: any}
		local art = workspace:FindFirstChild("P02LineArt")
		local stations, worstPad, worstName, hidden, solid = 0, 0, "", 0, 0
		if art then
			for _, model in art:GetChildren() do
				if not model:IsA("Model") then continue end
				stations += 1
				local station = line.Stations:FindFirstChild(model.Name)
				local body = station and station:FindFirstChild("Body")
				if body and body:IsA("BasePart") then
					-- pad surface of the greybox (body top + pad) against the HQ pad height 0.90 m above the art pivot
					local pivot = model:GetPivot()
					for _, padName in {"Input", "Process", "Output"} do
						for _, pad in station:GetChildren() do
							if pad.Name == padName and pad:IsA("BasePart") and pad.Size.X > 0.5 * S then
								local top = pivot:PointToObjectSpace(pad.Position + Vector3.new(0, pad.Size.Y / 2, 0)) / S
								local e = math.abs(top.Y - 0.90)
								if e > worstPad then worstPad, worstName = e, model.Name .. "." .. padName end
							end
						end
					end
				end
				for _, d in model:GetDescendants() do
					if d:IsA("BasePart") and (d.CanCollide or d.CanQuery or d.CanTouch) then solid += 1 end
				end
			end
		end
		for _, d in line:GetDescendants() do
			if d:IsA("BasePart") and d:GetAttribute(ORIGINAL) ~= nil and d.Transparency >= 1 then hidden += 1 end
		end
		return {artStations = stations, padHeightErrorMm = math.floor(worstPad * 1e5 + 0.5) / 100, padWorst = worstName,
			hiddenGreybox = hidden, solidArtParts = solid}
	end

	local function revert(): {[string]: any}
		local removed, restored = 0, 0
		local art = workspace:FindFirstChild("P02LineArt")
		if art and art:GetAttribute(ADDED) then art:Destroy(); removed += 1 end
		for _, d in line:GetDescendants() do
			local saved = d:GetAttribute(ORIGINAL)
			if d:IsA("BasePart") and type(saved) == "string" then
				local t = http:JSONDecode(saved)
				d.Transparency, d.CastShadow = t.t, t.cs
				d:SetAttribute(ORIGINAL, nil)
				restored += 1
			end
		end
		line:SetAttribute("MA04Applied", nil)
		return {removed = removed, restored = restored}
	end

	if mode == "measure" then return {mode = "measure", check = measure()} end
	local reverted = revert()
	if mode == "revert" then
		game:GetService("ChangeHistoryService"):SetWaypoint("MA-04 line revert")
		return {mode = "revert", reverted = reverted, check = measure()}
	end
	assert(import, "ServerStorage.HQ1Import missing")

	local art = Instance.new("Model")
	art.Name = "P02LineArt"
	art:SetAttribute(ADDED, true)
	art:SetAttribute("Builder", "tools/studio/build-ma-04-line.luau")
	local placed: {[string]: any} = {}
	for stationName, templateName in STATIONS do
		local station = line.Stations:FindFirstChild(stationName)
		local body = station and station:FindFirstChild("Body")
		local template = import:FindFirstChild(templateName)
		assert(station and body and body:IsA("BasePart"), "Station body missing: " .. stationName)
		assert(template and template:IsA("Model"), "HQ template missing: " .. templateName)
		local input, output
		for _, pad in station:GetChildren() do
			if pad:IsA("BasePart") and pad.Size.X > 0.5 * S then
				if pad.Name == "Input" then input = pad elseif pad.Name == "Output" then output = pad end
			end
		end
		assert(input and output, "Station pads missing: " .. stationName)
		local flow = (output.Position - input.Position) * Vector3.new(1, 0, 1)
		local floor = (body.CFrame * CFrame.new(0, -body.Size.Y / 2, 0)).Position
		local pivot = CFrame.fromMatrix(floor, flow.Unit, Vector3.yAxis) -- X along the flow, Z = X x Y
		-- the sign shows the operator side; the HQ operator side is -Z
		local sign = station:FindFirstChild("Label")
		local operatorOk = true
		if sign and sign:IsA("BasePart") then
			operatorOk = pivot:PointToObjectSpace(sign.Position).Z < 0
		end
		local model = template:Clone()
		model.Name = stationName
		model:PivotTo(pivot)
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored, d.CanCollide, d.CanTouch, d.CanQuery = true, false, false, false
			end
		end
		model.Parent = art
		for _, d in station:GetChildren() do
			if d:IsA("BasePart") and HIDE[d.Name] and (d.Name == "Body" or d.Size.X > 0.5 * S) then
				if d:GetAttribute(ORIGINAL) == nil then
					d:SetAttribute(ORIGINAL, http:JSONEncode({t = d.Transparency, cs = d.CastShadow}))
				end
				d.Transparency, d.CastShadow = 1, false
			end
		end
		placed[stationName] = {template = templateName, operatorSideMatchesSign = operatorOk,
			yaw = math.deg(math.atan2(-flow.Z, flow.X))}
	end
	art.Parent = workspace
	line:SetAttribute("MA04Applied", true)
	game:GetService("ChangeHistoryService"):SetWaypoint("MA-04 line")
	return {mode = "apply", placed = placed, reverted = reverted, check = measure()}
end
