--!strict
-- P04-04: pure versioned loading boundary. No active registry, startup or storage access.
-- A trusted reader returns the raw saved value (nil only for confirmed absence), or throws.
local State = require(script.Parent.State)
local Recipes = require(script.Parent.Recipes)
local Equipment = require(script.Parent.Equipment)

export type WorkerHire = {revision: number, price: number, assigned: boolean?, route: string?}
export type BeltPermit = {revision: number, price: number, sourceId: string, targetId: string, stopped: boolean?}
export type Progress = {version: number, selectedRecipeId: string, selectedRecipeVersion: number,
	language: string?, buildStage: number?, yard: {built: {[string]: boolean}}?,
	guide: number?, company: {first: number, second: number, color: number}?,
	rebirth: {run: number, gems: number, perks: {[string]: number}, goals: {[string]: boolean}}?,
	stats: {[string]: number}?, life: {[string]: number}?, targets: {[string]: number}?,
	shop: {receipts: {string}?, boost: number?, extra: number?}?, firstWorker: WorkerHire?, firstBelt: BeltPermit?, equipment: {[string]: Equipment.Owned}?}
export type Envelope = {profileVersion: number, state: State.Profile, progress: Progress}
export type Result = {ok: boolean, code: string, message: string, ready: boolean,
	key: string?, origin: string?, data: Envelope?}

local Profiles = {}
Profiles.VERSION = 1
Profiles.PROGRESS_VERSION = 1
local MAX_INTEGER = 9007199254740991
local ENVELOPE_FIELDS = {profileVersion=true, state=true, progress=true}
local PROGRESS_FIELDS = {version=true, selectedRecipeId=true, selectedRecipeVersion=true, firstWorker=true, firstBelt=true,
	equipment=true, language=true, buildStage=true, yard=true, guide=true, company=true, rebirth=true, stats=true,
	life=true, targets=true, shop=true, off=true}
local WORKER_HIRE_FIELDS = {revision=true, price=true, assigned=true, route=true}
local BELT_PERMIT_FIELDS = {revision=true, price=true, sourceId=true, targetId=true, stopped=true}
local EQUIPMENT_FIELDS = {revision=true, price=true}
local YARD_FIELDS = {built=true}
local OFF_FIELDS = {music=true, arrows=true}
local COMPANY_FIELDS = {first=true, second=true, color=true}
local STATS_FIELDS = {income=true, spent=true, sold=true, Stool=true, StoolSold=true, Chair=true, ChairSold=true,
	Table=true, TableSold=true, Closet=true, ClosetSold=true, Sofa=true, SofaSold=true, Vitrine=true, VitrineSold=true,
	Bed=true, BedSold=true, Dresser=true, DresserSold=true,
	Market=true, MarketSold=true}
-- Master<kind> counts the sold masterpieces per kind of furniture, packed all cartons. Every twentieth is a masterpiece.
local LIFE_FIELDS = {sold=true, produced=true, packed=true, revenue=true, MasterStool=true, MasterChair=true, MasterTable=true,
	MasterCloset=true, MasterSofa=true, MasterVitrine=true, MasterBed=true, MasterDresser=true}
local TARGET_FIELDS = {d=true, d1=true, d2=true, d3=true, dDone=true, w=true, w1=true, w2=true, w3=true, wDone=true}
local SHOP_FIELDS = {receipts=true, boost=true, extra=true}
local REBIRTH_FIELDS = {run=true, gems=true, perks=true, goals=true}
local MESSAGES: {[string]: string} = {
	LOADED="Gespeichertes Profil geladen; wirtschaftliche Freigabe steht noch aus.",
	INITIALIZED="Fehlendes Profil bestätigt und Startmuster erstellt; noch nicht gespeichert oder freigegeben.",
	INVALID_OWNER="Die Eigentümerkennung ist ungültig.",
	INVALID_READER="Der serverseitige Lesezugriff fehlt.",
	LOAD_FAILED="Der Spielstand konnte nicht geladen werden. Wirtschaftliche Aktionen bleiben gesperrt.",
	INVALID_PROFILE="Das gespeicherte Profil hat ein ungültiges Format.",
	UNSUPPORTED_PROFILE_VERSION="Diese Profilversion wird noch nicht unterstützt.",
	UNSUPPORTED_STATE_VERSION="Diese Bestandsversion wird noch nicht unterstützt.",
	INVALID_PROGRESS="Der gespeicherte Werkstattfortschritt ist ungültig.",
	INVALID_STATE="Der gespeicherte Warenbestand ist ungültig.",
	OWNER_MISMATCH="Das gespeicherte Profil gehört zu einem anderen Eigentümer.",
	INVALID_INITIALIZER="Die serverseitige Startdatenerzeugung ist ungültig.",
	INITIALIZATION_FAILED="Die Startdaten konnten nicht erstellt werden. Wirtschaftliche Aktionen bleiben gesperrt.",
}

