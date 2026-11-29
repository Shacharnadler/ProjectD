\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{procurement}[2026/11/21 Preparatory report]
\LoadClass[11pt,a4paper,oneside]{report}
\RequirePackage[margin=2.5cm,headheight=16pt]{geometry}
\RequirePackage{fontspec}
\RequirePackage{amsmath,amssymb,booktabs,longtable,array,graphicx,float}
\RequirePackage{xcolor,setspace,fancyhdr}
\RequirePackage{polyglossia}
\setdefaultlanguage{hebrew}
\setotherlanguage{english}
\setmainfont{LiberationSerif-Regular.ttf}[Path=fonts/,BoldFont=LiberationSerif-Bold.ttf,ItalicFont=LiberationSerif-Italic.ttf,BoldItalicFont=LiberationSerif-BoldItalic.ttf]
\newfontfamily\hebrewfont[Script=Hebrew,Path=fonts/,BoldFont=LiberationSerif-Bold.ttf,ItalicFont=LiberationSerif-Italic.ttf,BoldItalicFont=LiberationSerif-BoldItalic.ttf]{LiberationSerif-Regular.ttf}
\newfontfamily\hebrewfontsf[Script=Hebrew,Path=fonts/]{LiberationSans-Regular.ttf}
\newfontfamily\englishfont[Path=fonts/,BoldFont=LiberationSerif-Bold.ttf,ItalicFont=LiberationSerif-Italic.ttf]{LiberationSerif-Regular.ttf}
\newfontfamily\englishfonttt[Path=fonts/]{DejaVuSansMono.ttf}
\RequirePackage[unicode,colorlinks=true,linkcolor=black,citecolor=blue,urlcolor=blue]{hyperref}
\RequirePackage{xurl}
\urlstyle{same}
\pdfstringdefDisableCommands{\def\textenglish#1{#1}\def\en#1{#1}}
\newcommand{\en}[1]{\textenglish{#1}}
\newcommand{\field}[1]{\textenglish{{\fontsize{8.5}{10}\selectfont\texttt{\detokenize{#1}}}}}
\newcommand{\src}[1]{\par{\small\textbf{מקור:} #1}\par}
\newcommand{\planned}{\textbf{מעמד: הצעה למחקר וליישום; טרם נבחנה בניסוי.}}
\setstretch{1.15}
\setlength{\parskip}{4pt}
\setlength{\parindent}{0pt}
\setlength{\emergencystretch}{3em}
\renewcommand{\arraystretch}{1.25}
\pagestyle{fancy}\fancyhf{}
\fancyhead[R]{\small דוח מכין: תמיכה בהחלטות ועדת רכש}
\fancyfoot[C]{\thepage}
\renewcommand{\headrulewidth}{0.3pt}
\setcounter{tocdepth}{1}


\newcommand{\ReportTitlePage}{%
\begin{titlepage}\centering
\fbox{\begin{minipage}{0.88\textwidth}\centering\vspace{0.7cm}
{\Large\Institution\par}\vspace{1.0cm}
{\Huge\ReportTitle\par}\vspace{0.65cm}
{\Large\ReportSubtitle\par}\vspace{0.6cm}
{\LARGE\ReportType\par}\vspace{0.55cm}
\vspace{2.2cm}
\StudentNames\par\medskip\CourseName\par\Lecturer\par\ReportDate\par\vspace{0.7cm}
{\small\ReportCopyright\par}\vspace{0.6cm}
\end{minipage}}
\end{titlepage}}

\gappto\captionshebrew{\renewcommand{\bibname}{רשימת מקורות}}

% Reset the report language and direction before headings; mathematical and
% English passages must not determine the alignment of the next Hebrew heading.
\AddToHook{cmd/chapter/before}{\par\selectlanguage{hebrew}\setRTL}
\AddToHook{cmd/section/before}{\par\selectlanguage{hebrew}\setRTL}
\AddToHook{cmd/subsection/before}{\par\selectlanguage{hebrew}\setRTL}

% Use an explicit LTR layout box containing RTL title text. The physical right
% alignment is independent of direction state left by preceding tables or math.
\newcommand{\ReportHeadingLine}[2]{%
  \begin{LTR}\noindent
  \makebox[\linewidth][r]{\texthebrew{#1\bfseries #2}}\par
  \end{LTR}}
\AddToHook{begindocument/end}{%
  \def\@makechapterhead#1{%
    \vspace*{32\p@}%
    {\parindent\z@\normalfont
     \ifnum\c@secnumdepth>\m@ne
       \ReportHeadingLine{\huge}{\@chapapp\space\thechapter}%
       \nobreak\vskip14\p@
     \fi
     \interlinepenalty\@M
     \ReportHeadingLine{\Huge}{#1}%
     \nobreak\vskip28\p@}}%
  \def\@makeschapterhead#1{%
    \vspace*{32\p@}%
    {\parindent\z@\normalfont\interlinepenalty\@M
     \ReportHeadingLine{\Huge}{#1}%
     \nobreak\vskip28\p@}}%
}
