-- Runs Path of Building 2 without a window. Called by tools/poe2.py with the cached
-- copy of the PoB program as working directory.
-- args: <character.json | build.xml> <options.json>
-- Results are written as JSON to options.result; "HEADLESS_OK" marks success.
local INPUT, OPTIONS = arg[1], arg[2]

local function read(path)
	local file = assert(io.open(path, "rb"))
	local text = file:read("*a")
	file:close()
	return text
end

local function write(path, text)
	local file = assert(io.open(path, "wb"))
	file:write(text)
	file:close()
end

local function fail(message)
	io.stderr:write("poe2helper: " .. message .. "\n")
	os.exit(1)
end

package.path = "./lua/?.lua;./lua/?/init.lua;" .. package.path

-- Minimal stand-in for lua-utf8, which plain LuaJIT does not ship.
package.preload["lua-utf8"] = function()
	local M = setmetatable({}, { __index = string })
	function M.next(s, i, n)
		local j = (i or 1) + (n or 1)
		if j < 1 or j > #s + 1 then return nil end
		return j, s:byte(j)
	end
	return M
end

dofile("HeadlessWrapper.lua")
local json = require("dkjson")
local opt = assert(json.decode(read(OPTIONS)))

local function frame()
	build.buildFlag = true
	runCallback("OnFrame")
end

local function checkLoaded()
	if __mainObject__.promptMsg then
		fail("PoB could not load the build: " .. tostring(__mainObject__.promptMsg):gsub("%s+", " "))
	end
	if not build.targetVersion then
		fail("this build uses an older passive tree; convert it inside PoB first")
	end
end

local function loadInput()
	local text = read(INPUT)
	if text:match("^%s*<") or text:match("^\239\187\191%s*<") then
		loadBuildFromXML(text, "import")
		checkLoaded()
	else
		local data = assert(json.decode(text))
		local character = data.character or data
		newBuild()
		build.importTab:ImportPassiveTreeAndJewels(character)
		build.importTab:ImportItemsAndSkills(character)
	end
end

local function findGroup(name)
	for index, group in ipairs(build.skillsTab.socketGroupList) do
		for _, gem in ipairs(group.gemList) do
			if gem.nameSpec == name then return group, index end
		end
	end
end

local function selectSkill()
	if not opt.skill or opt.skill == "" then return end -- keep the build's own main skill
	local group, index = findGroup(opt.skill)
	if group then
		build.mainSocketGroup = index
	else
		print("WARNING main skill not found in the build: " .. opt.skill)
	end
end

-- PoB does not parse the "per 1% Chaos Resistance" scaling of the Growing Peril anoint,
-- so it is added as an equivalent custom mod. Verify in game after patches.
local function applyGrowingPeril()
	for _, slot in pairs(build.itemsTab.activeItemSet) do
		local item = type(slot) == "table" and slot.selItemId and build.itemsTab.items[slot.selItemId]
		if item and item.raw and item.raw:find("Allocates Growing Peril", 1, true) then
			local input = build.configTab.input
			local line = string.format("%d%% increased Chaos Damage over Time", build.calcsTab.mainOutput.ChaosResist or 0)
			local mods = input.customMods or ""
			if not mods:find(line, 1, true) then
				input.customMods = mods == "" and line or mods .. "\n" .. line
				build.configTab:BuildModList()
				frame()
			end
			return
		end
	end
end

local function measure(name, out)
	if not out then
		frame()
		out = build.calcsTab.mainOutput
	end
	return {
		name = name,
		dps = math.max(out.CombinedDPS or 0, out.TotalDotDPS or 0),
		ehp = out.TotalEHP or 0, life = out.Life or 0, es = out.EnergyShield or 0, mana = out.Mana or 0,
		phys = out.PhysicalMaximumHitTaken or 0, regen = out.ManaRegenRecovery or out.ManaRegen or 0,
		cost = out.ManaPerSecondCost or 0, recharge = out.EnergyShieldRecharge or 0,
		stun = out.StunThreshold or 0, spirit = out.Spirit or 0, spirit_free = out.SpiritUnreserved or 0,
		fire = out.FireResist or 0, cold = out.ColdResist or 0, light = out.LightningResist or 0,
		chaos = out.ChaosResist or 0,
		str = out.Str or 0, dex = out.Dex or 0, int = out.Int or 0,
		req_str = out.ReqStr or 0, req_dex = out.ReqDex or 0, req_int = out.ReqInt or 0,
	}
end

-- Run fn with one gem list field temporarily changed.
local function withGemLevel(group, level, fn)
	local gem = group.gemList[1]
	local saved = gem.level
	gem.level = level
	build.skillsTab:ProcessSocketGroup(group)
	fn()
	gem.level = saved
	build.skillsTab:ProcessSocketGroup(group)
end

local modes = {}

function modes.mods(result)
	result.rows = { measure("base") }
	local saved = build.configTab.input.customMods
	for _, line in ipairs(opt.mods) do
		local skill, level = line:match("^gem:(.+)=(%d+)$")
		if skill then
			local group
			for _, g in ipairs(build.skillsTab.socketGroupList) do
				if g.gemList[1] and g.gemList[1].nameSpec == skill then group = g end
			end
			if not group then fail("skill not in the build: " .. skill) end
			withGemLevel(group, tonumber(level), function()
				table.insert(result.rows, measure(skill .. " level " .. level))
			end)
		else
			build.configTab.input.customMods = (saved and saved .. "\n" or "") .. line:gsub(";", "\n")
			build.configTab:BuildModList()
			table.insert(result.rows, measure(line))
			build.configTab.input.customMods = saved
			build.configTab:BuildModList()
		end
	end
	table.insert(result.rows, measure("check"))
end

