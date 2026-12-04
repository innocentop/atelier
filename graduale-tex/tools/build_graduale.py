#!/usr/bin/env python3
"""
Build the Graduale Novum O.P. for the web.

Run from the graduale-tex folder:

    python3 tools/build_graduale.py                 # build everything in tools/temporale.json
    python3 tools/build_graduale.py --only advent-1 christmas-day
    python3 tools/build_graduale.py --no-compile    # only (re)write build/masses.json
    python3 tools/build_graduale.py --force         # recompile even if nothing changed

For each Mass listed in the manifest it:
  1. compiles the Mass's .tex file  -> build/masses/<slug>.pdf
  2. writes one small .tex file per chant (each chant line of the Mass file,
     with \\input{000_header} and a plain page style) and compiles it
                                     -> build/chants/<slug>/<nn>-<part>-<incipit>.pdf
     and copies the chant's .gabc score beside it -> .../<nn>-<part>-<incipit>.gabc
  3. zips the Mass PDF with all its chant PDFs and scores -> build/zips/<slug>.zip
  4. writes build/masses.json, which lists every Mass and chant with its
     part, incipit, mode, scripture reference, Latin text (from the GABC),
     English translation (with the doxology added where the Latin has the
     Glória Patri, and the ℣./strophe breaks matched to the Latin), PDF, GABC and zip.

The Mass .tex files are only read, never changed. A PDF is rebuilt only when its
.tex file, 000_header.tex, 001_edited.tex or one of its .gabc scores is newer
than the PDF (use --force to rebuild regardless).

Needs: Python 3.8+, latexmk and LuaLaTeX with gregoriotex (as for compiling by hand).
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                 # the graduale-tex folder
BUILD = os.path.join(ROOT, "build")
SHARED = ["000_header.tex", "001_edited.tex"]


# ---------------------------------------------------------------- parsing

def braced(s, i):
    """s[i] is '{'; return (content, index after the matching '}')."""
    depth = 0
    for j in range(i, len(s)):
        c = s[j]
        if c == "\\":
            continue
        if c == "{" and (j == 0 or s[j - 1] != "\\"):
            depth += 1
        elif c == "}" and s[j - 1] != "\\":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
    return s[i + 1:], len(s)


def arg(line, command):
    """Content of the first {...} after \\command (skipping one optional [...])."""
    m = re.search(r"\\" + re.escape(command) + r"\s*(\[[^\]]*\])?\s*(?=\{)", line)
    if not m:
        return ""
    return braced(line, m.end())[0].strip()


def plain(tex):
    """Rough plain-text version of a bit of LaTeX, for masses.json."""
    t = tex.replace("\\Vbar.", "℣.").replace("\\Rbar.", "℟.").replace("\\Vbar", "℣").replace("\\Rbar", "℟")
    t = t.replace("\\GreStar", "*").replace("~", " ").replace("--", "–")
    t = t.replace("``", "“").replace("''", "”")
    t = re.sub(r"\\(vspace|hspace|label|index(\[[^\]]*\])?)\*?\{[^{}]*\}", "", t)
    t = re.sub(r"\\(textit|textbf|emph|textsc|textsuperscript)\{([^{}]*)\}", r"\2", t)
    t = re.sub(r"\\[a-zA-Z@]+\*?(\[[^\]]*\])?", "", t)
    t = t.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", t).strip()


def slugify(s):
    s = s.replace("æ", "ae").replace("Æ", "Ae").replace("œ", "oe").replace("Œ", "Oe")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return s or "chant"


def parse_mass(path):
    """Return the list of chants in a Mass file, in order."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    chants, group = [], ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("%"):
            continue
        if "\\gregorioscore" not in line:
            # \subsection{Ad processionem} etc. outside a chant line: remember as the group
            m = re.match(r"\\subsection\*?\{", line)
            if m:
                group = plain(braced(line, m.end() - 1)[0])
            continue
        m = re.match(r"\\(sub)*section\*?\{", line)
        part = plain(braced(line, m.end() - 1)[0]) if m else ""
        # words between the heading and \greannotation, e.g. "Years A and B:"
        rubric = ""
        if m:
            after = braced(line, m.end() - 1)[1]
            stop = line.find("\\greannotation", after)
            if stop > after:
                rubric = plain(line[after:stop])
        score = arg(line, "gregorioscore")
        transl = ""
        p = line.rfind("\\par{")
        if p >= 0:
            transl = plain(braced(line, p + 4)[0])
        chants.append({
            "part": part,
            "rubric": rubric,
            "group": group,
            "incipit": plain(arg(line, "index")),
            "mode": plain(arg(line, "greannotation")),
            "reference": plain(arg(line, "grecommentary")),
            "translation": transl,
            "gabc": score + ("" if score.endswith(".gabc") else ".gabc"),
            "line": line,
        })
    return chants


