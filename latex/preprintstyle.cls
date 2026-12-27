% preprintstyle.cls -- preprint-style v0.1.2
% One look for preprints and their supplementary information; the Word templates
% word/preprint-style.dotx and word/preprint-style-si.dotx have the same page, fonts, sizes and spacing.
% https://github.com/almakhmudov/preprint-style -- MIT licence, see LICENSE.
%
% Options: a4paper (default) | letterpaper, si, lineno, noplaceholders.
% Other options go to article.
\NeedsTeXFormat{LaTeX2e}[2023/11/01]
\ProvidesClass{preprintstyle}[2026/12/28 v0.1.2 preprint-style]

% ---------------------------------------------------------------- options
\newif\ifpps@twocol  \pps@twocoltrue
\newif\ifpps@letter  \pps@letterfalse
\newif\ifpps@si      \pps@sifalse
\newif\ifpps@lineno  \pps@linenofalse
\newif\ifpps@noph    \pps@nophfalse
\DeclareOption{twocolumn}{}
\DeclareOption{onecolumn}{\ClassWarningNoLine{preprintstyle}{Option onecolumn is not offered; ignored}}
\DeclareOption{a4paper}{\pps@letterfalse}
\DeclareOption{letterpaper}{\pps@lettertrue}
\DeclareOption{si}{\pps@sitrue}
\DeclareOption{lineno}{\pps@linenotrue}
\DeclareOption{noplaceholders}{\pps@nophtrue}
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax
\ifpps@si \pps@twocolfalse \fi % the supplement is set in one column

\ifpps@twocol
  \LoadClass[10pt,twocolumn]{article}
\else
  \LoadClass[10pt,onecolumn]{article}
\fi

% ---------------------------------------------------------------- page
% The 177.8 mm text block is the widest ACS double-column figure (7 in); two
% columns of 85 mm with a 7.8 mm gutter, so ACS (84.7 mm), RSC (83 mm) and AIP
% (85 mm) single-column figures fit at 100 %. Supplementary information (si): one
% column across the whole 177.8 mm block, as wide as the main text.
% Text height: a whole number of 12 pt lines (59 on A4, 55 on US letter), top margin 23 mm.
\newlength\pps@fullwidth   \setlength\pps@fullwidth{177.8mm}
\RequirePackage{geometry}
\ifpps@letter
  \geometry{letterpaper, lines=55, footskip=10.3mm}
\else
  \geometry{a4paper, lines=59, footskip=11mm}
\fi
\geometry{top=23mm, headheight=10pt, headsep=8.5mm, hcentering, columnsep=7.8mm,
  textwidth=\pps@fullwidth}

% ---------------------------------------------------------------- fonts
% Text and maths in a Times design (TeX Gyre Termes, newtxmath), headings,
% captions, tables and running heads in a Helvetica design (TeX Gyre Heros),
% code in a Courier design (TeX Gyre Cursor). Word: Times New Roman, Arial,
% Courier New.
\RequirePackage[T1]{fontenc}
\RequirePackage{amsmath}
\RequirePackage{tgtermes}
\RequirePackage{tgheros}
\RequirePackage{tgcursor}
\RequirePackage{newtxmath}
\RequirePackage[final]{microtype}
\RequirePackage{xcolor}
\RequirePackage{graphicx}
\RequirePackage{booktabs}
\RequirePackage{siunitx}
\RequirePackage[version=4]{mhchem}
\RequirePackage{enumitem}
\RequirePackage{caption}
\RequirePackage{titlesec}
\RequirePackage{fancyhdr}
\RequirePackage{url}
\urlstyle{same}

\definecolor{ppsblue}{HTML}{0072B2}   % links; figure-style blue
\definecolor{ppsred}{HTML}{CC0000}    % placeholders
\definecolor{ppsgrey}{HTML}{666666}   % running heads, line numbers
\definecolor{ppsrule}{HTML}{808080}   % rules of the title block
\definecolor{ppsorcid}{HTML}{A6CE39}  % ORCID iD

% sizes: 10/12 body, 9/11 small, 8/10 captions, tables, references, notes
\renewcommand\small{\@setfontsize\small{9}{11}}
\renewcommand\footnotesize{\@setfontsize\footnotesize{8}{10}}
\newcommand\pps@eight{\fontsize{8}{10}\selectfont}
% the long line of the supplement (177.8 mm) needs a larger body: 11/14
\ifpps@si
  \let\pps@normalsize\normalsize
  \renewcommand\normalsize{\pps@normalsize\fontsize{11}{14}\selectfont}
  \normalsize
