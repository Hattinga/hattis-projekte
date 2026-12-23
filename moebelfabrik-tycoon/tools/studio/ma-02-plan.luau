--!strict
-- MA-02 height plan of the town. Pure Luau (no engine types): runs in the Luau CLI and as ServerStorage.ToolRun.MA02Plan.
-- Local metres relative to CityGreybox.OriginStuds: x east, z south, height up.
--
-- Roads first: every road segment is cut where its centre line crosses a terrace edge or a junction pad. Pieces inside a
-- terrace or a junction pad are level, the rest carry the slope. Node heights follow a south-facing slope down to the
-- Muehlbach, limited to ROUTE_SLOPE on the delivery route and STREET_SLOPE elsewhere. The starter workshop terrace is
-- pinned to 0. The terrain then follows the roads and terraces and may be steeper in between.
local Plan = {}

export type P = {x: number, z: number}
export type Segment = {name: string, street: string, a: P, b: P, width: number, walks: boolean}
export type Terrace = {name: string, x: number, z: number, w: number, d: number, height: number?, yard: string?}
export type Piece = {segment: string, index: number, street: string, a: P, b: P, ha: number, hb: number, width: number,
	walks: boolean, flat: boolean, owner: string?, route: boolean, limit: number, t0: number, t1: number}

Plan.ROUTE_SLOPE = 0.06
Plan.STREET_SLOPE = 0.08
Plan.EMBANKMENT = 0.6 -- terrain slope next to roads (31 degrees)
Plan.WALL_STEP = 0.35 -- a terrace edge gets a retaining wall above this height difference
Plan.WALL_THICKNESS = 0.6
-- A street of another height inside a terrace gets a retaining wall along its edge; the ground under the wall and 0.3 m
-- behind it stays at the wall foot, so the drawn terrain steps behind the wall and not across the sidewalk.
Plan.CORRIDOR_WALL = Plan.WALL_THICKNESS + 0.3
Plan.EXTENT = 240 -- terrain covers -EXTENT..EXTENT on both axes
Plan.FLOOR = -15 -- terrain bottom and the lowered baseplate top

Plan.TERRACES = {
	{name = "West", x = -73, z = -15, w = 34, d = 32, height = 0, yard = "Tischlerei_West"},
	{name = "Nord", x = -12, z = -87, w = 28, d = 28, yard = "Tischlerei_Nord"},
	{name = "Sued", x = -51, z = 76, w = 32, d = 36, yard = "Tischlerei_Sued"},
	{name = "Ost", x = 100, z = 25, w = 20, d = 40, yard = "Tischlerei_Ost"},
	{name = "Holz", x = -112, z = 77, w = 28, d = 36, yard = "Holzlieferant"},
	{name = "Handel", x = 74, z = 80, w = 34, d = 36, yard = "Moebelhandel"},
	{name = "Privat", x = 8, z = 78, w = 20, d = 18, yard = "Privatkunden"},
	-- The square together with its row of shops on the north side, so the shops stand at square level.
	{name = "Markt", x = 5.5, z = -48.25, w = 36, d = 28.5},
} :: {Terrace}
-- Delivery route of P06-08/P07-08/P10-05 (yard centres).
Plan.ROUTE = {"Tischlerei_West", "Holzlieferant", "Tischlerei_West", "Moebelhandel", "Privatkunden", "Tischlerei_West"}

local function smoothstep(a: number, b: number, t: number): number
	local u = math.clamp((t - a) / (b - a), 0, 1)
	return u * u * (3 - 2 * u)
end
Plan.smoothstep = smoothstep
local function key(p: P): string return string.format("%.2f,%.2f", p.x, p.z) end
Plan.key = key
local function lerpP(a: P, b: P, t: number): P return {x = a.x + (b.x - a.x) * t, z = a.z + (b.z - a.z) * t} end
local function dist(a: P, b: P): number return math.sqrt((a.x - b.x) ^ 2 + (a.z - b.z) ^ 2) end

-- The brook in the valley south of the town; water falls from east to west.
function Plan.brookZ(x: number): number return 116 + 4 * math.sin(x / 31) end
function Plan.waterLevel(x: number): number return -8.6 + 1.0 * math.tanh(x / 90) end

