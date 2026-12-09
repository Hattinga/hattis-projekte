--!strict
-- MA-02b: writes the road network of the MA-02 height plan as JSON (stdout) for the Blender street builder.
-- Run from assets/streets/tools with the local Luau CLI. Plan and segment list are temporary copies (gitignored): the
-- plan from the repo, the segments from the local MA-02 harness (.local/ma-02-harness, the RoadSegments list of the city).
--   cp ../../../tools/studio/ma-02-plan.luau Plan.luau
--   cp ../../../.local/ma-02-harness/Segments.luau segments.luau   (then delete its line: local Plan = require("./Plan"))
--   ../../../.local/luau-0.747/bin/luau.exe export_network.luau > ../network.json
-- The result, ../network.json, is versioned and is the input of layout.py.
-- Pieces carry the same a/b/ha/hb as the RoadSegments parts in Studio (MA-02 builder, step 3).
local Plan = require("./Plan")
local segments = require("./segments")

local function encode(value: any, out: {string})
	local t = type(value)
	if t == "number" then
		if value == math.floor(value) and math.abs(value) < 1e9 then
			table.insert(out, string.format("%d", value))
		else
			table.insert(out, string.format("%.5f", value))
		end
	elseif t == "string" then
		table.insert(out, '"' .. value:gsub('[%c"\\]', function(c) return string.format("\\u%04x", string.byte(c)) end) .. '"')
	elseif t == "boolean" then
		table.insert(out, if value then "true" else "false")
	elseif t == "nil" then
		table.insert(out, "null")
	elseif t == "table" then
		if #value > 0 or next(value) == nil then
			table.insert(out, "[")
			for i, v in value do
				if i > 1 then table.insert(out, ",") end
				encode(v, out)
			end
			table.insert(out, "]")
		else
			local keys = {}
			for k in value do table.insert(keys, tostring(k)) end
			table.sort(keys)
			table.insert(out, "{")
			for i, k in keys do
				if i > 1 then table.insert(out, ",") end
				encode(k, out)
				table.insert(out, ":")
				encode(value[k], out)
			end
			table.insert(out, "}")
		end
	else
		error("cannot encode " .. t)
	end
end

local plan = Plan.solve(segments)
local pieces = {}
for _, p in plan.pieces do
	table.insert(pieces, {segment = p.segment, index = p.index, street = p.street, a = {p.a.x, p.a.z}, b = {p.b.x, p.b.z},
		ha = p.ha, hb = p.hb, width = p.width, walks = p.walks, flat = p.flat, owner = p.owner or "", route = p.route})
end
table.sort(pieces, function(p, q)
	if p.segment ~= q.segment then return p.segment < q.segment end
	return p.index < q.index
end)
local segs = {}
for _, s in segments do
	table.insert(segs, {name = s.name, street = s.street, a = {s.a.x, s.a.z}, b = {s.b.x, s.b.z}, width = s.width, walks = s.walks})
end
local nodes = {}
for k, h in plan.nodeHeight do nodes[k] = h end
local out = {}
encode({source = "tools/studio/ma-02-plan.luau + assets/streets/tools/segments.luau", segments = segs, pieces = pieces,
	nodeHeight = nodes, terraceHeight = plan.terraceHeight, stats = plan.stats}, out)
print(table.concat(out))
