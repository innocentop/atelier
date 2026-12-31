"""Page layout of the modern-notation Compline book, where it differs from the chant edition."""
LAYOUT=[]          # (text in the book, replacement[, how often it occurs])
HYMNPAGES={}       # chant file -> (room on the first page, smallest number of pages)
KEYS={}            # pattern of a file name -> transposition (0 C, -5 down a fourth, 5 up a fourth, 2 up a step ...)
SAMEKEY=[('chants/english--an--protect_us_lord','chants/an--salva_nos--dominican')]   # English and Latin of the same chant
KEYS['haec_dies']=-5
DIVIDE={'chants/hy--iesu_nostra_redemptio.english':4,'chants/hy--iesu_nostra_redemptio':4}   # hymn -> verses on its first page
for k in DIVIDE: HYMNPAGES[k]=(478,2)

HYMNPAGES['chants/hy--te_lucis--ferial']=HYMNPAGES['chants/hy--te_lucis--ferial.english']=(375,1)
GAPS={'chants/rp--in_pace--dominican':2,'chants/rp--media_vita--dominican':1,'chants/an--salve_regina--dominican':2,'varia/dominic--ora_pro_nobis--concede_quaesumus.tex#2':3}   # space between the lines of a chant, where it is not 6.5 pt
LAYOUT+=[
 (' \\subsubsection{Responsorium prolixum} \\vspace{4pt}\\noindent\\textit{Saturdays, Sundays','\\newpage\\enlargethispage{18pt} \\subsubsection{Responsorium prolixum} \\vspace{4pt}\\noindent\\textit{Saturdays, Sundays'),
 ('\\textit{In the midst of life, we are in death.','\\small\\textit{In the midst of life, we are in death.'),
 ('\\newpage \\subsubsection{Responsory} \\vspace{4pt}\\noindent\\textit{During the Paschal','\\normalsize\\newpage \\subsubsection{Responsory} \\vspace{4pt}\\noindent\\textit{During the Paschal'),
 ('\\subsection{The Ascension until Pentecost}','\\newpage\\subsection{The Ascension until Pentecost}'),
 ('\\subsection{Pentecost}','\\newpage\\subsection{Pentecost}'),
 ('\\vspace{6pt} \\noindent\\textit{Or:}\\par','\\newpage \\noindent\\textit{Or:}\\par'),
 (' \\subsubsection{\\lectio{\\normalsize\\textnormal{I}}{Antiphona}{}}   \\index[Antiphons]{Salve Regina}','\\enlargethispage{18pt} \\subsubsection{\\lectio{\\normalsize\\textnormal{I}}{Antiphona}{}}   \\index[Antiphons]{Salve Regina}'),
 ('\\input{varia/final_antiphons--english}','\\enlargethispage{18pt}{\\small\\input{varia/final_antiphons--english}\\par}'),
 (' \\subsubsection{\\lectio{\\normalsize\\textnormal{I}}{Antiphona}{}}   \\index[Antiphons]{Magne Pater}','\\newpage \\subsubsection{\\lectio{\\normalsize\\textnormal{I}}{Antiphona}{}}   \\index[Antiphons]{Magne Pater}'),
 (' \\subsubsection{\\lectio{\\normalsize\\textnormal{VIII c}}{Antiphona}{Ps 129 (130):1}}','\\enlargethispage{18pt} \\subsubsection{\\lectio{\\normalsize\\textnormal{VIII c}}{Antiphona}{Ps 129 (130):1}}'),
]

GAPS['chants/rp--o_spem_miram--tp_et_non_tp']=3
TURN={'chants/rp--o_spem_miram--tp_et_non_tp':'. Qui'}      # the page is turned before this word
S='\\section[The Solemnities of the Lord during Ordinary Time]{The Solemnities of the Lord\\\\during Ordinary Time}\n'
LAYOUT.append((S+'\\subsection{',' \\newpage'+S+'\\subsection{'))
FACING=('chants/an--evigila--dominican--compline','chants/an--alleluia_resurexit--dominican')   # chart form: canticle on the facing page, so that the spreads after it stay together
