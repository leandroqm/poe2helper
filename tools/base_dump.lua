-- Extracts mods, essences and runes from the PoB data files, one JSON object per line.
-- args: <PoB folder>. Read only.
local root = arg[1]
package.path = root .. "/lua/?.lua;" .. package.path
local json = require("dkjson")

local function out(kind, title, text)
	io.write(json.encode({ type = kind, title = title, text = text }), "\n")
end

local function load_(name)
	local ok, result = pcall(dofile, root .. "/Data/" .. name .. ".lua")
	if ok and type(result) == "table" then return result end
	io.stderr:write("skipped " .. name .. "\n")
	return {}
end

local function lines(mod)
	local t = {}
	for _, line in ipairs(mod) do
		if type(line) == "string" then t[#t + 1] = line end
	end
	return table.concat(t, " / ")
end

local mods = {}
local modFiles = {
	ModItem = "item mod", ModVeiled = "desecrated mod", ModJewel = "jewel mod",
	ModCorrupted = "corrupted mod", ModCharm = "charm mod", ModFlask = "flask mod",
}
for file, kind in pairs(modFiles) do
	for id, mod in pairs(load_(file)) do
		mods[id] = lines(mod)
		local places = {}
		for i, key in ipairs(mod.weightKey or {}) do
			if (mod.weightVal or {})[i] ~= 0 then places[#places + 1] = key end
		end
		out(kind, id .. " " .. (mod.affix or ""), string.format("%s | %s | iLvl %s | on: %s | tags: %s",
			lines(mod), mod.type or "-", tostring(mod.level), table.concat(places, ", "),
			table.concat(mod.modTags or {}, ", ")))
	end
end

for _, file in ipairs({ "Essence", "LiquidEmotions" }) do
	for _, entry in pairs(load_(file)) do
		local t = {}
		for slot, id in pairs(entry.mods or {}) do
			if type(id) == "table" then
				for key, value in pairs(id) do
					t[#t + 1] = slot .. " (" .. key .. "): " .. (mods[value] or tostring(value))
				end
			else
				t[#t + 1] = slot .. ": " .. (mods[id] or tostring(id))
			end
		end
		table.sort(t)
		out(file == "Essence" and "essence" or "liquid emotion", entry.name or "?", table.concat(t, "; "))
	end
end

for name, slots in pairs(load_("ModRunes")) do
	local t = {}
	for slot, mod in pairs(slots) do
		if type(mod) == "table" then t[#t + 1] = slot .. ": " .. lines(mod) end
	end
	table.sort(t)
	out("rune/soul core", name, table.concat(t, "; "))
end
