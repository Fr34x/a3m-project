#import "@preview/grape-suite:4.0.0": seminar-paper

#let authors = (
  "Javier Alcaraz",
  "Antonio Falcon",
  "Giacomo Tuchacek",
)

#show: seminar-paper.project.with(
  title: "Lab Session X: [Topic]",
  subtitle: "Algorithmic Methods for Mathematical Models (AMMM)",
  university: [Universitat Politècnica de Catalunya (UPC)],
  faculty: [Facultat d'Informàtica de Barcelona (FIB)],
  institute: [],
  seminar: [AMMM],
  semester: [],
  instructor: [],
  submit-to: [],
  submit-by: [Group Members],
  author: authors.join(", "),
  date: datetime.today(),
  show-declaration-of-independent-work: false,
)

// Table of Contents
#outline(title: [Table of Contents], indent: auto)
#pagebreak()

= Problem Statement

= Part A: [Title]

== [Subsection A.1]

// Table example
#figure(
  table(
    columns: 4,
    table.header([*Instance*], [*Col 1*], [*Col 2*], [*Col 3*]),
    [`inst_01.dat`], [], [], [],
  ),
  caption: [Table caption.],
)

== [Subsection A.2]

// Figure example
#figure(
  // #image("fig_a.png", width: 85%)
  rect(width: 80%, height: 4cm)[Figure placeholder],
  caption: [Figure caption.],
)

*Observations.*

= Part B: [Title]

== [Subsection B.1]

== [Subsection B.2]

== [Subsection B.3]

*Discussion.*