-- The free slope: high in the north, falling to the brook, a knoll at the market, a gentle rise to the east, hills around.
function Plan.base(x: number, z: number): number
	local h = -7.0 * math.tanh((z - 10) / 62) + 3.2 * smoothstep(-30, -105, z) + 1.6 * math.tanh(x / 80)
		+ 2.2 * math.exp(-((x - 4) ^ 2 + (z + 45) ^ 2) / (2 * 26 ^ 2))
		+ 0.9 * math.sin(x / 37 + 0.6) * math.cos(z / 41)
	-- Hills outside the town, beyond the brook in the south.
	local dx = math.max(-130 - x, 0, x - 130)
	local dzN = math.max(-108 - z, 0)
	local dzS = math.max(z - (Plan.brookZ(x) + 6), 0)
	local outside = math.sqrt(dx * dx + dzN * dzN)
	h += 22 * smoothstep(0, 85, outside) * (0.75 + 0.25 * math.sin(x / 47) * math.cos(z / 53))
	h += 20 * smoothstep(0, 70, dzS) * (0.8 + 0.2 * math.sin(x / 41 + 1.3))
	-- Back down to the floor at the edge of the terrain.
	local edge = math.max(math.abs(x), math.abs(z))
	local fade = smoothstep(Plan.EXTENT - 45, Plan.EXTENT - 2, edge)
	return h * (1 - fade) + (Plan.FLOOR + 1) * fade
end

local function inRect(t: Terrace, p: P, margin: number): boolean
	return math.abs(p.x - t.x) <= t.w / 2 + margin and math.abs(p.z - t.z) <= t.d / 2 + margin
end
Plan.inRect = inRect
-- Parameter interval of segment a-b inside rectangle t (Liang-Barsky); nil when the centre line misses it.
local function clip(a: P, b: P, t: Terrace): (number?, number?)
	local x0, x1, z0, z1 = t.x - t.w / 2, t.x + t.w / 2, t.z - t.d / 2, t.z + t.d / 2
	local dx, dz = b.x - a.x, b.z - a.z
	local t0, t1 = 0, 1
	for _, pq in {{-dx, a.x - x0}, {dx, x1 - a.x}, {-dz, a.z - z0}, {dz, z1 - a.z}} do
		local p, q = pq[1], pq[2]
		if p == 0 then
			if q < 0 then return nil, nil end
		else
			local r = q / p
			if p < 0 then
				if r > t1 then return nil, nil elseif r > t0 then t0 = r end
			else
				if r < t0 then return nil, nil elseif r < t1 then t1 = r end
			end
		end
	end
	return t0, t1
end

-- Union-find over node keys.
local function finder()
	local parent: {[string]: string} = {}
	local function find(k: string): string
		local p = parent[k]
		if p == nil then parent[k] = k; return k end
		if p == k then return k end
		local r = find(p)
		parent[k] = r
		return r
	end
	local function union(a: string, b: string)
		local ra, rb = find(a), find(b)
		if ra ~= rb then parent[rb] = ra end
	end
	return find, union, parent
end