# ---------------------------------------------------------------- Latin text of a GABC score
_ACC = {"\\'a": "á", "\\'e": "é", "\\'i": "í", "\\'o": "ó", "\\'u": "ú", "\\'y": "ý",
        "\\'A": "Á", "\\'E": "É", "\\'I": "Í", "\\'O": "Ó", "\\'U": "Ú", "\\'Y": "Ý"}
_SP = {"V/": "℣.", "R/": "℟.", "A/": "Ant.", "ae": "æ", "'ae": "ǽ", "'æ": "ǽ", "oe": "œ", "'oe": "œ́", "-": "", "*": "*", "+": "†"}


def _verbatim(t):
    for k, v in _ACC.items():
        t = t.replace(k, v)
    t = t.replace("\\Vbar.", "℣. ").replace("\\Rbar.", "℟. ").replace("\\Vbar", "℣").replace("\\Rbar", "℟")
    t = re.sub(r"\\textsuperscript\{([^{}]*)\}", r"\1", t)
    t = re.sub(r"\\[a-zA-Z]+\*?\{([^{}]*)\}", r"\1", t)
    return re.sub(r"\\[a-zA-Z]+\*?", "", t)


def gabc_latin(text):
    """The sung Latin text of a GABC score, without notes or markup.
    Verses (℣.) and responses (℟.) start new lines."""
    lines = text.splitlines()
    for i, l in enumerate(lines):
        if l.strip() == "%%":
            lines = lines[i + 1:]
            break
    body = "\n".join(l for l in lines if not l.lstrip().startswith("%"))
    body = body.replace("\\Vbar.", "℣.").replace("\\Rbar.", "℟.")
    body = re.sub(r"\([^()]*\)", "", body)               # notes
    body = re.sub(r"\[[^\]]*\]", "", body)               # translations / above-staff text
    body = re.sub(r"<alt>.*?</alt>", "", body, flags=re.S)
    body = re.sub(r"<v>(.*?)</v>", lambda m: _verbatim(m.group(1)), body, flags=re.S)
    body = re.sub(r"<sp>(.*?)</sp>", lambda m: _SP.get(m.group(1), m.group(1)), body)
    body = re.sub(r"</?[a-z]+>", "", body)               # <i>, <sc>, <c>, <nlba> …
    body = body.replace("{", "").replace("}", "")
    body = re.sub(r"\s*\*\s*", " ", body)                # intonation asterisks
    body = re.sub(r"\s+", " ", body).strip()
    body = re.sub(r"\s+([.,;:!?])", r"\1", body)
    body = re.sub(r"(℣|℟)\.?\s*\.", r"\1.", body)          # "<sp>V/</sp>." -> "℣."
    body = re.sub(r"\s*(℣\.|℟\.)\s*", r"\n\1 ", body).strip()
    # "ALlelúia", "AD te" (capitalised first syllable) -> "Allelúia", "Ad te"
    body = re.sub(r"^([A-ZÆŒ])([A-ZÆŒ]+)(?=[a-záéíóúýæœǽ ,.:;])", lambda m: m.group(1) + m.group(2).lower(), body)
    return body