local function positiveInteger(value: any): boolean
	return type(value)=="number" and value==value and value>=1 and value<=MAX_INTEGER and value%1==0
end
local function plain(value: any): boolean
	return type(value)=="table" and getmetatable(value)==nil
end
local function record(value: any, fields: {[string]: boolean}): boolean
	if not plain(value) then return false end
	for key in value do if not fields[key] then return false end end
	return true
end
local function response(code: string, key: string?, origin: string?): Result
	return {ok=code=="LOADED" or code=="INITIALIZED", code=code, message=MESSAGES[code],
		ready=false, key=key, origin=origin}
end
local function validate(data: any, ownerUserId: number): string?
	if not record(data, ENVELOPE_FIELDS) or not positiveInteger(data.profileVersion) then return "INVALID_PROFILE" end
	if data.profileVersion~=Profiles.VERSION then return "UNSUPPORTED_PROFILE_VERSION" end
	local progress=data.progress
	-- P10-02: any registered recipe may be selected; its version must match the registered one.
	local selected=if type(progress)=="table" then Recipes.get(progress.selectedRecipeId) else nil
	if not record(progress, PROGRESS_FIELDS) or progress.version~=Profiles.PROGRESS_VERSION
		or not selected or progress.selectedRecipeVersion~=selected.version then
		return "INVALID_PROGRESS"
	end
	if not plain(data.state) then return "INVALID_STATE" end
	if data.state.schemaVersion~=State.SCHEMA_VERSION then return "UNSUPPORTED_STATE_VERSION" end
	if data.state.ownerUserId~=ownerUserId then return "OWNER_MISMATCH" end
	if not State.validate(data.state) then return "INVALID_STATE" end
	-- MA-04T: absent on older saves. Each paid stage requires at least one state revision.
	local stage=progress.buildStage
	if stage~=nil and (not positiveInteger(stage) or stage>9 or stage>data.state.revision) then
		return "INVALID_PROGRESS"
	end
	-- SYS-01: absent until the starter kit is collected. The build catalogue checks names and order.
	if progress.language~=nil and not table.find({"en","de","es","fr","pt","it","pl"}, progress.language) then
		return "INVALID_PROGRESS"
	end
	-- F15: what the player has switched off. Absent while everything is on.
	if progress.off~=nil then
		if not record(progress.off, OFF_FIELDS) then return "INVALID_PROGRESS" end
		for _, value in progress.off do if value~=true then return "INVALID_PROGRESS" end end
	end
	-- R0-02: absent on older saves. 1 to 5 is the tutorial sale that comes next, 6 finished, 0 skipped.
	local guide=progress.guide
	if guide~=nil and guide~=0 and (not positiveInteger(guide) or guide>6) then return "INVALID_PROGRESS" end
	local company=progress.company
	if company~=nil then
		if not record(company, COMPANY_FIELDS) then return "INVALID_PROGRESS" end
		for key in COMPANY_FIELDS do
			if not positiveInteger(company[key]) or company[key]>99 then return "INVALID_PROGRESS" end
		end
	end
	-- RB-01: absent before the first milestone sale. The economy checks the names.
	local rebirth=progress.rebirth
	if rebirth~=nil then
		if not record(rebirth, REBIRTH_FIELDS) or not plain(rebirth.perks) or not plain(rebirth.goals)
			or (rebirth.run~=0 and (not positiveInteger(rebirth.run) or rebirth.run>5))
			or (rebirth.gems~=0 and not positiveInteger(rebirth.gems)) then return "INVALID_PROGRESS" end
		for id, level in rebirth.perks do
			if type(id)~="string" or #id==0 or #id>32 or not positiveInteger(level) or level>99 then return "INVALID_PROGRESS" end
		end
		for id, done in rebirth.goals do
			if type(id)~="string" or #id==0 or #id>32 or done~=true then return "INVALID_PROGRESS" end
		end
	end
	-- R1-01: totals of the current run for the office.
	if progress.stats~=nil then
		if not record(progress.stats, STATS_FIELDS) then return "INVALID_PROGRESS" end
		for _, n in progress.stats do if not positiveInteger(n) then return "INVALID_PROGRESS" end end
	end
	-- R5-01: totals over all runs, and the start values of the daily and weekly targets.
	for name, fields in {life=LIFE_FIELDS, targets=TARGET_FIELDS} do
		local saved=progress[name]
		if saved~=nil then
			if not record(saved, fields) then return "INVALID_PROGRESS" end
			for _, n in saved do if not positiveInteger(n) then return "INVALID_PROGRESS" end end
		end
	end
	local targets=progress.targets
	if targets~=nil and (not targets.d or not targets.w or (targets.dDone or 0)>7 or (targets.wDone or 0)>7) then return "INVALID_PROGRESS" end
	-- F9: absent until the first purchase with Robux. The numbers of the last purchases, seconds of a big order, bought dollars of the run.
	local shop=progress.shop
	if shop~=nil then
		if not record(shop, SHOP_FIELDS) or (shop.receipts~=nil and not plain(shop.receipts)) then return "INVALID_PROGRESS" end
		for _, key in {"boost", "extra"} do
			if shop[key]~=nil and not positiveInteger(shop[key]) then return "INVALID_PROGRESS" end
		end
		local receipts=shop.receipts or {}
		local count=0
		for index, receipt in receipts do
			count+=1
			if not positiveInteger(index) or index>100 or type(receipt)~="string" or #receipt==0 or #receipt>64 then return "INVALID_PROGRESS" end
		end
		if count~=#receipts then return "INVALID_PROGRESS" end
	end
	local yard=progress.yard
	if yard~=nil then
		if not record(yard, YARD_FIELDS) or not plain(yard.built) then return "INVALID_PROGRESS" end
		local paid=1
		for id, owned in yard.built do
			if type(id)~="string" or #id==0 or #id>32 or owned~=true then return "INVALID_PROGRESS" end
			paid+=1
		end
		if paid>data.state.revision then return "INVALID_PROGRESS" end
	end
	local worker=progress.firstWorker
	if worker~=nil and (not record(worker, WORKER_HIRE_FIELDS) or not positiveInteger(worker.price)
		or not positiveInteger(worker.revision) or worker.revision>data.state.revision
		or (worker.assigned~=nil and worker.assigned~=true)
		or (worker.assigned==true and worker.revision==data.state.revision)
		-- P09-06: only the Finish leg can replace the saw leg, and only once the belt exists.
		or (worker.route~=nil and (worker.route~="Finish" or worker.assigned~=true or progress.firstBelt==nil))) then
		return "INVALID_PROGRESS"
	end
	local belt=progress.firstBelt
	if belt~=nil and (not record(belt, BELT_PERMIT_FIELDS) or not positiveInteger(belt.price)
		or not positiveInteger(belt.revision) or belt.revision>data.state.revision
		or (belt.stopped~=nil and belt.stopped~=true)
		or belt.sourceId~=State.FIRST_BELT.source or belt.targetId~=State.FIRST_BELT.target) then
		return "INVALID_PROGRESS"
	end
	-- P10-04: only registered equipment, each bought at a revision the state has reached.
	local equipment=progress.equipment
	if equipment~=nil then
		if not plain(equipment) then return "INVALID_PROGRESS" end
		for id, owned in equipment do
			if not Equipment.get(id) or not record(owned, EQUIPMENT_FIELDS) or not positiveInteger(owned.price)
				or not positiveInteger(owned.revision) or owned.revision>data.state.revision then
				return "INVALID_PROGRESS"
			end
		end
	end
	return nil