-- Build the plan from the road segments (one per RoadSegments part).
function Plan.solve(segments: {Segment})
	-- 1. Graph and junctions on the original segments.
	local incident: {[string]: {Segment}} = {}
	local at: {[string]: P} = {}
	for _, s in segments do
		for _, p in {s.a, s.b} do
			local k = key(p)
			at[k] = p
			incident[k] = incident[k] or {}
			table.insert(incident[k], s)
		end
	end
	local junctionRadius: {[string]: number} = {}
	for k, list in incident do
		local streets: {[string]: boolean} = {}
		local count, widest = 0, 0
		for _, s in list do
			if not streets[s.street] then streets[s.street] = true; count += 1 end
			widest = math.max(widest, s.width)
		end
		if #list >= 3 or (#list == 2 and count == 2) then junctionRadius[k] = widest / 2 + (if #list >= 3 then 1.2 else 0.6) end
	end
	local function terraceOf(p: P): Terrace?
		for _, t in Plan.TERRACES do if inRect(t, p, 0.3) then return t end end
		return nil
	end

	-- 2. Cut segments into pieces.
	local pieces: {Piece} = {}
	for _, s in segments do
		local L = dist(s.a, s.b)
		local cuts = {0, 1}
		local ra, rb = junctionRadius[key(s.a)], junctionRadius[key(s.b)]
		if ra then table.insert(cuts, ra / L) end
		if rb then table.insert(cuts, 1 - rb / L) end
		for _, t in Plan.TERRACES do
			local t0, t1 = clip(s.a, s.b, t)
			if t0 and t1 and (t1 - t0) * L > 0.5 then table.insert(cuts, t0); table.insert(cuts, t1) end
		end
		table.sort(cuts)
		local kept = {0}
		for _, c in cuts do
			if c > kept[#kept] + 1.0 / L and c < 1 - 1.0 / L then table.insert(kept, c) end
		end
		table.insert(kept, 1)
		for i = 1, #kept - 1 do
			local t0, t1 = kept[i], kept[i + 1]
			local a, b = lerpP(s.a, s.b, t0), lerpP(s.a, s.b, t1)
			local mid = lerpP(a, b, 0.5)
			local owner: string? = nil
			local terrace = terraceOf(mid)
			if terrace then
				owner = terrace.name
			elseif ra and dist(mid, s.a) < ra then
				owner = "J:" .. key(s.a)
			elseif rb and dist(mid, s.b) < rb then
				owner = "J:" .. key(s.b)
			end
			table.insert(pieces, {segment = s.name, index = i, street = s.street, a = a, b = b, ha = 0, hb = 0, width = s.width,
				walks = s.walks, flat = owner ~= nil, owner = owner, route = false, limit = Plan.STREET_SLOPE, t0 = t0, t1 = t1})
		end
	end

	-- 3. Groups: level pieces tie their ends together; nodes inside a terrace join the terrace.
	local find, union = finder()
	for _, t in Plan.TERRACES do find("T:" .. t.name) end
	local nodes: {[string]: P} = {}
	for _, piece in pieces do
		local ka, kb = key(piece.a), key(piece.b)
		nodes[ka], nodes[kb] = piece.a, piece.b
		if piece.flat then union(ka, kb); union(ka, if piece.owner and piece.owner:sub(1, 2) == "J:" then piece.owner else "T:" .. (piece.owner :: string)) end
	end
	for k, p in nodes do
		local t = terraceOf(p)
		if t then union("T:" .. t.name, k) end
	end

	-- 4. Delivery route (Dijkstra over pieces, 2D lengths) gets the stricter limit.
	local adj: {[string]: {{to: string, w: number, piece: Piece}}} = {}
	for _, piece in pieces do
		local ka, kb = key(piece.a), key(piece.b)
		local w = dist(piece.a, piece.b)
		adj[ka] = adj[ka] or {}; adj[kb] = adj[kb] or {}
		table.insert(adj[ka], {to = kb, w = w, piece = piece})
		table.insert(adj[kb], {to = ka, w = w, piece = piece})
	end
	local yardNode: {[string]: string} = {}
	for _, t in Plan.TERRACES do
		if t.yard then
			-- The yard centre is the end of its access road.
			local best, bd = nil, math.huge
			for k, p in nodes do
				local d = 0
				for _, s in segments do
					if (s.street:match("^Zufahrt") or s.street == "Holzweg") and key(s.b) == k then d = -1 end
				end
				if d < 0 and inRect(t, p, 0.3) then
					local dd = dist(p, {x = t.x, z = t.z})
					if dd < bd then best, bd = k, dd end
				end
			end
			if best then yardNode[t.yard] = best end
		end
	end
	local routeLength = 0
	for leg = 1, #Plan.ROUTE - 1 do
		local from, to = yardNode[Plan.ROUTE[leg]], yardNode[Plan.ROUTE[leg + 1]]
		assert(from and to, "Route yard missing: " .. Plan.ROUTE[leg] .. " / " .. Plan.ROUTE[leg + 1])
		local d: {[string]: number} = {[from] = 0}
		local prev: {[string]: {to: string, w: number, piece: Piece}} = {}
		local prevNode: {[string]: string} = {}
		local done: {[string]: boolean} = {}
		while true do
			local best, bd = nil, math.huge
			for k, v in d do if not done[k] and v < bd then best, bd = k, v end end
			assert(best, "No route")
			if best == to then break end
			done[best] = true
			for _, e in adj[best] or {} do
				if not done[e.to] and bd + e.w < (d[e.to] or math.huge) then d[e.to] = bd + e.w; prev[e.to] = e; prevNode[e.to] = best end
			end
		end
		routeLength += d[to]
		local k = to
		while prev[k] do prev[k].piece.route = true; k = prevNode[k] end
	end
	for _, piece in pieces do if piece.route then piece.limit = Plan.ROUTE_SLOPE end end

	-- 5. Solve group heights: pull to the free slope, smooth along roads, project onto the slope limits.
	type Edge = {a: string, b: string, len: number, limit: number}
	local edges: {Edge} = {}
	local groupOf: {[string]: string} = {}
	local members: {[string]: {P}} = {}
	for k, p in nodes do
		local g = find(k)
		groupOf[k] = g
		members[g] = members[g] or {}
		table.insert(members[g], p)
	end
	local terraceGroup: {[string]: string} = {}
	for _, t in Plan.TERRACES do
		local g = find("T:" .. t.name)
		terraceGroup[t.name] = g
		members[g] = members[g] or {}
	end
	for _, piece in pieces do
		if not piece.flat then
			local ga, gb = groupOf[key(piece.a)], groupOf[key(piece.b)]
			if ga ~= gb then table.insert(edges, {a = ga, b = gb, len = dist(piece.a, piece.b), limit = piece.limit}) end
		end
	end
	local target: {[string]: number} = {}
	local pinned: {[string]: number} = {}
	local h: {[string]: number} = {}
	for g, list in members do
		local sum = 0
		for _, p in list do sum += Plan.base(p.x, p.z) end
		target[g] = if #list > 0 then sum / #list else 0
	end
	for _, t in Plan.TERRACES do
		local g = terraceGroup[t.name]
		if t.height then pinned[g] = t.height
		else target[g] = Plan.base(t.x, t.z) end
	end
	for g in members do h[g] = pinned[g] or target[g] end
	local neighbours: {[string]: {{g: string, len: number}}} = {}
	for _, e in edges do
		neighbours[e.a] = neighbours[e.a] or {}; neighbours[e.b] = neighbours[e.b] or {}
		table.insert(neighbours[e.a], {g = e.b, len = e.len}); table.insert(neighbours[e.b], {g = e.a, len = e.len})
	end
	local function project(): number
		local worst = 0
		for _, e in edges do
			local d = h[e.b] - h[e.a]
			local lim = e.limit * e.len
			local excess = math.abs(d) - lim
			if excess > 0 then
				worst = math.max(worst, excess / e.len)
				local fa, fb = if pinned[e.a] then 0 else 1, if pinned[e.b] then 0 else 1
				if fa + fb > 0 then
					local s = if d > 0 then 1 else -1
					h[e.a] += s * excess * fa / (fa + fb)
					h[e.b] -= s * excess * fb / (fa + fb)
				end
			end
		end
		return worst
	end
	for iteration = 1, 1500 do
		local pull = 0.04 * (1 - iteration / 1500)
		for g in members do
			if not pinned[g] then
				h[g] += pull * (target[g] - h[g])
				local list = neighbours[g]
				if list and #list == 2 then
					local a, b = list[1], list[2]
					local mid = (h[a.g] * b.len + h[b.g] * a.len) / (a.len + b.len)
					h[g] += 0.25 * (mid - h[g])
				end
			end
		end
		project()
	end
	local worst = 0
	for _ = 1, 4000 do
		worst = project()
		if worst < 1e-7 then break end
	end

	-- 6. Results.
	local nodeHeight: {[string]: number} = {}
	for k in nodes do nodeHeight[k] = h[groupOf[k]] end
	local terraceHeight: {[string]: number} = {}
	for _, t in Plan.TERRACES do terraceHeight[t.name] = h[terraceGroup[t.name]] end
	local maxSlope, maxRoute, minH, maxH = 0, 0, math.huge, -math.huge
	for _, piece in pieces do
		piece.ha, piece.hb = nodeHeight[key(piece.a)], nodeHeight[key(piece.b)]
		local slope = math.abs(piece.hb - piece.ha) / dist(piece.a, piece.b)
		maxSlope = math.max(maxSlope, slope)
		if piece.route then maxRoute = math.max(maxRoute, slope) end
		minH, maxH = math.min(minH, piece.ha, piece.hb), math.max(maxH, piece.ha, piece.hb)
	end
	return {
		pieces = pieces, nodeHeight = nodeHeight, terraceHeight = terraceHeight, junctionRadius = junctionRadius,
		yardNode = yardNode, stats = {pieces = #pieces, segments = #segments, maxSlope = maxSlope, maxRouteSlope = maxRoute,
			minRoad = minH, maxRoad = maxH, residual = worst, routeLength = routeLength},
	}
end

export type Plan = typeof(Plan.solve({}))

-- Terrain. -----------------------------------------------------------------------------------------------------------
-- prepare() indexes the pieces; height(x, z) gives the terrain surface and a material tag.
local CELL = 10
local REACH = 32

-- The free slope is steeper than the streets may be. The town surface therefore follows the solved streets and
-- terraces: the difference (solved - free slope) is spread with a Gaussian (sigma 16 m) on a 4 m grid and added back,
-- fading to the plain free slope (and the hills) far from any street.
local CORRECTION_STEP = 4
local SIGMA = 16
local function correctionGrid(plan: Plan): {[number]: number}
	type Sample = {x: number, z: number, c: number}
	local samples: {Sample} = {}
	for _, piece in plan.pieces do
		local L = dist(piece.a, piece.b)
		local n = math.max(1, math.ceil(L / 3))
		for i = 0, n do
			local u = i / n
			local x, z = piece.a.x + (piece.b.x - piece.a.x) * u, piece.a.z + (piece.b.z - piece.a.z) * u
			table.insert(samples, {x = x, z = z, c = piece.ha + (piece.hb - piece.ha) * u - Plan.base(x, z)})
		end
	end
	for _, t in Plan.TERRACES do
		local T = plan.terraceHeight[t.name]
		for x = t.x - t.w / 2, t.x + t.w / 2 + 1e-6, 3 do
			for z = t.z - t.d / 2, t.z + t.d / 2 + 1e-6, 3 do
				table.insert(samples, {x = x, z = z, c = T - Plan.base(x, z)})
			end
		end
	end
	local bucket: {[number]: {Sample}} = {}
	local B = 3 * SIGMA
	for _, s in samples do
		local k = math.floor(s.x / B) * 4096 + math.floor(s.z / B)
		bucket[k] = bucket[k] or {}
		table.insert(bucket[k], s)
	end
	local grid: {[number]: number} = {}
	local n = math.ceil(Plan.EXTENT / CORRECTION_STEP)
	for i = -n, n do
		for j = -n, n do
			local x, z = i * CORRECTION_STEP, j * CORRECTION_STEP
			local sw, swc = 0.1, 0
			local bx, bz = math.floor(x / B), math.floor(z / B)
			for cx = bx - 1, bx + 1 do
				for cz = bz - 1, bz + 1 do
					for _, s in bucket[cx * 4096 + cz] or {} do
						local d2 = (s.x - x) ^ 2 + (s.z - z) ^ 2
						if d2 < B * B then
							local w = math.exp(-d2 / (2 * SIGMA * SIGMA))
							sw += w; swc += w * s.c
						end
					end
				end
			end
			grid[i * 4096 + j] = swc / sw
		end
	end
	return grid
end

function Plan.prepare(plan: Plan)
	local grid: {[number]: {Piece}} = {}
	local correction = correctionGrid(plan)
	local function cellKey(cx: number, cz: number): number return cx * 4096 + cz end
	for _, piece in plan.pieces do
		local reach = piece.width / 2 + (if piece.walks then 1.5 else 0) + REACH
		local x0, x1 = math.min(piece.a.x, piece.b.x) - reach, math.max(piece.a.x, piece.b.x) + reach
		local z0, z1 = math.min(piece.a.z, piece.b.z) - reach, math.max(piece.a.z, piece.b.z) + reach
		for cx = math.floor(x0 / CELL), math.floor(x1 / CELL) do
			for cz = math.floor(z0 / CELL), math.floor(z1 / CELL) do
				local k = cellKey(cx, cz)
				grid[k] = grid[k] or {}
				table.insert(grid[k], piece)
			end
		end
	end
	-- Streets of another terrace or none that reach into a terrace rectangle (with their walls and a voxel of margin).
	local crossing: {[string]: {Piece}} = {}
	for _, t in Plan.TERRACES do
		local list = {}
		for _, piece in plan.pieces do
			if piece.owner ~= t.name then
				local reach = piece.width / 2 + (if piece.walks then 1.5 else 0) + Plan.CORRIDOR_WALL + 1.2
				for s = 0, 10 do
					if inRect(t, lerpP(piece.a, piece.b, s / 10), reach) then table.insert(list, piece); break end
				end
			end
		end
		crossing[t.name] = list
	end
	return {plan = plan, grid = grid, cellKey = cellKey, correction = correction, pads = {} :: {Pad}, crossing = crossing}
end

-- Perpendicular distance outside the corridor (road plus sidewalks) of a piece and the road height there; nil beyond the
-- piece ends, where the neighbouring piece takes over.
function Plan.corridorOffset(piece: Piece, x: number, z: number): (number?, number)
	local ax, az = piece.a.x, piece.a.z
	local dx, dz = piece.b.x - ax, piece.b.z - az
	local t = ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)
	if t < 0 or t > 1 then return nil, 0 end
	local dc = math.sqrt((x - ax - dx * t) ^ 2 + (z - az - dz * t) ^ 2)
	return dc - (piece.width / 2 + (if piece.walks then 1.5 else 0)), piece.ha + (piece.hb - piece.ha) * t
