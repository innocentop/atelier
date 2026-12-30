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

local H, short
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

local function ranges(t, plain)        -- 430, 431, 432 -> 430–432
  local o, i = {}, 1
  while i <= #t do
    local j = i
    while t[j + 1] == t[j] + 1 do j = j + 1 end
    local r = t[i] .. (j > i and '–' .. t[j] or ''); o[#o + 1] = plain and r or '\\hymnno{' .. r .. '}'
    i = j + 1
  end
  return table.concat(o, ', ')
end

-- short names for the Melody Catalog; whatever is not listed keeps its name, without an opening “The”
local SHORT = {
  ['Advent through December 16'] = 'Advent', ['Advent from December 17'] = 'Advent',
  ['Christmas Time before Epiphany'] = 'Christmas Time', ['Epiphany to Baptism of the Lord'] = 'Christmas Time',
  ['The Holy Family of Jesus, Mary and Joseph'] = 'Holy Family',
  ['Solemnity of Mary, the Holy Mother of God'] = 'Mother of God',
  ['Lent until Saturday of Week V'] = 'Lent',
  ['Easter Time before Ascension'] = 'Easter Time', ['Ascension through Pentecost'] = 'Ascension to Pentecost',
  ['The Most Holy Trinity'] = 'Trinity', ['The Most Holy Body and Blood of Christ (Corpus Christi)'] = 'Corpus Christi',
  ['The Most Sacred Heart of Jesus'] = 'Sacred Heart', ['Our Lord Jesus Christ, King of the Universe'] = 'Christ the King',
  ['Thirty-Fourth Week in Ordinary Time'] = 'Week 34, Ordinary Time',
  ['Four-Week Psalter during Ordinary Time'] = 'Psalter', ['Dominican Daily Hymns'] = 'Daily Hymns', ['Daytime Prayer during Ordinary Time'] = 'Daytime Prayer',
  ['Compline during Ordinary Time'] = 'Compline',
  ['The Conversion of St.~Paul the Apostle'] = 'Conversion of St.~Paul', ['The Chair of St.~Peter the Apostle'] = 'Chair of St.~Peter',
  ['The Visitation of the Blessed Virgin Mary'] = 'Visitation', ['The Blessed Virgin Mary, Mother of the Church'] = 'Mother of the Church',
  ['The Annunciation of the Lord'] = 'Annunciation', ['The Transfiguration of the Lord'] = 'Transfiguration',
  ['The Assumption of the Blessed Virgin Mary'] = 'Assumption', ['The Queenship of the Blessed Virgin Mary'] = 'Queenship of Mary',
  ['The Nativity of the Blessed Virgin Mary'] = 'Nativity of Mary', ['The Presentation of the Blessed Virgin Mary'] = 'Presentation of Mary',
  ['The Immaculate Conception of the Blessed Virgin Mary'] = 'Immaculate Conception',
  ['Sts.~Michael, Gabriel, and Raphael, Archangels'] = 'Archangels', ['The Holy Guardian Angels'] = 'Guardian Angels',
  ['The Dedication of the Basilicas of Sts.~Peter and Paul'] = 'Basilicas of Peter and Paul',
  ['Common of the Dedication of a Church'] = 'Dedication of a Church', ['Common of the Blessed Virgin Mary'] = 'Common of the B.V.M.',
  ['The Exaltation of the Holy Cross'] = 'Holy Cross', ['Sts.~Martha, Mary, and Lazarus'] = 'Sts.~Martha, Mary, Lazarus',
  ['The Nativity of St.~John the Baptist'] = 'Birth of John the Baptist', ['The Passion of St.~John the Baptist'] = 'Passion of John the Baptist',
  ['Blessed Virgin Mary on Saturday'] = 'Our Lady on Saturday',
  ['Our Lord Jesus Christ, the Eternal High Priest'] = 'Christ, the High Priest',
}
local RANK = {['Solemnities and Feasts in Easter Time'] = 'Easter Time', ['Memorials in Easter Time'] = 'Easter Time'}
function short(h, all)
  local rank = h.hour:match('%((.*)%)$')
  if h.occ:find('^Common of') and rank then   -- the Commons go together by rank
    if rank == 'Easter Time' then rank = 'Solemnities and Feasts in Easter Time' end
    return 'Commons (' .. (RANK[rank] or rank) .. ')'
  end
  local k = SHORT[h.occ] or h.occ:gsub('^The ', '')
  if h.occ == 'Four-Week Psalter during Ordinary Time' then   -- name the hour if the melody serves only one
    local one = h.hour:gsub(' %(.*', '')
    for _, x in ipairs(all) do if x.occ == h.occ and x.hour:gsub(' %(.*', '') ~= one then one = nil; break end end
    if one then k = k .. ', ' .. one:gsub('^Office of ', '') end
  end
  return k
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
    -- short names of the occasions, in the order of the book, each with its hymn numbers
    local at, names = {}, {}
    for _, h in ipairs(use[m]) do
      local k = short(h, use[m])
      if not at[k] then at[k] = {}; names[#names + 1] = k end
      table.insert(at[k], h.n)
    end
    -- number, then occasion, in two columns; a long scatter of numbers is given as “363 ff.”
    local parts, wide = {}, {}         -- a name too long for a column has a line of its own beneath
    for _, k in ipairs(names) do
      local r = ranges(at[k], true)
      if r:find(',') and ulen(r) > 9 then r = at[k][1] .. '~\\textit{ff.}' end
      local t = ulen(k) > 28 and wide or parts
      t[#t + 1] = '\\catalogitem{' .. r .. '}{' .. k .. '}'
    end
    if #parts > 2 then
      local half = math.ceil(#parts / 2)
      parts = {'\\catalogcolumns{' .. table.concat(parts, '', 1, half) .. '}{' .. table.concat(parts, '', half + 1) .. '}'}
    end
    tex.print('\\melodyentry{' .. m .. '}{' .. f('meter') .. ', Mode~' .. (ROMAN[tonumber(f('mode')) or 0] or '') .. '}{' .. table.concat(src, ', ') .. '}{' .. table.concat(parts) .. (#parts == 1 and #wide > 0 and parts[1]:find('columns') and '\\vskip1.6pt ' or '') .. table.concat(wide) .. '}')
  end
end

local PLAIN = {['à']='a',['á']='a',['â']='a',['ä']='a',['æ']='ae',['ç']='c',['é']='e',['è']='e',['ê']='e',['í']='i',['ï']='i',['ó']='o',['ö']='o',['ú']='u',['ü']='u',['ý']='y',['œ']='oe',['Æ']='ae'}
local function sortkey(s)
  s = s:gsub('\\%a+', ''):gsub('[%z\1-\127\194-\244][\128-\191]*', PLAIN):lower()
  return trim((s:gsub('~', ' '):gsub('[^%a%d ,]', ''):gsub(', ', ' !'):gsub(',', '')))
end
local function linekey(s) return (sortkey(s):gsub('!', '')) end   -- first lines: punctuation is ignored, as in the Index of First Lines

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
    table.sort(t, function(a, b) local x, y = linekey(a), linekey(b); if x == y then return a < b end; return x < y end)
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
    local a, b = s:match('(%d+)–(%d+)'); if a then return tonumber(a) + .5 + tonumber(b) / 1000 end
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
