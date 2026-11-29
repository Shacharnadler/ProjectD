# The report uses Hebrew and fontspec, which require XeLaTeX.
$pdf_mode = 5;
# Also route an explicitly selected PDFLaTeX build through XeLaTeX.
$pdflatex = "xelatex %O %S";
