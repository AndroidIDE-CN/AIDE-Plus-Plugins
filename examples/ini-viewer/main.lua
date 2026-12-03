-- Entry script, named by "lua" in aide-plugin.json. The global table `aide` is described in docs/plugin-api.md.
local ini = require "lib.ini"

-- hasFeature itself came with host API 9; asking first keeps the plugin usable on older versions
local function has(feature)
  return aide.hasFeature and aide.hasFeature(feature)
end

-- File preview: .ini and .cfg files opened from the file list or inside an archive
aide.filePreview {
  id = "com.example.ini.file",
  extensions = { "ini", "cfg" },
  previewText = false, -- true opens the preview instead of the editor
  render = function(path, text, name, entry)
    return ini.html(text, name)
  end,
}

-- Editor preview: the button in the top right corner, refreshed while typing
aide.editorPreview {
  id = "com.example.ini.editor",
  extensions = { "ini", "cfg" },
  title = "INI",
  render = function(path, text)
    return ini.html(text, path and path:match("[^/]+$") or "INI")
  end,
}

-- Markdown preview: keys written as <kbd>
aide.markdown {
  id = "com.example.ini.kbd",
  css = "kbd{display:inline-block;padding:1px 6px;border:1px solid #9e9e9e;border-bottom-width:2px;border-radius:4px;font:12px monospace}",
}

-- Run menu: an action for the whole project
if has("projectAction") then
  aide.projectAction {
    id = "com.example.ini.count",
    title = "Count INI files",
    run = function(root, task)
      local files = ini.find(root, function() task:checkCancelled() end)
      if #files == 0 then
        task:skip("No .ini or .cfg files")
        return nil
      end
      for _, path in ipairs(files) do task:output(path) end
      task:output(#files .. " files")
    end,
  }
end

-- Go to: sections and keys of the project's INI files. AIDE+ matches and sorts, so it is enough to leave out
-- what cannot match
if has("gotoProvider") then
  aide.gotoProvider {
    id = "com.example.ini.goto",
    title = "INI",
    search = function(query, root, limit)
      local out, first = {}, query:sub(1, 1):lower()
      for _, path in ipairs(ini.find(root)) do
        local file = io.open(path, "r")
        if file then
          local text = file:read("*a")
          file:close()
          for _, item in ipairs(ini.symbols(text)) do
            if item.name:lower():find(first, 1, true) then
              item.path = path
              out[#out + 1] = item
              if #out >= limit then return out end
            end
          end
        end
      end
      return out
    end,
  }
end

-- A small course in courses/
if has("coursePack") then
  aide.coursePack("courses")
end

aide.onUnload(function()
  aide.log("unloaded")
end)