end

-- Building pads: a footprint (centre, unit vector along the width, width, depth) and the ground level of the building.
-- The terrain inside the footprint (plus PAD_MARGIN) is cut down to that level; the plinth covers the valley side.
export type Pad = {x: number, z: number, ux: number, uz: number, w: number, d: number, level: number}
Plan.PAD_MARGIN = 0.4
local PAD_CUT = 0.8 -- the most the uphill ground may stand above a building's ground level
Plan.PAD_CUT = PAD_CUT

local function inPad(p: Pad, x: number, z: number, margin: number): boolean
	local rx, rz = x - p.x, z - p.z
	local along = rx * p.ux + rz * p.uz
	local across = -rx * p.uz + rz * p.ux
	return math.abs(along) <= p.w / 2 + margin and math.abs(across) <= p.d / 2 + margin
end

-- Ground level for a house: just above the ground in front of it, cutting at most PAD_CUT into the slope behind.
-- front is the unit vector out of the front wall. Returns level, lowest ground under the footprint, and highest.
function Plan.houseLevel(prep: Prepared, p: Pad, fx: number, fz: number): (number, number, number)
	local hi: number, lo: number = -math.huge, math.huge
	for i = 0, 8 do
		for j = 0, 8 do
			local a, c = (i / 8 - 0.5) * (p.w + 0.4), (j / 8 - 0.5) * (p.d + 0.4)
			local x, z = p.x + a * p.ux - c * p.uz, p.z + a * p.uz + c * p.ux
			local h: number = Plan.height(prep, x, z)
			hi, lo = math.max(hi, h), math.min(lo, h)
		end
	end
	local front: number = Plan.height(prep, p.x + fx * (p.d / 2 + 0.8), p.z + fz * (p.d / 2 + 0.8))
	return math.max(front + 0.05, hi - PAD_CUT), lo, hi