# ---------------------------------------------------------------- the doxology

DOXOLOGY_1 = "Glory be to the Father, and to the Son, and to the Holy Spirit."
DOXOLOGY_2 = "As it was in the beginning, is now, and ever shall be, world without end. Amen."


def add_doxology(entry):
    """Where the Latin sings the Glória Patri, start it on its own line and add the English
    doxology to the translation (the .tex translations stop before it)."""
    latin = entry.get("latin", "")
    m = re.search(r"Gl[óo]ria Patri", latin)
    if not m:
        return
    entry["latin"] = (latin[:m.start()].rstrip() + "\n" + latin[m.start():]).lstrip("\n")
    tr = entry.get("translation", "")
    if "Glory be" in tr:
        return
    en = DOXOLOGY_1 + (" " + DOXOLOGY_2 if re.search(r"Sicut erat", latin[m.start():]) else "")
    entry["translation"] = (tr.rstrip() + "\n" + en) if tr else en


# ---------------------------------------------------------------- lining up Latin and English

def _split_numbered(text):
    """'… allelúia. 2. Regem … 3. Angelus …' -> one line per numbered strophe, and the closing
    Allelúia/Amen on a line of its own."""
    text = re.sub(r"(?<=[.,;:!?])\s+(?=\d{1,2}\.\s)", "\n", text)
    text = re.sub(r"(?<=[.!?])\s+((?:Amen\.\s*)?All[ée]l[úu]ia\.?)\s*$", r"\n\1", text)
    return text


# Chants whose Latin is sung in verses that the score does not mark: each verse starts with ℣.
# on the website, before these words.
VERSE_BREAKS = {
    "Víctimæ Pascháli": ["Agnus redémit", "Mors et vita", "Dic nobis", "Sepúlcrum Christi",
                         "Angélicos testes", "Surréxit Christus", "Scimus Christum"],
}


def align_texts(entry):
    """Make the English break where the Latin breaks, so the website can set them side by side:
    - an Alleluia's English gets "Alleluia." and the ℣. before its verse, as in the Latin;
    - sequences and hymns numbered 2., 3., … in both languages get one line per strophe."""
    latin, tr = entry.get("latin", ""), entry.get("translation", "")
    if not tr:
        return
    if (entry.get("part", "").startswith("Alleluia") and latin.startswith("All")
            and "℣" not in tr and not tr.lower().startswith("alleluia")):
        tr = "Alleluia.\n℣. " + tr
    for incipit, starts in VERSE_BREAKS.items():
        if latin.startswith(incipit):
            for w in starts:
                latin = re.sub(r"\s+(?=%s)" % re.escape(w), "\n℣. ", latin, count=1)
    num = r"[.,;:!?]\s+2\.\s"
    if re.search(num, latin) and re.search(num, tr):
        latin, tr = _split_numbered(latin), _split_numbered(tr)
    entry["latin"], entry["translation"] = latin, tr


# ---------------------------------------------------------------- building

def newest(paths):
    return max((os.path.getmtime(p) for p in paths if os.path.exists(p)), default=0)


def needs_build(pdf, sources, force):
    return force or not os.path.exists(pdf) or os.path.getmtime(pdf) < newest(sources)


SHELL_ESCAPE = False
JUNK = (".aux", ".fdb_latexmk", ".fls", ".out", ".gaux", ".synctex.gz", ".test.gsnippet", ".idx", ".ilg", ".ind")


