-- Lays out collection pages from their front matter, and places the generated tables.
local str = pandoc.utils.stringify

local function inl(v)
  local t = pandoc.utils.type(v)
  if t == "Inlines" then return v end
  if t == "Blocks" then return pandoc.utils.blocks_to_inlines(v) end
  return pandoc.Inlines(str(v))
end
local function link(text, url) return pandoc.Link(inl(text), url) end
local function join(list)
  local out = {}
  for _, v in ipairs(list) do out[#out + 1] = str(v) end
  return pandoc.Inlines(table.concat(out, ", "))
end

-- Puts a table made by build.py where a page has ::: {.generated table="name"}
function Div(el)
  if not el.classes:includes("generated") then return nil end
  local path = pandoc.path.join({ quarto.project.directory, "_generated", el.attributes.table .. ".html" })
  local file = assert(io.open(path, "r"), "Missing " .. path .. ". Run python3 _tools/build.py")
  local body = file:read("a")
  file:close()
  return pandoc.RawBlock("html", body)
end

function Pandoc(doc)
  local m = doc.meta
  if not (m.holder and m.sources) then return nil end
  local out = pandoc.Blocks({})
  local function section(title, items)
    local dl = {}
    for _, it in ipairs(items) do
      if it[2] then dl[#dl + 1] = { pandoc.Inlines(it[1]), { it[2] } } end
    end
    if #dl == 0 then return end
    out:insert(pandoc.Header(2, title, pandoc.Attr(title:lower():gsub("%W+", "-"))))
    out:insert(pandoc.Div({ pandoc.DefinitionList(dl) }, pandoc.Attr("", { "record" })))
  end
  local function para(v) return v and pandoc.Blocks({ pandoc.Plain(inl(v)) }) end
  local function anchor(url, text) return url and pandoc.Blocks({ pandoc.Plain({ link(text or str(url), str(url)) }) }) end
  local function links(list)
    if not list then return nil end
    local items = {}
    for _, l in ipairs(list) do items[#items + 1] = { pandoc.Plain({ link(l.text, str(l.url)) }) } end
    return pandoc.BulletList(items)
  end

  local status = {
    ["Published source"] = "These details come from published sources. The holder has not checked them.",
    ["Confirmed by holder"] = "The holder has confirmed these details.",
    ["Unconfirmed"] = "These details have not been confirmed. Treat them as a lead.",
  }
  local y, mo, d = str(m.checked):match("(%d+)-(%d+)-(%d+)")
  local months = { "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December" }
  local when = tonumber(d) .. " " .. months[tonumber(mo)] .. " " .. y
  out:insert(pandoc.Div({ pandoc.Para(pandoc.Inlines(status[str(m.status)] .. " Last checked " .. when .. ".")) }, pandoc.Attr("", { "status" })))

  local periods
  if m.periods then
    local items = {}
    for _, p in ipairs(m.periods) do
      local a, b = str(p.from), str(p.to)
      local span = a == b and a or (b == "present" and a .. " to present" or a .. " to " .. b)
      items[#items + 1] = { pandoc.Plain(pandoc.Inlines(span .. ": ") .. inl(p.label)) }
    end
    periods = pandoc.Blocks({ pandoc.BulletList(items) })
    if m.dates_note then periods:insert(pandoc.Para(inl(m.dates_note))) end
  else
    periods = para("Not published.")
  end

  section("Holder", { { "Held by", para(m.holder) }, { "Location", para(m.place) }, { "Website", anchor(m.url) } })
  section("Coverage", { { "Area", para(join(m.areas)) }, { "Sampling years", periods }, { "Sites", para(m.sites) } })
  section("Samples", { { "Number held", para(m.samples) }, { "Depth", para(m.depth) }, { "Kept as", para(join(m.kept)) }, { "Storage and preparation", para(m.material) } })
  section("Access", { { "How to ask", para(m.access) }, { "Request form", anchor(m.request_form, "Download the request form") } })
  local c = m.contact
  section("Contact", {
    { "Name", para(c.name) },
    { "Email", c.email and anchor("mailto:" .. str(c.email), str(c.email)) },
    { "Phone", para(c.phone) }, { "Note", para(c.note) } })
  if m.notes then
    out:insert(pandoc.Header(2, "Notes", pandoc.Attr("notes"))); out:insert(pandoc.Para(inl(m.notes)))
  end
  if m.linked then
    out:insert(pandoc.Header(2, "Related data", pandoc.Attr("related-data"))); out:insert(links(m.linked))
  end
  out:insert(pandoc.Header(2, "Sources", pandoc.Attr("sources"))); out:insert(links(m.sources))
  out:extend(doc.blocks)
  return pandoc.Pandoc(out, m)
end
