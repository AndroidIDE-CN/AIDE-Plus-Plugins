-- Reads INI files; main.lua loads it with require "lib.ini"
local M = {}

local function escape(s)
  return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"):gsub('"', "&quot;"))
end

-- { { name = "section", line = 1, entries = { { key, value, line }, ... } }, ... }; keys before the first section
-- are in a section with an empty name
function M.parse(text)
  local sections = { { name = "", line = 0, entries = {} } }
  local current = sections[1]
  local line = 0
  for raw in (text .. "\n"):gmatch("(.-)\r?\n") do
    line = line + 1
    local s = raw:match("^%s*(.-)%s*$")
    if s ~= "" and not s:match("^[;#]") then
      local section = s:match("^%[(.-)%]$")
      if section then
        current = { name = section, line = line, entries = {} }
        sections[#sections + 1] = current
      else
        local key, value = s:match("^(.-)%s*[=:]%s*(.*)$")
        if key then current.entries[#current.entries + 1] = { key, value, line } end
      end
    end
  end
  return sections
end

function M.html(text, title)
  local out = { "<h3>", escape(title or "INI"), "</h3>" }
  local count = 0
  for _, section in ipairs(M.parse(text)) do
    if #section.entries > 0 then
      if section.name ~= "" then out[#out + 1] = "<h4>[" .. escape(section.name) .. "]</h4>" end
      out[#out + 1] = "<table><tr><th>key</th><th>value</th><th>line</th></tr>"
      for _, e in ipairs(section.entries) do
        count = count + 1
        out[#out + 1] = string.format("<tr><td><code>%s</code></td><td>%s</td><td>%d</td></tr>", escape(e[1]), escape(e[2]), e[3])
      end
      out[#out + 1] = "</table>"
    end
  end
  if count == 0 then out[#out + 1] = "<p><i>(empty)</i></p>" end
  return table.concat(out)
end

-- Entries for Go to, without the path
function M.symbols(text)
  local out = {}
  for _, section in ipairs(M.parse(text)) do
    if section.name ~= "" then
      out[#out + 1] = { name = section.name, kind = "object", line = section.line }
    end
    for _, e in ipairs(section.entries) do
      if e[1] ~= "" then
        out[#out + 1] = { name = e[1], kind = "property", detail = section.name, line = e[3] }
      end
    end
  end
  return out
end

-- The .ini and .cfg files of the project, without build and hidden folders. check is called for every folder and may
-- throw to stop
function M.find(root, check)
  local out = {}
  local File = luajava.bindClass("java.io.File")
  local function walk(dir)
    if check then check() end
    local children = dir:listFiles()
    if children == nil then return end
    for i = 1, children.length do
      local f = children[i]
      local name = f:getName()
      if f:isDirectory() then
        if name ~= "build" and name ~= "node_modules" and name:sub(1, 1) ~= "." then walk(f) end
      elseif name:match("%.ini$") or name:match("%.cfg$") then
        out[#out + 1] = f:getPath()
      end
    end
  end
  walk(luajava.new(File, root))
  return out
end

return M
