\version "2.21"

\header { composer = \markup {\italic "Taizé"} }

stemOff = \hide Staff.Stem
stemOn = \undo \hide Staff.Stem

  \layout {
    ragged-right = ##f
  }
  
<<


  \new Staff {
    \omit Score.BarNumber
    \clef "treble"
    \key f \major

    <<
      {
        \voiceOne
        d'4 d'8[f'] e'4 d'8 d' | f' f' g'4 a'4. \breathe a'8 |
        a'8[a'] d''[d''] c''4 g'4 | bes'8[a'] f'4 g'2 \bar ":|."
      }
      \new Voice {
        \voiceTwo
        d'4 d'8[d'] d'[(c') d' d'] | d'8[d'] d'4 c'4. c'8 |
        f'8[f'] f'[f'] e'4 d'4 | d'8[d'] d'4 e'2 |
      }
    >>
    \break
  }

  \addlyrics {
    Chri -- ste, lux mun "" -- di, qui se -- qui -- tur te ha -- be -- bit lu -- men -- vi -- tae, lu -- men vi -- tae.
  }

  \new Staff {
    \omit Score.BarNumber
    \clef "bass"
    \key f \major

    <<
      {
        \voiceOne
        a4 a8[a] a4 a8[a] | a8[a] g4 e4. \breathe f8 | c'8[c'] bes[bes] g4 g | g8[f] a4 c'2 \bar ":|."
      }
      \new Voice {
        \voiceTwo
        d4 d8[d] a4 d8[d] | c8[c] bes,4 a,4. f8 | f8[f] bes,[bes,] c4 bes, | g,8[a,] d4 c2 |
      }
    >>
    
  }
>>


\paper {
  indent = 0\mm
}