end
-- Validation bounds every record's depth and rejects metatables/cycles before this copy.
-- ponytail: full copies suit small profiles; review size/receipt policy before real profile activation.
local function copy(value: any): any
	if type(value)~="table" then return value end
	local result: any={}
	for key, item in value do result[key]=copy(item) end
	return result
end
local function initialData(ownerUserId: number): Envelope
	-- A non-economic schema specimen, not balanced game start data or a durable creation.
	return {profileVersion=Profiles.VERSION, state=State.newProfile(ownerUserId),
		progress={version=Profiles.PROGRESS_VERSION, selectedRecipeId=Recipes.DEFAULT_ID, selectedRecipeVersion=1}}
end

function Profiles.load(ownerUserId: any, readProfile: any, initialize: any?): Result
	if not positiveInteger(ownerUserId) then return response("INVALID_OWNER", nil, nil) end
	-- Fixed decimal formatting prevents scientific notation for large safe integer keys.
	local key="Player_" .. string.format("%.0f", ownerUserId)
	if type(readProfile)~="function" then return response("INVALID_READER", key, nil) end
	local readOk, data=pcall(readProfile, key)
	if not readOk then return response("LOAD_FAILED", key, nil) end
	local absent=data==nil
	local origin=if absent then "Absent" else "Existing"
	if absent then
		if initialize~=nil and type(initialize)~="function" then return response("INVALID_INITIALIZER", key, origin) end
		local createOk, created=pcall(initialize or initialData, ownerUserId)
		if not createOk then return response("INITIALIZATION_FAILED", key, origin) end
		data=created
	end
	local invalid=validate(data, ownerUserId)
	if invalid then return response(invalid, key, origin) end
	local loaded=response(if absent then "INITIALIZED" else "LOADED", key, origin)
	-- No yield/callback between validation and detachment; never publish into a caller's live store.
	loaded.data=copy(data)
	return loaded
end

return table.freeze(Profiles)
