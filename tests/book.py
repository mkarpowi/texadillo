"""A small book and a paper, to try things on."""
MAIN = r"""\documentclass[11pt]{book}
\usepackage{amsmath,graphicx}
\title{The Lake}
\author{A. Writer}
\begin{document}
\maketitle
\include{one}
\include{two}
\include{three}
\end{document}
"""
ONE = r"""\chapter{The Boat}
The boat was old and slow, and nobody on it said anything, because the lake was still and the light had begun to turn.

% a comment that only the author sees
\begin{secret}
The hidden plan is that the boat sinks.
\end{secret}

They had rowed since \emph{morning}. The distance was $d = v t$, and it did not get smaller.

\begin{equation}
  d = v t \label{eq:d}
\end{equation}

\section{The Shore}
On the shore stood a man with a \textbf{lantern}, who did not wave.
"""
TWO = r"""\chapter{The Lantern}
A lantern is seen from far away. The boat was not.

\begin{itemize}
\item oil
\item a wick
\end{itemize}

Nobody asked whose it was.
"""
THREE = r"""\chapter{The Morning After}
In the morning the lake was empty.
"""
NOTES = "Loose notes about the lantern, which no file includes.\n"
PAPER = r"""\documentclass{article}
\title{On Slow Boats}
\begin{document}
\maketitle
\section{Introduction}
Slow boats arrive too, says the lantern.

\section{Method}
We waited.
\end{document}
"""
FILES = {"lake/main.tex": MAIN, "lake/one.tex": ONE, "lake/two.tex": TWO, "lake/three.tex": THREE, "lake/notes.tex": NOTES, "boats/boats.tex": PAPER}
