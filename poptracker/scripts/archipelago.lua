local OPTIONS = { health_checks = "health_pickup_checks", checkpoint_checks = "checkpoint_checks",
                  bonus_stages = "bonus_stages" }
local MOVE_BITS = { climb = 1, roar = 2, roll = 4, slash = 8, throw = 16 }
local last_index = -1
local cleared = {}

local function key(name)
  return string.format(name, Archipelago.TeamNumber or 0, Archipelago.PlayerNumber)
end

local function set_section(code, available)
  local section = Tracker:FindObjectForCode(code)
  if section then
    section.AvailableChestCount = available and section.ChestCount or 0
    if Highlight and section.Highlight ~= nil then section.Highlight = Highlight.None end
  end
end

local function on_clear(slot_data)
  slot_data = slot_data or {}
  last_index = -1
  cleared = {}
  for _, code in pairs(ITEM_CODES) do
    local item = Tracker:FindObjectForCode(code)
    if item.Type == "consumable" then item.AcquiredCount = 0 else item.Active = false end
  end
  Tracker:FindObjectForCode("cleared").AcquiredCount = 0
  for _, code in pairs(LOCATION_CODES) do set_section(code, true) end
  set_section("@Pride Rock/Scar/Goal", true)

  Tracker:FindObjectForCode("level" .. math.floor(slot_data["start_level"] or 0)).Active = true
  local known = math.floor(slot_data["known_moves"] or 0)
  for code, bit in pairs(MOVE_BITS) do
    if known & bit ~= 0 then Tracker:FindObjectForCode(code).Active = true end
  end
  Tracker:FindObjectForCode("needed").AcquiredCount = slot_data["levels_required"] or 6
  Tracker:FindObjectForCode("all_levels").Active = slot_data["goal"] == 1
  for code, option in pairs(OPTIONS) do
    Tracker:FindObjectForCode(code).Active = (slot_data[option] or 1) ~= 0
  end

  if Archipelago.PlayerNumber and Archipelago.PlayerNumber > -1 then
    local keys = { key("lion_king_level_%d_%d"), key("_read_hints_%d_%d"), key("_read_client_status_%d_%d") }
    Archipelago:SetNotify(keys)
    Archipelago:Get(keys)
  end
end

local function on_item(index, item_id)
  if index <= last_index then return end
  last_index = index
  local item = ITEM_CODES[item_id] and Tracker:FindObjectForCode(ITEM_CODES[item_id])
  if not item then return end
  if item.Type == "consumable" then item.AcquiredCount = item.AcquiredCount + 1 else item.Active = true end
end

local function on_location(location_id)
  if LOCATION_CODES[location_id] then set_section(LOCATION_CODES[location_id], false) end
  if CLEAR_IDS[location_id] and not cleared[location_id] then
    cleared[location_id] = true
    local item = Tracker:FindObjectForCode("cleared")
    item.AcquiredCount = item.AcquiredCount + 1
  end
end

local function show_hints(hints)
  if not Highlight or type(hints) ~= "table" then return end
  local looks = { [0] = Highlight.Unspecified, [10] = Highlight.NoPriority, [20] = Highlight.Avoid,
                  [30] = Highlight.Priority, [40] = Highlight.None }
  for _, hint in ipairs(hints) do
    if hint.finding_player == Archipelago.PlayerNumber and LOCATION_CODES[hint.location] then
      local section = Tracker:FindObjectForCode(LOCATION_CODES[hint.location])
      if section then section.Highlight = hint.found and Highlight.None or looks[hint.status] or Highlight.Unspecified end
    end
  end
end

local function on_storage(name, value)
  if name == key("lion_king_level_%d_%d") then
    -- follow Simba from level to level
    if type(value) == "number" then Tracker:UiHint("ActivateTab", TABS[math.floor(value)] or "Levels") end
  elseif name == key("_read_hints_%d_%d") then
    show_hints(value)
  elseif name == key("_read_client_status_%d_%d") and value == 30 then
    set_section("@Pride Rock/Scar/Goal", false)
  end
end

Archipelago:AddClearHandler("lion king clear", on_clear)
Archipelago:AddItemHandler("lion king item", on_item)
Archipelago:AddLocationHandler("lion king location", on_location)
Archipelago:AddRetrievedHandler("lion king retrieved", on_storage)
Archipelago:AddSetReplyHandler("lion king set reply", on_storage)