\fi
\newcommand\pps@label[1]{%
  {\sffamily\bfseries\fontsize{8}{10}\selectfont\textls[60]{\MakeUppercase{#1}}}}

\setlength\parindent{10pt}
\setlength\parskip{0pt}
\raggedbottom
\frenchspacing
\fussy
\setlength\emergencystretch{1.5em}
\clubpenalty=10000
\widowpenalty=10000
\displaywidowpenalty=10000
\setlength\abovedisplayskip{6pt plus 2pt minus 2pt}
\setlength\belowdisplayskip{6pt plus 2pt minus 2pt}
\setlength\abovedisplayshortskip{3pt plus 2pt}
\setlength\belowdisplayshortskip{6pt plus 2pt minus 2pt}

\sisetup{mode=match, propagate-math-font=true, reset-math-version=false,
  reset-text-family=false, reset-text-series=false, reset-text-shape=false,
  text-family-to-math=true, text-series-to-math=true, per-mode=symbol}

\setlist{itemsep=0pt, parsep=0pt, topsep=4pt plus 1pt, partopsep=0pt}
\setlist[itemize]{label=\textbullet, leftmargin=5mm, labelindent=0pt,
  labelwidth=5mm, labelsep=0pt, align=left}
\setlist[enumerate]{label=\arabic*., leftmargin=5mm, labelindent=0pt,
  labelwidth=5mm, labelsep=0pt, align=left}

% ---------------------------------------------------------------- SI numbering
\ifpps@si
  \renewcommand\thesection{S\arabic{section}}
  \renewcommand\theequation{S\arabic{equation}}
  \renewcommand\thefigure{S\arabic{figure}}
  \renewcommand\thetable{S\arabic{table}}
  \renewcommand\thepage{S\arabic{page}}
\fi

% ---------------------------------------------------------------- headings
% Sans bold, numbered; the number sits in a box of fixed width, so a heading of
% two lines hangs. Level 3: sans italic. \paragraph: run-in, sans bold.
\newlength\pps@numA \newlength\pps@numB \newlength\pps@numC
\ifpps@si
  \setlength\pps@numA{8mm}\setlength\pps@numB{10.5mm}\setlength\pps@numC{14mm}
\else
  \setlength\pps@numA{6mm}\setlength\pps@numB{8.5mm}\setlength\pps@numC{11.5mm}
\fi
\titleformat{\section}[hang]
  {\sffamily\bfseries\fontsize{12}{14}\selectfont\raggedright}
  {\makebox[\pps@numA][l]{\thesection}}{0pt}{}
\titleformat{\subsection}[hang]
  {\sffamily\bfseries\fontsize{10}{12}\selectfont\raggedright}
  {\makebox[\pps@numB][l]{\thesubsection}}{0pt}{}
\titleformat{\subsubsection}[hang]
  {\sffamily\itshape\fontsize{10}{12}\selectfont\raggedright}
  {\makebox[\pps@numC][l]{\thesubsubsection}}{0pt}{}
\titleformat{\paragraph}[runin]
  {\sffamily\bfseries\fontsize{10}{12}\selectfont}{}{0pt}{}[.]
\titlespacing*{\section}{0pt}{12pt plus 3pt minus 2pt}{4pt}
\titlespacing*{\subsection}{0pt}{9pt plus 2pt minus 1pt}{3pt}
\titlespacing*{\subsubsection}{0pt}{6pt plus 2pt minus 1pt}{2pt}
\titlespacing*{\paragraph}{0pt}{3pt plus 1pt}{0.5em}
\setcounter{secnumdepth}{3}

% ---------------------------------------------------------------- captions, floats
\DeclareCaptionFont{pps@eight}{\fontsize{8}{10}\selectfont}
\captionsetup{font={sf,pps@eight}, labelfont={bf}, labelsep=period,
  justification=justified, singlelinecheck=false, skip=6pt}
\captionsetup[table]{position=top, skip=4pt}
% supplement: narrow floats are centred, and a caption of one line is centred under its float
\ifpps@si \captionsetup{singlelinecheck=true} \fi
% table text 8/10 sans (set after LaTeX resets the font of each float)
\def\pps@tabletype{table}
\g@addto@macro\@floatboxreset{\ifx\@captype\pps@tabletype\sffamily\pps@eight\fi}
\setlength\heavyrulewidth{0.75pt}
\setlength\lightrulewidth{0.5pt}
\setlength\cmidrulewidth{0.5pt}
\setlength\aboverulesep{2pt}
\setlength\belowrulesep{2pt}
\setlength\tabcolsep{5pt}

\renewcommand\topfraction{0.9}
\renewcommand\bottomfraction{0.8}
\renewcommand\textfraction{0.07}
\renewcommand\floatpagefraction{0.8}
\renewcommand\dbltopfraction{0.9}
\renewcommand\dblfloatpagefraction{0.8}
\setcounter{topnumber}{3}
\setcounter{bottomnumber}{2}
\setcounter{totalnumber}{4}
\setcounter{dbltopnumber}{2}
\setlength\floatsep{12pt plus 2pt minus 2pt}
\setlength\textfloatsep{14pt plus 4pt minus 2pt}
\setlength\intextsep{12pt plus 2pt minus 2pt}
\setlength\dblfloatsep{12pt plus 2pt minus 2pt}
\setlength\dbltextfloatsep{14pt plus 4pt minus 2pt}
% floats on a page of their own start at the top, not in the middle
\setlength\@fptop{0pt}\setlength\@fpsep{12pt plus 2pt}\setlength\@fpbot{0pt plus 1fil}
\setlength\@dblfptop{0pt}\setlength\@dblfpsep{12pt plus 2pt}\setlength\@dblfpbot{0pt plus 1fil}

% ---------------------------------------------------------------- placeholders, panels
% \ph{text}: bold red placeholder; with the option noplaceholders, any \ph left is an error.
\newcounter{pps@ph}
\NewDocumentCommand\ph{m}{%
  \ifpps@noph
    \ClassError{preprintstyle}{Placeholder left with the option noplaceholders:
      \detokenize{#1}}{Fill in or remove every \string\ph{} before this build.}%
  \else
    \stepcounter{pps@ph}\textcolor{ppsred}{\bfseries #1}%
  \fi}
\AtEndDocument{\ifnum\value{pps@ph}>0
  \ClassWarningNoLine{preprintstyle}{\string\ph{} placeholders typeset: \arabic{pps@ph}\MessageBreak
    (entries in the contents and lists count again)}\fi}

% \panel{a}: a reference to a panel, written as in figure-style, "(a)"
\newcommand\panel[1]{\textup{(#1)}}

% ---------------------------------------------------------------- title block
% \title, \runningtitle, \author[marks]{name}, \orcid{iD} (after its \author),
% \affiliation[mark]{address}, \email{address} (several allowed), \keywords{...},
% \version{...}, \date{...} (default: today), \preprintnotice{...}, \runningauthor{...},
% abstract environment, then \maketitle.
\ExplSyntaxOn
\seq_new:N \g__pps_authors_seq
\seq_new:N \g__pps_pdfauthors_seq
\seq_new:N \g__pps_affils_seq
\seq_new:N \g__pps_emails_seq
\tl_new:N \g__pps_abstract_tl
\tl_new:N \g__pps_keywords_tl
\tl_new:N \g__pps_version_tl
\tl_new:N \g__pps_notice_tl
\tl_new:N \g__pps_runtitle_tl
\tl_new:N \g__pps_runauthor_tl
\RenewDocumentCommand \author { o m }
  {
    \IfNoValueTF {#1}
      { \seq_gput_right:Nn \g__pps_authors_seq {#2} }
      { \seq_gput_right:Nn \g__pps_authors_seq { #2\textsuperscript{#1} } }
    \seq_gput_right:Nn \g__pps_pdfauthors_seq {#2}
  }
% \orcid{0000-0000-0000-0000}: a green "iD" linked to orcid.org, after the last \author
\NewDocumentCommand \orcid { m }
  {
    \seq_gpop_right:NNTF \g__pps_authors_seq \l_tmpa_tl
      {
        \tl_put_right:Nn \l_tmpa_tl { \pps@orcid {#1} }
        \seq_gput_right:NV \g__pps_authors_seq \l_tmpa_tl
      }
      { \ClassError{preprintstyle}{\string\orcid~before~any~\string\author}{Write~\string\orcid~after~its~\string\author.} }
  }
\NewDocumentCommand \affiliation { o m }
  {
    \IfNoValueTF {#1}
      { \seq_gput_right:Nn \g__pps_affils_seq {#2} }
      { \seq_gput_right:Nn \g__pps_affils_seq { \textsuperscript{#1}#2 } }
  }
\NewDocumentCommand \email { m }
  { \seq_gput_right:Nn \g__pps_emails_seq { \href{mailto:#1}{#1} } }
\NewDocumentCommand \keywords { m }
  {
    \ifpps@si
      \ClassWarning{preprintstyle}{The~supplementary~information~has~no~keywords;~not~printed}
    \else \tl_gset:Nn \g__pps_keywords_tl {#1} \fi
  }
\NewDocumentCommand \version { m } { \tl_gset:Nn \g__pps_version_tl {#1} }
\NewDocumentCommand \preprintnotice { m } { \tl_gset:Nn \g__pps_notice_tl {#1} }
\NewDocumentCommand \runningtitle { m } { \tl_gset:Nn \g__pps_runtitle_tl {#1} }
\NewDocumentCommand \runningauthor { m } { \tl_gset:Nn \g__pps_runauthor_tl {#1} }
\bool_new:N \g__pps_titledone_bool
\RenewDocumentEnvironment { abstract } { +b }
  {
    \bool_if:NT \g__pps_titledone_bool
      { \ClassError{preprintstyle}{abstract~after~\string\maketitle}
          {Put~the~abstract~before~\string\maketitle;~it~is~part~of~the~title~block.} }
    \ifpps@si
      \ClassWarning{preprintstyle}{The~supplementary~information~has~no~abstract;~not~printed}
    \else \tl_gset:Nn \g__pps_abstract_tl {#1} \fi
  } { }

\cs_new:Npn \pps_authors: { \seq_use:Nnnn \g__pps_authors_seq { ~and~ } { ,~ } { ~and~ } }
\cs_new:Npn \pps_pdfauthors: { \seq_use:Nnnn \g__pps_pdfauthors_seq { ,~ } { ,~ } { ,~ } }
\cs_new_protected:Npn \pps_affils:
  { \seq_map_inline:Nn \g__pps_affils_seq { ##1 \par } }
\cs_new_protected:Npn \pps_emails:
  {
    \seq_if_empty:NF \g__pps_emails_seq
      { \textsuperscript{*}Corresponding~author:~ \seq_use:Nn \g__pps_emails_seq { ;~ } \par }
  }
% "Version 2, 27 December 2026", "Version 2" or the date alone; nothing if both are empty
\cs_new_protected:Npn \pps_dateline:
  {
    \tl_if_blank:VTF \g__pps_version_tl
      { \tl_if_blank:oF { \@date } { \vspace{3pt} \@date \par } }
      {
        \vspace{3pt} Version~\g__pps_version_tl
        \tl_if_blank:oF { \@date } { ,~\@date } \par
      }
  }
\cs_new_protected:Npn \pps_labelled:nn #1#2
  {
    \begin{list}{}{\setlength\leftmargin{25mm}\setlength\labelwidth{25mm}
      \setlength\labelsep{0pt}\setlength\itemindent{0pt}\setlength\listparindent{10pt}
      \setlength\parsep{0pt}\setlength\topsep{0pt}\setlength\partopsep{0pt}
      \setlength\itemsep{0pt}}
    \item[\pps@label{#1}\hfill] #2
    \end{list}
  }
\cs_new_protected:Npn \pps_rule:
  { \par \begingroup \color{ppsrule} \hrule height 0.5pt \endgroup }
\cs_new_protected:Npn \pps_titleblock:
  {
    \begingroup
    \setlength\parindent{0pt}\raggedright
    \ifpps@si { \color{ppsblue} \pps@label{Supplementary~Information} } \par \vspace{5pt} \fi
    {\sffamily\bfseries\fontsize{17}{20}\selectfont \@title \par}
    \vspace{9pt}
    {\sffamily\fontsize{10}{13}\selectfont \pps_authors: \par}
    \vspace{5pt}
    {\sffamily\fontsize{8}{10}\selectfont \pps_affils: \pps_emails: \pps_dateline: }
    \vspace{9pt}
    \pps_rule:
    % abstract and keywords between two rules; none (as in the supplement): one rule
    \bool_if:nT { ! \tl_if_empty_p:N \g__pps_abstract_tl || ! \tl_if_empty_p:N \g__pps_keywords_tl }
      {
        \vspace{7pt}
        \justifying
        \tl_if_empty:NF \g__pps_abstract_tl
          { \pps_labelled:nn {Abstract} { \g__pps_abstract_tl } }
        \tl_if_empty:NF \g__pps_keywords_tl
          { \vspace{4pt} \pps_labelled:nn {Keywords} { \g__pps_keywords_tl } }
        \vspace{7pt}
        \pps_rule:
      }
    % 14 pt to the text; in one column the first heading takes no more than that (\addvspace)
    \ifpps@twocol \vspace{14pt} \else \addvspace{14pt} \fi
    \endgroup
  }
\cs_new_protected:Npn \pps_pdfinfo:
  {
    \hypersetup{ pdftitle = { \@title }, pdfauthor = { \pps_pdfauthors: } }
    \tl_if_empty:NT \g__pps_runtitle_tl { \tl_gset_eq:NN \g__pps_runtitle_tl \@title }
  }
\renewcommand\maketitle
  {
    \bool_gset_true:N \g__pps_titledone_bool
    \pps_pdfinfo:
    \ifpps@twocol \twocolumn[\pps_titleblock:] \else \pps_titleblock: \fi
    \thispagestyle{ppsfirst}
    \pps@startlineno
  }
\newcommand\pps@runtitle{\g__pps_runtitle_tl}
% a line above the page number on page 1 (licence, "not peer reviewed"); none if empty
\newcommand\pps@notice{\tl_if_blank:VF \g__pps_notice_tl
  { \makebox[0pt]{\raisebox{12pt}[0pt][0pt]{\parbox[b]{\textwidth}{\centering\g__pps_notice_tl}}} }}
\newcommand\pps@runauthor{\ifpps@si Supplementary~Information\else\g__pps_runauthor_tl\fi}
\ExplSyntaxOff
\providecommand\justifying{\rightskip=0pt \leftskip=0pt \parfillskip=0pt plus 1fil}
\newcommand\pps@orcid[1]{\textsuperscript{\kern0.15em\href{https://orcid.org/#1}%
  {\textcolor{ppsorcid}{\bfseries iD}}}}
% the date in British form, "27 December 2026", unless \date says otherwise
\date{\number\day\space\ifcase\month\or January\or February\or March\or April\or May\or
  June\or July\or August\or September\or October\or November\or December\fi\space\number\year}

% ---------------------------------------------------------------- running heads
\newcommand\pps@headfont{\sffamily\fontsize{8}{10}\selectfont\color{ppsgrey}}
\fancypagestyle{ppsfirst}{\fancyhf{}%
  \renewcommand\headrulewidth{0pt}\renewcommand\footrulewidth{0pt}%
  \fancyfoot[C]{\pps@headfont\pps@notice\thepage}}
\fancypagestyle{pps}{\fancyhf{}%
  \renewcommand\headrulewidth{0pt}\renewcommand\footrulewidth{0pt}%
  \fancyhead[L]{\pps@headfont\pps@runtitle}%
  \fancyhead[R]{\pps@headfont\pps@runauthor}%
  \fancyfoot[C]{\pps@headfont\thepage}}
\pagestyle{pps}

% ---------------------------------------------------------------- line numbers
\newcommand\pps@startlineno{}
\ifpps@lineno
  \RequirePackage[switch]{lineno}
  \renewcommand\linenumberfont{\normalfont\sffamily\fontsize{6}{7}\selectfont\color{ppsgrey}}
  \setlength\linenumbersep{4mm}
  \renewcommand\pps@startlineno{\linenumbers}
\fi

% ---------------------------------------------------------------- references
% ACS style with article titles and DOIs (achemso.bst), numbered superscript
% citations that move after punctuation: write "as shown \cite{key}."
\RequirePackage[articletitle=true, doi=true, super=true, biblabel=brackets]{achemso}
\renewcommand\bibfont{\fontsize{8}{10}\selectfont\raggedright}
% DOIs in the text font, linked to https://doi.org/
\newcommand*\doi{\begingroup\let\do\@makeother\dospecials
  \catcode`\{=1 \catcode`\}=2 \pps@doi}
\newcommand*\pps@doi[1]{\endgroup\href{https://doi.org/#1}{\nolinkurl{#1}}}
\setlength\bibsep{1.5pt plus 0.5pt}
% superscript citations without natbib's 1 pt kern before them, as in Word
\renewcommand\NAT@citesuper[3]{\ifNAT@swa
  \if*#2*\else#2\NAT@spacechar\fi
  \unskip\textsuperscript{\NAT@@open#1\NAT@@close}%
  \if*#3*\else\NAT@spacechar#3\fi\else #1\fi\endgroup}
\renewcommand\bibsection{\section*{\refname}}

% ---------------------------------------------------------------- links
\AddToHook{begindocument/before}{%
  \RequirePackage{hyperref}%
  \hypersetup{colorlinks=true, linkcolor=black, citecolor=black, filecolor=black,
    urlcolor=ppsblue, bookmarksnumbered=true, pdfdisplaydoctitle=true,
    pdfcreator={LaTeX with preprint-style v0.1.2}}%
  \pdfstringdefDisableCommands{\def\ph#1{#1}\def\panel#1{(#1)}\def\pps@orcid#1{}%
    \def\textsuperscript#1{}\def\\{ }}%
  \RequirePackage[capitalise,noabbrev]{cleveref}%
  \crefname{equation}{Eq.}{Eqs.}\Crefname{equation}{Eq.}{Eqs.}}

\endinput