def latexmk(tex_rel, outdir_rel, jobname, log):
    """Compile tex_rel (relative to ROOT) into outdir_rel as <jobname>.pdf. Returns True on success."""
    cmd = ["latexmk", "-lualatex", "-interaction=nonstopmode", "-halt-on-error", "-silent",
           "-outdir=" + outdir_rel, "-jobname=" + jobname]
    if SHELL_ESCAPE:
        cmd.insert(2, "-shell-escape")
    cmd.append(tex_rel)
    r = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    outdir = os.path.join(ROOT, outdir_rel)
    ok = r.returncode == 0 and os.path.exists(os.path.join(outdir, jobname + ".pdf"))
    for ext in JUNK + ((".log",) if ok else ()):
        try:
            os.remove(os.path.join(outdir, jobname + ext))
        except OSError:
            pass
    if not ok:
        log.append("FAILED: %s  (see %s/%s.log)" % (tex_rel, outdir_rel, jobname))
    return ok


def make_zip(slug, mass_pdf_rel, chants, zip_rel):
    """build/zips/<slug>.zip: the Mass PDF plus every chant's PDF and GABC, in a folder named <slug>."""
    members = [os.path.join(ROOT, mass_pdf_rel)]
    for c in chants:
        members += [os.path.join(BUILD, c["pdf"]), os.path.join(BUILD, c["gabc"])]
    members = [m for m in members if os.path.exists(m)]
    zip_abs = os.path.join(ROOT, zip_rel)
    if os.path.exists(zip_abs) and os.path.getmtime(zip_abs) >= newest(members):
        return
    os.makedirs(os.path.dirname(zip_abs), exist_ok=True)
    tmp = zip_abs + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for m in members:
            z.write(m, slug + "/" + os.path.basename(m))
    os.replace(tmp, zip_abs)


