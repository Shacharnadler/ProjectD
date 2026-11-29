% Numeric, citation-order BibTeX style with per-entry English/Hebrew direction.
% Minimal project-owned style. Bibliographic data lives in references.bib.
ENTRY { author title journal year volume number pages doi url howpublished note language } {} {}
INTEGERS { nameptr numnames }
STRINGS { names result }
FUNCTION {not} { { #0 } { #1 } if$ }
FUNCTION {authors}
{ author 'names :=
  names num.names$ 'numnames :=
  #1 'nameptr := "" 'result :=
  { nameptr numnames > not }
  { nameptr #1 > { result "; " * 'result := } 'skip$ if$
    result names nameptr "{f. }{vv~}{ll}{, jj}" format.name$ * 'result :=
    nameptr #1 + 'nameptr :=
  } while$
  result
}
FUNCTION {emit}
{ duplicate$ empty$ { pop$ } { write$ ". " write$ } if$ }
FUNCTION {entry}
{ newline$ "\bibitem{" write$ cite$ write$ "}" write$ newline$
  language "english" = { "\begin{english}" write$ newline$ } 'skip$ if$
  author empty$ 'skip$ { authors emit } if$
  year empty$ 'skip$ { "(" write$ year write$ "). " write$ } if$
  title emit
  journal empty$ 'skip$ { "\textit{" write$ journal write$ "}" write$ } if$
  volume empty$ 'skip$ { ", " write$ volume write$ } if$
  number empty$ 'skip$ { "(" write$ number write$ ")" write$ } if$
  pages empty$ 'skip$ { ", " write$ pages write$ } if$
  journal empty$ 'skip$ { ". " write$ } if$
  howpublished emit
  note emit
  doi empty$ 'skip$ { "\newline\url{https://doi.org/" write$ doi write$ "}" write$ } if$
  url empty$ 'skip$ { "\newline\url{" write$ url write$ "}" write$ } if$
  newline$
  language "english" = { "\end{english}" write$ newline$ } 'skip$ if$
}
FUNCTION {article} {entry}
FUNCTION {misc} {entry}
FUNCTION {book} {entry}
FUNCTION {inproceedings} {entry}
FUNCTION {default.type} {entry}
READ
FUNCTION {begin.bib} { "\begin{thebibliography}{99}" write$ newline$ }
EXECUTE {begin.bib}
ITERATE {call.type$}
FUNCTION {end.bib} { "\end{thebibliography}" write$ newline$ }
EXECUTE {end.bib}
