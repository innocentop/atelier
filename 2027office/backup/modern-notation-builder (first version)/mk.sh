. ./env.sh; python3 modern.py | tail -n +2 | head -40
sed -e 's/\[latin,english\]{babel}/[english]{babel}/' -e "s#{emmentaler-20.otf}#{emmentaler-20.otf}[Path=$HOME/mnt/texmf-dist/fonts/opentype/public/lilyglyphs/]#" mn.tex > mnt_.tex
for i in $(seq ${1:-1}); do timeout 160 lualatex -shell-escape -interaction=nonstopmode mnt_.tex > mn.txt 2>&1; done
grep -A5 "^!" mn.txt | head -20; grep -E "Output wr|undefined|multiply|Missing char" mn.txt | sort | uniq -c | head; echo overfull $(grep -c Overfull mn.txt)
