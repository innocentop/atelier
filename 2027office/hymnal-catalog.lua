-- Hymnal for the Divine Office: the Melody Catalog and the Index of Authors.
-- Both are worked out from the text of the master file each time the book is compiled,
-- so hymn numbers, occasions, melodies and attributions always agree with the book.
-- The melodies themselves are in chants/melody--N.gabc; their headers give meter, mode, date and source.
local C = {}
local usub, ulen = unicode.utf8.sub, unicode.utf8.len
local ROMAN = {'I','II','III','IV','V','VI','VII','VIII'}

-- how each author stands in the index, and where. A new author who is not listed here is filed as written.
local AUTHORS = {
  ['Adam of St.~Victor'] = {'Adam of St.~Victor'},
  ['Alcuin, O.S.B.'] = {'Alcuin, O.S.B.'},
  ['Anselmo Lentini, O.S.B.'] = {'Lentini, Anselmo, O.S.B.'},
  ['Biagio Verghetti'] = {'Verghetti, Biagio'},
  ['Bl. Alphonsus of Salerno, O.S.B.'] = {'Alphonsus of Salerno, Bl., O.S.B.'},
  ['Charles Rose'] = {'Rose, Charles'},
  ['Constantinus Medici, O.P.'] = {'Constantinus Medici, O.P.'},
  ['Eckbert of Schönau'] = {'Eckbert of Schönau'},
  ['Eustachio Sirena, O.P.'] = {'Sirena, Eustachio, O.P.'},
  ['Evaristo D’Anversa'] = {'Evaristo D’Anversa'},
  ['Filippo Bruni'] = {'Bruni, Filippo'},
  ['Francis Xavier Reuss, C.SS.R.'] = {'Reuss, Francis Xavier, C.SS.R.'},
  ['G. Battista Amalteo'] = {'Amalteo, G. Battista'},
  ['Girolamo Casanate, O.P.'] = {'Casanate, Girolamo, O.P.'},
  ['Gottschalk of Fulda, O.S.B.'] = {'Gottschalk of Fulda, O.S.B.'},
  ['Helisachar'] = {'Helisachar'},
  ['Heribert von Rothenburg'] = {'Heribert von Rothenburg'},
  ['Iacopone da Todi'] = {'Iacopone da Todi'},
  ['Marbodus'] = {'Marbodus'},
  ['Paul the Deacon'] = {'Paul the Deacon'},
  ['Peter Abelard'] = {'Abelard, Peter'},
  ['Pietro Piacenza'] = {'Piacenza, Pietro'},
  ['Pope Leo XIII'] = {'Leo XIII, Pope'},
  ['Pope Urban VIII'] = {'Urban VIII, Pope'},
  ['Prudentius'] = {'Prudentius'},
  ['Rabanus Maurus, O.S.B.'] = {'Rabanus Maurus, O.S.B.'},
  ['Sedulius'] = {'Sedulius'},
  ['Silvio Antoniano'] = {'Antoniano, Silvio'},
  ['St.~Ambrose'] = {'Ambrose, St.'},
  ['St.~Bede the Venerable, O.S.B.'] = {'Bede the Venerable, St., O.S.B.'},
  ['St.~Bernard of Clairvaux, O.Cist.'] = {'Bernard of Clairvaux, St., O.Cist.'},
  ['St.~Fulbert of Chartres'] = {'Fulbert of Chartres, St.'},
  ['St.~Gregory the Great'] = {'Gregory the Great, St.'},
  ['St.~Hilary of Poitiers'] = {'Hilary of Poitiers, St.'},
  ['St.~Nicetas of Remesiana'] = {'Nicetas of Remesiana, St.'},
  ['St.~Odo of Cluny'] = {'Odo of Cluny, St.'},
  ['St.~Paulinus of Aquileia'] = {'Paulinus of Aquileia, St.'},
  ['St.~Peter Damian, O.S.B. Camald.'] = {'Peter Damian, St., O.S.B. Camald.'},
  ['St.~Peter the Venerable of Cluny'] = {'Peter the Venerable of Cluny, St.'},
  ['St.~Robert Bellarmine, S.J.'] = {'Bellarmine, Robert, St., S.J.'},
  ['St.~Thomas Aquinas, O.P.'] = {'Thomas Aquinas, St., O.P.'},
  ['St.~Vitalis of Savigny, O.S.B.'] = {'Vitalis of Savigny, St., O.S.B.'},
  ['Thomas of Celano, O.F.M.'] = {'Thomas of Celano, O.F.M.'},
  ['Venantius Fortunatus'] = {'Venantius Fortunatus'},
  ['Vittorio Genovesi, S.J.'] = {'Genovesi, Vittorio, S.J.'},
  ['Walafrid Strabo, O.S.B.'] = {'Walafrid Strabo, O.S.B.'},
}