end

function Plan.addPad(prep: Prepared, pad: Pad)
	table.insert(prep.pads, pad)
end
export type Prepared = typeof(Plan.prepare((nil :: any) :: Plan))

-- The town surface without roads and terraces: free slope plus the bilinear correction.
function Plan.surface(prep: Prepared, x: number, z: number): number
	local fx, fz = x / CORRECTION_STEP, z / CORRECTION_STEP
	local i, j = math.floor(fx), math.floor(fz)
	local u, v = fx - i, fz - j
	local g = prep.correction
	local function at(a: number, b: number): number return g[a * 4096 + b] or 0 end
	local c = (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v
	return Plan.base(x, z) + c
end

-- Road influence at a point: nil when no road is within reach, otherwise the terrain under/next to the roads.
-- Returns height limits (low, high), whether the point is under a road corridor, and that corridor height.
local function roads(prep: Prepared, x: number, z: number): (number, number, number?, number)
	local list = prep.grid[prep.cellKey(math.floor(x / CELL), math.floor(z / CELL))]
	local low, high = -math.huge, math.huge
	local under: number? = nil
	local nearest = math.huge
	if not list then return low, high, under, nearest end
	local k = Plan.EMBANKMENT
	for _, piece in list do
		local ax, az = piece.a.x, piece.a.z
		local dx, dz = piece.b.x - ax, piece.b.z - az
		local len2 = dx * dx + dz * dz
		local t = math.clamp(((x - ax) * dx + (z - az) * dz) / len2, 0, 1)
		local px, pz = ax + dx * t, az + dz * t
		local dc = math.sqrt((x - px) ^ 2 + (z - pz) ^ 2)
		-- Beyond the ends of a piece the distance is measured to the end cap: neighbouring pieces cover the joint.
		local R = piece.ha + (piece.hb - piece.ha) * t
		local edge = piece.width / 2 + (if piece.walks then 1.5 else 0)
		local d = dc - edge
		nearest = math.min(nearest, d)
		if d <= 0 then
			-- Under the asphalt 0.25 m below the surface (inside the 0.5 m road slab); in the sidewalk strip level with the
			-- road, so junction corners without a sidewalk show no trench.
			local corridor = if dc <= piece.width / 2 then R - 0.25 else R - 0.02
			under = if under then math.min(under :: number, corridor) else corridor
		else
			local shoulder = if piece.walks then 0.02 else -0.05
			local free = math.max(d - 1.0, 0)
			low = math.max(low, R + shoulder - k * free)
			high = math.min(high, R + shoulder + k * free)
		end
	end
	return low, high, under, nearest
end

-- A height clamped into the road envelopes (low, high); conflicting envelopes meet halfway.
local function envelope(h: number, low: number, high: number): number
	return if low > high then (low + high) / 2 else math.clamp(h, low, high)
end

-- Field with roads applied (no terraces): the free slope clamped into the road envelopes. Also returns the envelopes.
local function fieldWithRoads(prep: Prepared, x: number, z: number): (number, number, number, number)
	local f = Plan.surface(prep, x, z)
	local low, high, under, nearest = roads(prep, x, z)
	if under then return under, -1, low, high end
	return envelope(f, low, high), nearest, low, high
end
Plan.fieldWithRoads = fieldWithRoads

-- Signed distance outside a terrace rectangle (negative inside) and the nearest edge point.
local function rectDistance(t: Terrace, x: number, z: number): (number, number, number)
	local qx, qz = math.abs(x - t.x) - t.w / 2, math.abs(z - t.z) - t.d / 2
	local outside = math.sqrt(math.max(qx, 0) ^ 2 + math.max(qz, 0) ^ 2)
	local inside = math.min(math.max(qx, qz), 0)
	local ex = math.clamp(x, t.x - t.w / 2, t.x + t.w / 2)
	local ez = math.clamp(z, t.z - t.d / 2, t.z + t.d / 2)
	return outside + inside, ex, ez
end
Plan.rectDistance = rectDistance

-- Ground inside a terrace rectangle (outside any street corridor): the terrace level, cut where a street of another
-- terrace or none runs in. Such a street gets a retaining wall along its edge when it differs by more than WALL_STEP
-- (wall foot under the wall and CORRIDOR_WALL wide), a nearly level one keeps its shoulder and embankment.
local function insideLevel(prep: Prepared, t: Terrace, T: number, x: number, z: number): number
	local h = T - 0.15
	for _, piece in prep.crossing[t.name] do
		local d, R = Plan.corridorOffset(piece, x, z)
		if d then
			if math.abs(R - T) > Plan.WALL_STEP then
				if d <= Plan.CORRIDOR_WALL then h = math.min(h, math.min(T, R) - 0.3) end
			else
				h = math.min(h, R + (if piece.walks then 0.02 else -0.05) + Plan.EMBANKMENT * math.max(d - 1.0, 0))
			end
		end
	end
	return h
end

-- Is there a retaining wall at this terrace edge point? Compares the road-clamped field just outside with the terrace.
function Plan.wallAt(prep: Prepared, t: Terrace, ex: number, ez: number): (boolean, number)
	local T = prep.plan.terraceHeight[t.name]
	local nx = if ex <= t.x - t.w / 2 + 1e-6 then -1 elseif ex >= t.x + t.w / 2 - 1e-6 then 1 else 0
	local nz = if ez <= t.z - t.d / 2 + 1e-6 then -1 elseif ez >= t.z + t.d / 2 - 1e-6 then 1 else 0
	local n = math.sqrt(nx * nx + nz * nz)
	if n == 0 then return false, T end
	local ox, oz = ex + nx / n * (Plan.WALL_THICKNESS + 0.6), ez + nz / n * (Plan.WALL_THICKNESS + 0.6)
	local outside, nearest = fieldWithRoads(prep, ox, oz)
	if nearest < 1.2 then return false, outside end -- roads cross the edge here: no wall
	-- A street that cuts into the terrace behind the edge brings its own embankment or wall.
	if insideLevel(prep, t, T, ex - nx / n * 0.6, ez - nz / n * 0.6) < T - 0.25 then return false, outside end
	return math.abs(outside - T) > Plan.WALL_STEP, outside
end

-- Terrain surface height and material tag ("road", "terrace", "grass", "bank", "bed").
function Plan.height(prep: Prepared, x: number, z: number): (number, string)
	local plan = prep.plan
	local h, nearest, low, high = fieldWithRoads(prep, x, z)
	local tag = if nearest < 0 then "road" else "grass"
	if tag ~= "road" then
		local inside = false
		for _, t in Plan.TERRACES do
			local sd, ex, ez = rectDistance(t, x, z)
			if sd < 6 then
				local T = plan.terraceHeight[t.name]
				if sd <= 0 then
					h, tag, inside = insideLevel(prep, t, T, x, z), "terrace", true
					break
				end
				local wall, outside = Plan.wallAt(prep, t, ex, ez)
				if wall then
					if sd <= Plan.WALL_THICKNESS + 0.3 then h, tag = math.min(T, outside) - 0.3, "terrace" end
				else
					-- No wall: blend from the terrace level into the field over 6 m.
					local w = smoothstep(0, 6, sd)
					h = (T - 0.05) * (1 - w) + h * w
				end
			end
		end
		-- Outside the terraces the blend must not bury a sidewalk or a road edge; inside, the walls above decide.
		if not inside then h = envelope(h, low, high) end
	end
	if tag ~= "road" then
		for _, pad in prep.pads do
			if math.abs(x - pad.x) < pad.w + pad.d and math.abs(z - pad.z) < pad.w + pad.d and inPad(pad, x, z, Plan.PAD_MARGIN) then
				h = math.min(h, pad.level - 0.02)
			end
		end
	end
	-- The brook valley carves below everything else.
	local W = Plan.waterLevel(x)
	local d = math.abs(z - Plan.brookZ(x))
	local bank = W - 1.5 + 1.5 * smoothstep(1.5, 4.5, d) + 0.32 * math.max(d - 4.5, 0) + 0.004 * math.max(d - 4.5, 0) ^ 2
	if bank < h and tag ~= "road" then
		h = bank
		tag = if d < 4.5 then "bed" else "bank"
	end
	return h, tag
end

-- Shrinks an axis-aligned rectangle on terrace t until the ground under it stays at the terrace level (no lower than
-- level - 0.2), also one terrain voxel (1.2 m) around it inside the terrace, where the drawn ground still blends, and no
-- unwalled higher ground lies just outside. A lot plate must not overhang an embankment nor be buried at a corner.
-- Walled and blended terrace edges do not count.
function Plan.levelRect(prep: Prepared, t: Terrace, x0: number, x1: number, z0: number, z1: number, level: number)
	local M, STEP = 1.2, 0.25
	local function low(x: number, z: number): boolean
		for _, o in {{0, 0}, {M, 0}, {-M, 0}, {0, M}, {0, -M}} do
			local px, pz = x + o[1], z + o[2]
			if inRect(t, {x = px, z = pz}, 0) then
				-- Under a street at terrace level the ground lies 0.25 m below the asphalt.
				local h, tag = Plan.height(prep, px, pz)
				if h < level - (if tag == "road" then 0.3 else 0.2) then return true end
			end
		end
		-- Higher ground just outside the terrace where no wall stands (a street too close to the edge) would spill onto
		-- the plate; at a wall the ground 0.6 m out lies at the wall foot.
		for _, o in {{0.6, 0}, {-0.6, 0}, {0, 0.6}, {0, -0.6}} do
			local px, pz = x + o[1], z + o[2]
			if not inRect(t, {x = px, z = pz}, 0) and (Plan.height(prep, px, pz)) > level + 0.3 then return true end
		end
		return false
	end
	local function edgeLow(ax: number, az: number, bx: number, bz: number): number
		local n = math.max(1, math.ceil(math.max(math.abs(bx - ax), math.abs(bz - az)) / 0.5))
		local count = 0
		for i = 0, n do
			if low(ax + (bx - ax) * i / n, az + (bz - az) * i / n) then count += 1 end
		end
		return count
	end
	-- Move the edge with the most low samples inwards, one step at a time, so a cut corner does not eat both edges.
	while x1 - x0 > 2 and z1 - z0 > 2 do
		local counts = {edgeLow(x0, z0, x0, z1), edgeLow(x1, z0, x1, z1), edgeLow(x0, z0, x1, z0), edgeLow(x0, z1, x1, z1)}
		local best = 1
		for i = 2, 4 do if counts[i] > counts[best] then best = i end end
		if counts[best] == 0 then break end
		if best == 1 then x0 += STEP elseif best == 2 then x1 -= STEP elseif best == 3 then z0 += STEP else z1 -= STEP end
	end
	return x0, x1, z0, z1
end

return table.freeze(Plan)
