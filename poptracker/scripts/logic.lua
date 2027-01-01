local MOVES = { climb = 1, roar = 2, roll = 4, slash = 8, throw = 16 }

local function has(code) return Tracker:ProviderCountForCode(code) > 0 end

local function moves()
  local known = 0
  for code, bit in pairs(MOVES) do
    if has(code) then known = known + bit end
  end
  return known
end

-- Pride Rock opens once enough of the other levels can be cleared
function pride_rock()
  local known, count = moves(), 0
  for level = 0, 8 do
    if has("level" .. level) then
      for _, need in ipairs(CLEAR_NEEDS[level]) do
        if need & known == need then
          count = count + 1
          break
        end
      end
    end
  end
  return count >= Tracker:ProviderCountForCode("needed")
end
