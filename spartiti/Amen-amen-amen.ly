\version "2.21"

% \header { composer = \markup {\italic ""} }

\layout {
  ragged-right = ##f
} 
<<

  \new Staff \with {\remove "Time_signature_engraver"} {
    \omit Score.BarNumber

    \key g \major
    <<
      \new Voice = "melodia" {
        \voiceOne
        b'2 a' | g' fis' | e'4(a' g' fis') | g'1
      }
      \new Voice {
        \voiceTwo
        g'2 fis' | e' d' | c'4(e' d'2) | d'1
      }
    >>
     \bar "|." \break
  }
  
  \new Lyrics \lyricsto "melodia" {
    A -- men, a -- men, a __ men.
  }

  \new Lyrics \lyricsto "melodia" {
    \override LyricText.font-series = #'bold
    A -- men, a -- men, a __ men.
  }

  \new Staff \with {\remove "Time_signature_engraver"} {
    \omit Score.BarNumber

    \clef bass

    \key g \major
     <<
      \new Voice {
        \voiceThree
        d'2 d' | b b | g4(c' b a) <g b>1
      }
      \new Voice {
        \voiceFour
        g2 d | e b, | c4(a, d2) g,1
      }
    >>
  }
>>

\paper {
  indent = 0\mm
}