-- Drawing for \modernscore (see varia/modern_notation.tex)
ModernNotation = {}
local M = ModernNotation
local SRC = 340                               -- width of the staff in the data files
local srcw = {q=6.2, h=6.4, w=8.2}            -- widths of the note heads there
local headw = {q=0.329, h=0.347, w=0.495}     -- widths in Emmentaler (em)
local glyph = {q="noteheads.s2", h="noteheads.s1", w="noteheads.s0"}
local keypos = {b={4,7,3,6}, s={8,5,9,6}}

local out
local function put(x,y,s) out[#out+1] = string.format("\\rlap{\\hskip%.3fpt\\raise%.3fpt\\hbox{%s}}",x,y,s) end
local function rule(x,y,w,h) put(x,y,string.format("\\vrule width %.3fpt height %.3fpt depth 0pt",w,h)) end
local slots = {}
local function music(x,y,size,name)
  if not slots[name] then
    tex.runtoks(function() tex.sprint("\\setbox0\\hbox{\\modernscorefont\\directlua{ModernNotation.id=font.current()}}") end)
    slots[name] = luaotfload.aux.slot_of_name(M.id,name)
  end
  put(x,y,string.format("\\fontsize{%.3f}{%.3f}\\modernscorefont\\char%d\\relax",size,size,slots[name]))
end
local function width(s)
  tex.runtoks(function() tex.sprint("\\setbox0\\hbox{\\modernscoretext "..s.."}") end)
  return tex.box[0].width/65536
end
local function nums(s) local t={} for n in s:gmatch("%-?%d+") do t[#t+1]=tonumber(n) end return t end
local function voice(s) if not s then return nil end local v=nums(s) table.sort(v) return {kind=s:sub(1,1),pos=v} end

local function system(sys,score,W,sp,y0,drop,leading,first)
  local sx = W/SRC
  local function Y(p) return y0+p*sp/2 end
  for i=0,4 do rule(0,y0+i*sp-0.045*sp,W,0.09*sp) end
  music(0.5*sp,y0+sp,4*sp,"clefs.G")
  local kx=3.7*sp
  for i=1,#score.key do
    local k=score.key:sub(i,i)
    music(kx,Y(keypos[k][i]),4*sp,k=="b" and "accidentals.flat" or "accidentals.sharp")
    kx=kx+(k=="b" and 0.95 or 1.1)*sp
  end
  local thin,thick,H=0.16*sp,0.5*sp,4*sp
  if sys.first=="repeat" then
    local b=kx+0.5*sp
    rule(b,y0,thick,H) rule(b+0.85*sp,y0,thin,H)
    music(b+1.4*sp,Y(3),4*sp,"dots.dot") music(b+1.4*sp,Y(5),4*sp,"dots.dot")
  end
  if sys.last=="single" then rule(W-thin,y0,thin,H)
  else
    rule(W-thick,y0,thick,H) rule(W-0.85*sp-thin,y0,thin,H)
    if sys.last=="repeat" then music(W-1.85*sp,Y(3),4*sp,"dots.dot") music(W-1.85*sp,Y(5),4*sp,"dots.dot") end
  end
  local centres={}
  local st=0.12*sp
  for _,n in ipairs(sys.notes) do
    if n.bar then rule(n.x*sx-thin/2,y0,thin,H)
    else
      local up,dn=voice(n.up),voice(n.dn)
      local lead=up or dn
      local c=(n.x+srcw[lead.kind]/2)*sx
      local wl=headw[lead.kind]*4*sp
      local left=c-wl/2
      centres[#centres+1]=c
      local right=left
      local function draw(v,x,isup)
        local w=headw[v.kind]*4*sp
        local lo,hi=v.pos[1],v.pos[#v.pos]
        for _,p in ipairs(v.pos) do music(x,Y(p),4*sp,glyph[v.kind]) end
        for p=-2,lo,-2 do rule(x-0.35*sp,Y(p)-0.065*sp,w+0.7*sp,0.13*sp) end
        for p=10,hi,2 do rule(x-0.35*sp,Y(p)-0.065*sp,w+0.7*sp,0.13*sp) end
        if v.kind~="w" then
          if isup then local len=(hi>=5) and 5 or 7 rule(x+w-st,Y(lo)+0.18*sp,st,Y(hi+len)-Y(lo)-0.18*sp)
          else local len=(hi>=4) and 7 or 5 rule(x,Y(lo-len),st,Y(hi)-0.18*sp-Y(lo-len)) end
        end
        right=math.max(right,x+w)
      end
      if up then draw(up,left,true) end
      if dn then
        local x=left
        if up and dn.pos[#dn.pos]==up.pos[1] then x=left+wl-(up.kind=="w" and dn.kind=="w" and 0.1*sp or st)
        elseif up then x=c-headw[dn.kind]*2*sp end
        draw(dn,x,false)
      end
      if n.sharp then music(left-1.35*sp,Y(n.sharp),4*sp,"accidentals.sharp") end
      if n.dots then for _,p in ipairs(nums(n.dots)) do music(right+0.3*sp,Y(p),4*sp,"dots.dot") end end
      if n.paren then for _,p in ipairs(nums(n.paren)) do
        music(left-0.25*sp,Y(p),4*sp,"accidentals.leftparen") music(right+0.25*sp,Y(p),4*sp,"accidentals.rightparen") end end
    end
  end
  for _,s in ipairs(sys.slurs or {}) do
    local q,k={},72/72.27
    for i=1,12,2 do q[i]=s[i]*sx*k q[i+1]=s[i+1]*sp/2*k end
    put(0,y0,string.format("\\pdfextension literal{q 0.2 w 1 j %.3f %.3f m %.3f %.3f %.3f %.3f %.3f %.3f c %.3f %.3f %.3f %.3f %.3f %.3f c b Q}",
      q[1],q[2],q[3],q[4],q[5],q[6],q[7],q[8],q[9],q[10],q[11],q[12],q[1],q[2]))
  end
  -- words: each syllable centered under its note; the first syllables of several verses begin together
  local rows,fw={},0
  for r,line in ipairs(sys.text) do
    local row,i={},0
    for t in line:gmatch("%S+") do
      i=i+1
      if t~="_" then
        local hy=t:sub(-1)=="-" if hy then t=t:sub(1,-2) end
        local w=width(t) row[#row+1]={t=t,w=w,hy=hy,x=centres[i]-w/2,first=(i==1)}
        if i==1 then fw=math.max(fw,w) end
      end
    end
    assert(i==#centres,"modern notation: words and notes do not match: "..line)
    rows[r]=row
  end
  local hw=width("-")
  for r,row in ipairs(rows) do
    local y=y0-drop-(r-1)*leading
    if #rows>1 then row[1].x=centres[1]-fw/2 end
    for pass=1,60 do for i=2,#row do
      local a,b=row[i-1],row[i]
      local need=(a.hy and hw+2.4 or 2.6)-(b.x-a.x-a.w)
      if need>0.01 then
        local fixed=(i==2 and #rows>1)
        if not fixed then a.x=a.x-need/2 end
        b.x=b.x+(fixed and need or need/2)
      end
    end end
    if first and score.numbers then put(row[1].x-width(r..". ")-0.6,y,"\\modernscoretext "..r..".") end
    for i,a in ipairs(row) do
      put(a.x,y,"\\modernscoretext "..a.t)
      if a.hy and row[i+1] then put((a.x+a.w+row[i+1].x-hw)/2,y,"\\modernscoretext -") end
    end
  end
end

function M.draw(file,wsp)
  local path=kpse.find_file(file,"tex") or file
  if kpse.record_input_file then kpse.record_input_file(path) end
  local score=dofile(path)
  local W=wsp/65536 local sp=score.staffspace or 4.4
  out={}
  local n=#score local skip=score.lineskip*W/SRC
  local top=(score.above or 2.2)*sp
  local leading=11.5 local drop=score.drop*sp
  local depth=drop+(#score[1].text-1)*leading+3
  local total=4*sp+top+(n-1)*skip+depth
  for i=1,n do system(score[i],score,W,sp,depth+(n-i)*skip,drop,leading,i==1) end
  tex.sprint(string.format("\\hbox to %.3fpt{\\vrule width 0pt height %.3fpt depth 0pt\\relax ",W,total)..table.concat(out).."\\hss}")
end