local function makeItem(text)
	-- newer PoB versions construct with new("Item"):Item(); older ones with new("Item") alone
	local ok, item = pcall(function() return new("Item"):Item() end)
	if not ok then item = new("Item") end
	item:ParseRaw(text)
	return item
end

function modes.items(result)
	local tab = build.itemsTab
	result.rows, result.errors = { measure("base") }, {}
	for _, entry in ipairs(opt.items) do
		local saved = {}
		local ok, message = pcall(function()
			for _, slot in ipairs(entry.empty or {}) do
				saved[slot] = tab.slots[slot].selItemId
				tab.slots[slot]:SetSelItemId(0)
			end
			for slot, text in pairs(entry.slots) do
				local control = tab.slots[slot]
				if not control then fail("unknown item slot: " .. slot) end
				saved[slot] = control.selItemId
				local item = makeItem(text)
				assert(item.base, "item base not recognised")
				tab:AddItem(item, true)
				assert(tab:IsItemValidForSlot(item, slot), "this item does not fit in " .. slot)
				control:SetSelItemId(item.id)
			end
			table.insert(result.rows, measure(entry.name))
		end)
		if not ok then table.insert(result.errors, "item " .. entry.name .. ": " .. tostring(message)) end
		for slot, id in pairs(saved) do tab.slots[slot]:SetSelItemId(id) end
	end
	table.insert(result.rows, measure("check"))
end

local function copyTo(target, source)
	for key in pairs(target) do target[key] = nil end
	for key, value in pairs(source) do target[key] = value end
end

function modes.gems(result)
	result.rows, result.errors = { measure("current") }, {}
	for _, swap in ipairs(opt.gems) do
		local group = findGroup(swap.group)
		if not group then fail("skill not in the build: " .. swap.group) end
		local target
		for _, gem in ipairs(group.gemList) do
			if gem.nameSpec == swap.remove then target = gem end
		end
		if not target then fail("support " .. swap.remove .. " is not linked to " .. swap.group) end
		local saved = {}
		copyTo(saved, target)
		target.nameSpec = swap.add
		target.gemId, target.skillId, target.variantId, target.gemData, target.grantedEffect = nil, nil, nil, nil, nil
		build.skillsTab:ProcessSocketGroup(group)
		if target.errMsg then
			table.insert(result.errors, swap.add .. ": " .. tostring(target.errMsg))
		else
			table.insert(result.rows, measure(swap.group .. ": " .. swap.remove .. " -> " .. swap.add))
		end
		copyTo(target, saved)
		build.skillsTab:ProcessSocketGroup(group)
	end
	table.insert(result.rows, measure("check"))
end

local function numbers(out)
	local r = {}
	for key, value in pairs(out) do
		if type(value) == "number" and value == value and math.abs(value) < 1e15 then r[key] = value end
	end
	return r
end

local function ids(set)
	local r = {}
	for node in pairs(set) do r[#r + 1] = node.id end
	table.sort(r)
	return r
end

-- Try every nearby passive (with its whole path) and the removal of every allocated one.
function modes.passives(result)
	local calc, base = build.calcsTab:GetMiscCalculator()
	result.base, result.add, result.remove = numbers(base), {}, {}
	for id, node in pairs(build.spec.nodes) do
		if node.modKey and node.modKey ~= "" and not node.ascendancyName and not node.isQuestReward
			and not build.calcsTab.mainEnv.grantedPassives[id] then
			local set = {}
			if not node.alloc and node.path and (node.pathDist or 99) <= opt.max_distance then
				for _, step in pairs(node.path) do set[step] = true end
				set[node] = true
				table.insert(result.add, { id = id, nodes = ids(set), out = numbers(calc({ addNodes = set }, false)) })
			elseif node.alloc then
				for _, dependent in pairs(node.depends or {}) do
					if dependent.alloc then set[dependent] = true end
				end
				set[node] = true
				table.insert(result.remove, { id = id, mode = node.allocMode or 0, nodes = ids(set),
					out = numbers(calc({ removeNodes = set }, false)) })
			end
		end
	end
end

function modes.simulate(result)
	local calc, base = build.calcsTab:GetMiscCalculator()
	result.base, result.trades = numbers(base), {}
	for _, trade in ipairs(opt.trades) do
		local add, remove = {}, {}
		for _, id in ipairs(trade.add) do add[assert(build.spec.nodes[id], "unknown node " .. id)] = true end
		for _, id in ipairs(trade.remove) do remove[assert(build.spec.nodes[id], "unknown node " .. id)] = true end
		table.insert(result.trades, { name = trade.name,
			out = numbers(calc({ addNodes = add, removeNodes = remove }, false)) })
	end
end

-- Recalculated XML plus the in-game Build Planner file.
function modes.build()
	write(opt.xml_out, (assert(build:SaveDB("code"))))
	local ok, exporter = pcall(require, "Modules.BuildExportPoE2")
	if not ok then return end
	local done, message = exporter.WriteFile(build, opt.build_out,
		{ name = opt.name, author = opt.author, description = opt.description, useGeneratedItemText = true },
		{ specIndex = build.treeTab.activeSpec, skillSetId = build.skillsTab.activeSkillSetId,
			itemSetId = build.itemsTab.activeItemSetId })
	if not done then print("WARNING Build Planner export failed: " .. tostring(message)) end
end

loadInput()
for key, value in pairs(opt.config or {}) do build.configTab.input[key] = value end
build.configTab:BuildModList()
selectSkill()
build.modFlag = true
frame()
if not build.calcsTab or not build.calcsTab.mainOutput then fail("PoB produced no calculation") end
applyGrowingPeril()

local result = {}
assert(modes[opt.mode], "unknown mode")(result)
write(opt.result, next(result) and json.encode(result) or "{}")
print("HEADLESS_OK")
os.exit(0)
