#!/bin/bash
# setup.sh gregorio-6.2.0.tar.bz2 — builds Gregorio 6.2.0 and 6.1.0 in the Mac's Linux shell (device_bash), about 1 minute.
# Needs read access to /usr/local/texlive and ~/Library/Fonts (mounted as ~/mnt/texlive and ~/mnt/Fonts) and to 2027office.
set -e; H=$(cd "$(dirname "$0")" && pwd); G=$HOME/greg; M=$HOME/mnt/texlive; mkdir -p $G; tar xjf "$1" -C $G
python3 -c "import zipfile;zipfile.ZipFile('$M/2026/texmf-dist/source/luatex/gregoriotex/gregorio-6.1.0.zip').extractall('$G')"
cp "$H/env.sh" "$H/engrave.py" $G/
for v in 6.2.0 6.1.0; do cd $G/gregorio-$v; chmod +x configure build-aux/*
 touch aclocal.m4; sleep 1; find . -name Makefile.in -exec touch {} +; touch configure src/config_.h.in; find src \( -name '*-l.[ch]' -o -name '*-y.[ch]' \) -exec touch {} +
 ./configure >$G/c$v.log 2>&1; make -j4 -C src >$G/m$v.log 2>&1; u=${v//./_}; t=$G/tm-$v; mkdir -p $G/bin-$v $t/tex/luatex/gregoriotex $t/tex/lualatex/gregoriotex $t/fonts/truetype/gregoriotex $G/var-$v/web2c
 ln -sf $PWD/src/gregorio-$u $G/bin-$v/gregorio; ln -sf $PWD/src/gregorio-$u $G/bin-$v/gregorio-$u
 cp tex/*.sty $t/tex/lualatex/gregoriotex/; cp tex/*.tex tex/*.lua $t/tex/luatex/gregoriotex/; done
cp $G/gregorio-6.2.0/fonts/*.ttf $G/tm-6.2.0/fonts/truetype/gregoriotex/; cp $M/texmf-local/fonts/truetype/public/gregoriotex/*.ttf $G/tm-6.1.0/fonts/truetype/gregoriotex/
cp $G/gregorio-6.2.0/tex/*.dat $G/tm-6.2.0/tex/luatex/gregoriotex/ 2>/dev/null || true
chmod -R u+w $G/tm-*
# 6.1 needs lfs.mkdirp (LuaTeX 1.18); 6.2 has a shim for older LuaTeX
python3 - <<'P'
import os
G=os.path.expanduser('~/greg/');q=open(G+'gregorio-6.2.0/tex/gregoriotex.lua').read();a=q.index('if lfs.mkdirp == nil');b=q.index('local function include_score',a)
p=G+'tm-6.1.0/tex/luatex/gregoriotex/gregoriotex.lua';s=open(p).read();i=s.index('local function include_score');open(p,'w').write(s[:i]+q[a:b]+s[i:])
P
# TeX Live copied to the local disk: reading it over the mount is far too slow
mkdir -p $G/dist; (cd $M/2026/texmf-dist && tar cf - tex/latex tex/luatex tex/lualatex tex/generic tex/plain web2c scripts/luaotfload fonts/tfm/public/{cm,lm,latex-fonts} fonts/opentype/public/lm fonts/map/fontname 2>/dev/null || true) | tar xf - -C $G/dist
chmod -R u+w $G/dist; cd $G/dist; rm -rf tex/luatex/gregoriotex tex/lualatex/gregoriotex; (echo '% ls-R -- filename database for kpathsea; do not change this line.'; echo; ls -LR ./) > ls-R
for v in 6.2.0 6.1.0; do (export GREG=$v; . $G/env.sh; cd $G/var-$v/web2c; luahbtex -ini -jobname=lualatex -progname=lualatex lualatex.ini </dev/null >/dev/null 2>&1; ls -la lualatex.fmt; gregorio --version | head -1); done
