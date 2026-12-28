// Shared helpers for manuscript v1.0
#let hline = table.hline(stroke: 0.5pt)
#let thline = table.hline(stroke: 0.9pt)
#let ci(a, lo, hi) = [#a #text(size: 7.6pt)[[#lo, #hi]]]
#let status(s) = text(size: 7.6pt, style: "italic", s)
