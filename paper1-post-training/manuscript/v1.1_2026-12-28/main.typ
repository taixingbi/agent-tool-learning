// Paper 1 manuscript v1.1 (D-104; v1.0 = D-102 unchanged in ../v1.0_2026-12-27). Compile:  python -c "import typst; typst.compile('main.typ', output='main.pdf')"
// Every number traces to a file listed in claim_evidence_matrix.md; figures come from scripts/make_figures.py.

#set document(title: "Prompt Optimization versus Model Post-Training for Agent Tool Routing: A Controlled Empirical Study")
#set page(paper: "us-letter", margin: (x: 1in, y: 1in), numbering: "1")
#set text(font: "Libertinus Serif", size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.62em, spacing: 0.95em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => block(above: 1.4em, below: 0.8em, text(size: 12.5pt, weight: "bold", it))
#show heading.where(level: 2): it => block(above: 1.1em, below: 0.6em, text(size: 11pt, weight: "bold", it))
#show heading.where(level: 3): it => block(above: 0.9em, below: 0.5em, text(size: 10.5pt, weight: "bold", style: "italic", it))
#show figure.caption: it => align(left, text(size: 9pt, it))
#show figure.where(kind: table): set figure.caption(position: top)
#show figure.where(kind: image): set figure(placement: auto)
#set table(stroke: none, inset: (x: 4pt, y: 2.6pt))
#show table: set text(size: 8.6pt)
#set math.equation(numbering: "(1)")
#show link: set text(fill: rgb("#1f4e9c"))

#import "lib.typ": *

#align(center)[
  #text(size: 16pt, weight: "bold")[Prompt Optimization versus Model Post-Training\ for Agent Tool Routing: A Controlled Empirical Study]
  #v(0.6em)
  #text(size: 10.5pt)[Anonymous authors]
  #v(0.2em)
  #text(size: 9pt, style: "italic")[Manuscript draft v1.1 (2026-12-28): integrates the E2 GEPA baseline and the E1 confirm3 confirmation. Provisional title. Not peer reviewed.]
]
#v(0.8em)

#include "sections/00_abstract.typ"
#include "sections/01_introduction.typ"
#include "sections/02_related_work.typ"
#include "sections/03_problem.typ"
#include "sections/04_benchmarks.typ"
#include "sections/05_methodology.typ"
#include "sections/06_post_training.typ"
#include "sections/07_input_side.typ"
#include "sections/08_propensity.typ"
#include "sections/09_capability.typ"
#include "sections/10_efficiency.typ"
#include "sections/11_generalization.typ"
#include "sections/12_discussion.typ"
#include "sections/13_limitations.typ"
#include "sections/14_conclusion.typ"

#pagebreak()
#counter(heading).update(0)
#set heading(numbering: "A.1", supplement: [Appendix])
#include "sections/15_appendix.typ"

#bibliography("references.bib", title: "References", style: "ieee")