local function readfile(name)
  local p = kpse.find_file(name, 'tex') or name
  local f = io.open(p, 'rb'); if not f then return nil end
  local s = f:read('*a'); f:close(); return s
end
local function trim(s) return (s:gsub('^%s+', ''):gsub('%s+$', '')) end
-- the braced group that opens at position i: its contents, and the position after it
local function group(s, i)
  local b = s:match('^%b{}', i); if not b then return nil, i end
  return b:sub(2, -2), i + #b
end
local function after(s, what)          -- contents of the group that follows the literal text
  local _, e = s:find(what, 1, true); if not e then return nil end
  return (group(s, e + 1))
end

-- chapters in which the sections are only days of a cycle, and are listed under the chapter
local CYCLES = {['Dominican Daily Hymns'] = true, ['Four-Week Psalter during Ordinary Time'] = true, ['Daytime Prayer during Ordinary Time'] = true}

local H
local function hymns()
  if H then return H end
  H = {}
  local src = readfile(C.source); if not src then texio.write_nl('hymnal-catalog: ' .. C.source .. ' was not found'); return H end
  src = src:gsub('\r', '')
  local body = src:sub((src:find('\\begin{document}', 1, true)))
  local ch, se, hour = '', nil, ''
  for l in (body .. '\n'):gmatch('(.-)\n') do
    if not l:find('^%s*%%') then
      if l:find('^\\chapter{') then ch = after(l, '\\chapter'); se = nil; hour = ''
      elseif l:find('^\\section') then
        local short = l:match('^\\section(%b[])')
        se = short and short:sub(2, -2) or after(l, '\\section'); hour = ''
        se = se:gsub('\\tocdate%b{}', ''):gsub('\\toctime%b{}', ''):gsub('(St?s?%.) ', '%1~')
      end
      if l:find('^\\subsection{') then hour = after(l, '\\subsection') end
      if l:find('\\gregorioscore{chants/', 1, true) then
        local h = {n = #H + 1, hour = hour}
        if se and CYCLES[ch] then h.occ = ch; h.day = se else h.occ = se or ch end; h.day = h.day or ''
        local at = after(l, '\\attribution') or ''
        h.melody = at:match('\\textsc{Melody[ ~](%w+)}')
        local ix = l:match('\\index%[hymns%-index%](%b{})') or '{@}'
        h.line = (ix:sub(2, -2):match('@(.*)$') or ''):gsub('"!', '\1'):gsub('!.*$', ''):gsub('\1', '!'):gsub('"(.)', '%1')
        at = at:gsub('\\mbox{\\textsc{Melody.*$', ''):gsub('\\textsc{Melody.*$', ''):gsub(' English text from .*$', '')
        local lat, rest = at:match('^\\textit(%b{}),?%s*(.*)$')
        h.latin = lat and lat:sub(2, -2) or ''; h.credit = trim(rest or at)
        H[#H + 1] = h
      end
    end
  end
  return H
end

local function ranges(t)               -- 430, 431, 432 -> 430–432
  local o, i = {}, 1
  while i <= #t do
    local j = i
    while t[j + 1] == t[j] + 1 do j = j + 1 end
    if j - i >= 2 then o[#o + 1] = '\\hymnno{' .. t[i] .. '–' .. t[j] .. '}'
    else for k = i, j do o[#o + 1] = '\\hymnno{' .. t[k] .. '}' end end
    i = j + 1
  end
  return table.concat(o, ', ')
end

function C.catalog()
  local use, order = {}, {}
  for _, h in ipairs(hymns()) do
    if h.melody then
      if not use[h.melody] then use[h.melody] = {}; order[#order + 1] = h.melody end
      table.insert(use[h.melody], h)
    end
  end
  local key = function(m) return tonumber(m:match('%d+')) * 10 + (m:find('%a') and 1 or 0) end
  table.sort(order, function(a, b) return key(a) < key(b) end)
  for _, m in ipairs(order) do
    local g = readfile('chants/melody--' .. m .. '.gabc')
    local head = g and g:match('^(.-)%%%%') or ''
    local f = function(k) return head:match('\n' .. k .. ':%s*(.-);') or '' end
    if not g then texio.write_nl('hymnal-catalog: chants/melody--' .. m .. '.gabc is missing') end
    local date, book, src = f('date'), f('book'), {}
    if date ~= '' then src[1] = date end
    if not book:find('^Hymnarium') and book ~= '' then src[#src + 1] = book:gsub('DOH ', '\\textsc{doh}~') end
    -- occasions in the order of the book, with the hours and hymn numbers under each
    local occ, oo = {}, {}
    for _, h in ipairs(use[m]) do
      local o = occ[h.occ]
      if not o then o = {}; occ[h.occ] = o; oo[#oo + 1] = h.occ end
      local d = o[h.day]
      if not d then d = {at = {}, day = h.day}; o[h.day] = d; o[#o + 1] = d end
      if not d.at[h.hour] then d.at[h.hour] = {}; d[#d + 1] = h.hour end
      table.insert(d.at[h.hour], h.n)
    end
    local parts = {}
    for _, k in ipairs(oo) do
      local days, all = {}, nil         -- a qualification shared by all the hours goes with the occasion
      for _, d in ipairs(occ[k]) do for _, hr in ipairs(d) do
        local q = hr:match(' (%(.*%))$') or ''
        if all == nil then all = q elseif all ~= q then all = '' end
      end end
      for _, d in ipairs(occ[k]) do
        local t, last = {}, nil
        for _, hr in ipairs(d) do      -- “Lauds (Solemnities) 1, (Feasts) 2”: an hour is named once
          local name, paren = hr:match('^(.-) (%(.*%))$'); name = name or hr
          local show = all ~= '' and name or (paren and name == last) and paren or hr; last = name
          t[#t + 1] = (show ~= '' and show .. '~' or '') .. ranges(d.at[hr])
        end
        days[#days + 1] = (d.day ~= '' and d.day .. ', ' or '') .. table.concat(t, ', ')
      end
      parts[#parts + 1] = '\\textit{' .. k .. (all ~= '' and ' ' .. all or '') .. ':} ' .. table.concat(days, '; ') .. '.'
    end
    tex.print('\\melodyentry{' .. m .. '}{' .. f('meter') .. ', Mode~' .. (ROMAN[tonumber(f('mode')) or 0] or '') .. '}{' .. table.concat(src, ', ') .. '}{' .. table.concat(parts, ' ') .. '}')
  end
end

local PLAIN = {['à']='a',['á']='a',['â']='a',['ä']='a',['æ']='ae',['ç']='c',['é']='e',['è']='e',['ê']='e',['í']='i',['ï']='i',['ó']='o',['ö']='o',['ú']='u',['ü']='u',['ý']='y',['œ']='oe',['Æ']='ae'}
local function sortkey(s)
  s = s:gsub('\\%a+', ''):gsub('[%z\1-\127\194-\244][\128-\191]*', PLAIN):lower()
  return trim((s:gsub('~', ' '):gsub('[^%a%d ,]', ''):gsub(', ', ' !'):gsub(',', '')))
end

-- credit -> author, dates, manner of attribution; or nil and the century
local function author(c)
  c = c:gsub('%.$', '')
  local how, x = '', c:match('raditionally attributed to (.*)$')
  if x then how = 'Traditionally attributed'
  else
    x = c:match('^wrongly attributed to (.*)$'); if x then how = 'Wrongly attributed'
    else x = c:match('^attributed to (.*)$'); if x then how = 'Attributed' else x = c end end
  end
  if how == '' then
    local low = x:gsub('~', ' ')
    if low:find('^unknown author') or low:find('^before ') or low:find('^verses ') or low:find('^based on ') or low:find('^c%. %d') or low:find('^%d') then
      local s = low:match('(before %d+th c)$') or low:match('(%d+–%d+%a%a c)$') or low:match('(%d+%a%a c)$') or low:match('a (%d+%a%a c)[%. ]') or low:match('(c%. %d%d%d%d)$')
      if s and s:find('c$') then s = s .. '.' end
      return nil, s or 'Undated'
    end
  end
  local name, dates = x, ''
  local p = 1
  while true do                        -- the dates begin at the first comma followed by a figure, “c.” or “d.”
    local a, b = x:find(', ', p, true); if not a then break end
    local r = x:sub(b + 1)
    if r:find('^%d') or r:find('^c%.') or r:find('^d%.') then name, dates = x:sub(1, a - 1), r; break end
    p = b + 1
  end
  if dates:find('c$') then dates = dates .. '.' end
  return name, dates, how
end

function C.authors()
  local A, list, anon, cent = {}, {}, {}, {}
  local ORDER = {[''] = 1, ['Attributed'] = 2, ['Traditionally attributed'] = 3, ['Wrongly attributed'] = 4}
  local function put(t, h)             -- first lines with their numbers; one line for all the settings of a hymn
    local k = h.line
    if not t[k] then t[k] = {}; t[#t + 1] = k end
    table.insert(t[k], h.n)
  end
  for _, h in ipairs(hymns()) do
    local name, dates, how = author(h.credit)
    if name then
      local a = A[name]
      if not a then
        local d = AUTHORS[name]
        if not d then texio.write_nl('hymnal-catalog: “' .. name .. '” is not in the list of authors in hymnal-catalog.lua; filed as written'); d = {name} end
        a = {show = d[1], sort = d[2] or sortkey(d[1]), dates = dates, by = {}}; A[name] = a; list[#list + 1] = a
      end
      if not a.by[how] then a.by[how] = {}; a.by[#a.by + 1] = how end
      put(a.by[how], h)
    else
      if not anon[dates] then anon[dates] = {}; cent[#cent + 1] = dates end
      put(anon[dates], h)
    end
  end
  local function lines(t)
    table.sort(t, function(a, b) local x, y = sortkey(a), sortkey(b); if x == y then return a < b end; return x < y end)
    for _, k in ipairs(t) do tex.print('\\authorhymn{' .. k .. '}{' .. ranges(t[k]) .. '}') end
  end
  table.sort(list, function(a, b) return a.sort < b.sort end)
  for _, a in ipairs(list) do
    tex.print('\\authorname{' .. a.show .. (a.dates ~= '' and ' (' .. a.dates .. ')' or '') .. '}')
    table.sort(a.by, function(x, y) return ORDER[x] < ORDER[y] end)
    for _, how in ipairs(a.by) do
      if how ~= '' then tex.print('\\authormanner{' .. how .. '}') end
      lines(a.by[how])
    end
  end
  local function when(s)               -- centuries in order: “before 6th c.” before “6th c.” before “6–7th c.”; “c. 1795” with the 18th
    local y = s:match('%d%d%d%d'); if y then return tonumber(y) / 100 + 1 end
    local a, b = s:match('(%d+)–(%d+)'); if a then return tonumber(a) + .5 end
    a = s:match('%d+'); if not a then return 99 end
    return tonumber(a) - (s:find('before') and .1 or 0)
  end
  table.sort(cent, function(a, b) return when(a) < when(b) end)
  tex.print('\\authorsection{Unknown Authors}')
  for _, s in ipairs(cent) do
    tex.print('\\authorname{' .. s:gsub('^%l', string.upper) .. '}'); lines(anon[s])
  end
end

return C
