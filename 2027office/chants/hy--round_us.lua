-- Round us falls the night: notes exactly as in chants/hy--round_us-crop.pdf
-- Drawn by \modernscore (varia/modern_notation.tex). x: distance from the left, on a staff 340 wide.
-- up/dn: notes with stem up / stem down; q quarter, h half, w whole; numbers: 0 = bottom line (E), 1 = first space, 2 = second line (G) ...
-- text: one syllable for each note or chord; a hyphen joins syllables; _ = the syllable before goes on
return {
  key = "s", numbers = true, lineskip = 86, drop = 4.3, above = 4,
  {
    notes = {
      {x=51.8, up="q 2"},
      {x=79.2, up="q 2"},
      {x=101, up="h 1"},
      {x=126.5, up="h 2"},
      {x=152.9, up="w 3"},
      {x=188.1, bar=true},
      {x=201.4, up="q 2"},
      {x=221, up="q 3"},
      {x=247.7, dn="h 4"},
      {x=281, up="h 3"},
      {x=310.1, up="w 2"},
    },
    last = "single",
    text = {
      "Round us falls the night; Sav- ior, be our light.",
      "Earth- ly work is done, Earth- ly sounds are none;",
      "Bless- ed heav’n- ly light Shin- ing through earth’s night:",
    },
  },
  {
    notes = {
      {x=50.9, dn="q 4"},
      {x=80.6, dn="q 5"},
      {x=108.7, dn="h 6"},
      {x=152.4, dn="h 5"},
      {x=195.6, dn="q 4"},
      {x=223.2, up="q 3"},
      {x=252, dn="h 4"},
      {x=295.7, up="h 3"},
    },
    last = "single",
    text = {
      "Through the hours in dark- ness shroud- ed",
      "Still our love thy pres- ence seek- ing,",
      "Fa- ther who of love hath told us,",
    },
  },
  {
    notes = {
      {x=41.8, up="q 2"},
      {x=70.1, up="q 3"},
      {x=98.6, dn="h 4"},
      {x=144.7, up="h 3"},
      {x=190.6, up="q 2"},
      {x=218.6, up="q 1"},
      {x=247.2, up="h 2"},
      {x=293, up="h 1"},
    },
    last = "single",
    text = {
      "Let us see thy face un- cloud- ed.",
      "Safe from e- vil in thy keep- ing;",
      "On- ly Son, so strong to hold us,",
    },
  },
  {
    notes = {
      {x=44.4, up="q 2"},
      {x=67.4, up="q 2"},
      {x=93.1, up="h 1"},
      {x=117.6, up="h 2"},
      {x=143.5, up="w 3"},
      {x=176.8, bar=true},
      {x=197, up="q 2"},
      {x=230.2, up="q 3"},
      {x=258.2, dn="h 4"},
      {x=282.7, up="h 3"},
      {x=306, up="w 2"},
    },
    last = "final",
    text = {
      "Let thy glo- ry shine In these hearts of thine.",
      "Phan- toms none to fear With thy Spir- it near.",
      "Spir- it too we praise Through the length of days.",
    },
  },
}