def chant_tex(line):
    line = re.sub(r"(\s*\\newpage)+\s*$", "", line)
    return ("\\input{000_header}\n\\pagestyle{plain}\n\\thispagestyle{plain}\n\n"
            + line + "\n\n\\end{document}\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", default=os.path.join(HERE, "temporale.json"))
    ap.add_argument("--only", nargs="+", metavar="SLUG", help="build only these Masses")
    ap.add_argument("--no-compile", action="store_true", help="only write build/masses.json")
    ap.add_argument("--no-chants", action="store_true", help="skip the single-chant PDFs")
    ap.add_argument("--force", action="store_true", help="rebuild PDFs even if up to date")
    ap.add_argument("--jobs", type=int, default=4, help="chant PDFs compiled at once (default 4)")
    ap.add_argument("--shell-escape", action="store_true",
                    help="pass -shell-escape to LuaLaTeX (only if gregoriotex cannot run gregorio)")
    a = ap.parse_args()
    global SHELL_ESCAPE
    SHELL_ESCAPE = a.shell_escape

    if not a.no_compile and not shutil.which("latexmk"):
        sys.exit("latexmk not found on PATH")
    with open(a.manifest, encoding="utf-8") as f:
        manifest = json.load(f)

    shared = [os.path.join(ROOT, s) for s in SHARED]
    log, out_seasons = [], []
    built = skipped = 0

    for season in manifest["seasons"]:
        out_masses = []
        for mass in season["masses"]:
            slug = mass["slug"]
            tex = os.path.join(ROOT, mass["tex"])
            if not os.path.exists(tex):
                log.append("MISSING: " + mass["tex"])
                continue
            chants = parse_mass(tex)
            gabcs = [os.path.join(ROOT, c["gabc"]) for c in chants]
            sources = [tex] + shared + gabcs
            selected = not a.only or slug in a.only

            # 1. the whole Mass
            mass_pdf_rel = "build/masses/%s.pdf" % slug
            if selected and not a.no_compile:
                if needs_build(os.path.join(ROOT, mass_pdf_rel), sources, a.force):
                    os.makedirs(os.path.join(BUILD, "masses"), exist_ok=True)
                    print("Mass   %s" % slug, flush=True)
                    built += latexmk(mass["tex"], "build/masses", slug, log)
                else:
                    skipped += 1

            # 2. each chant on its own
            jobs, out_chants = [], []
            for n, c in enumerate(chants, 1):
                name = "%02d-%s-%s" % (n, slugify(c["part"]), slugify(c["incipit"]))
                rel_dir = "build/chants/%s" % slug
                pdf_rel = "%s/%s.pdf" % (rel_dir, name)
                if selected and not a.no_compile and not a.no_chants:
                    os.makedirs(os.path.join(ROOT, rel_dir), exist_ok=True)
                    tex_rel = "%s/%s.tex" % (rel_dir, name)
                    body = chant_tex(c["line"])
                    tex_abs = os.path.join(ROOT, tex_rel)
                    old = open(tex_abs, encoding="utf-8").read() if os.path.exists(tex_abs) else None
                    if old != body:
                        with open(tex_abs, "w", encoding="utf-8") as f:
                            f.write(body)
                    srcs = [tex_abs] + shared + [os.path.join(ROOT, c["gabc"])]
                    if needs_build(os.path.join(ROOT, pdf_rel), srcs, a.force):
                        jobs.append((tex_rel, rel_dir, name))
                    else:
                        skipped += 1
                gabc_src = os.path.join(ROOT, c["gabc"])
                gabc_rel = "%s/%s.gabc" % (rel_dir, name)
                if selected and not a.no_compile and os.path.exists(gabc_src):
                    os.makedirs(os.path.join(ROOT, rel_dir), exist_ok=True)
                    dst = os.path.join(ROOT, gabc_rel)
                    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(gabc_src):
                        shutil.copy2(gabc_src, dst)
                entry = {k: v for k, v in c.items() if k not in ("line", "gabc") and v}
                entry["source"] = c["gabc"]
                if os.path.exists(gabc_src):
                    with open(gabc_src, encoding="utf-8") as f:
                        entry["latin"] = gabc_latin(f.read())
                    add_doxology(entry)
                    align_texts(entry)
                entry["pdf"] = pdf_rel[len("build/"):]
                entry["gabc"] = gabc_rel[len("build/"):]
                out_chants.append(entry)

            if jobs:
                print("Chants %s (%d)" % (slug, len(jobs)), flush=True)
                with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
                    built += sum(ex.map(lambda j: latexmk(j[0], j[1], j[2], log), jobs))

            zip_rel = "build/zips/%s.zip" % slug
            if selected and not a.no_compile:
                make_zip(slug, mass_pdf_rel, out_chants, zip_rel)
            out_masses.append({"slug": slug, "title": mass["title"], "tex": mass["tex"],
                               "pdf": mass_pdf_rel[len("build/"):], "zip": zip_rel[len("build/"):],
                               "chants": out_chants})
        out_seasons.append({"id": season["id"], "label": season["label"], "masses": out_masses})

    os.makedirs(BUILD, exist_ok=True)
    for dirpath, _, files in os.walk(BUILD):      # index files written by imakeidx
        for f in files:
            if f in ("incipit.idx", "incipit.ilg", "incipit.ind"):
                os.remove(os.path.join(dirpath, f))
    with open(os.path.join(BUILD, "masses.json"), "w", encoding="utf-8") as f:
        json.dump({"title": manifest.get("title", ""), "section": manifest.get("section", ""),
                   "seasons": out_seasons}, f, ensure_ascii=False, indent=2)

    n_m = sum(len(s["masses"]) for s in out_seasons)
    n_c = sum(len(m["chants"]) for s in out_seasons for m in s["masses"])
    print("\n%d Masses, %d chants listed in build/masses.json" % (n_m, n_c))
    if not a.no_compile:
        print("%d PDFs built, %d already up to date" % (built, skipped))
    for line in log:
        print(line)
    return 1 if any(l.startswith(("FAILED", "MISSING")) for l in log) else 0


if __name__ == "__main__":
    sys.exit(main())
