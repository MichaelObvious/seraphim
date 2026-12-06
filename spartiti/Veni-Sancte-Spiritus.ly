\version "2.21"

\header { composer = \markup {\italic "Taizé"} }

stemOff = \hide Staff.Stem
stemOn = \undo \hide Staff.Stem

<<

  \new Staff {
    \omit Score.BarNumber
    \clef "treble"
    \key g \major
    
    ^\p
    <<
      \new Voice = "melodia" {
        \voiceOne
        b4 b b b |
        e' fis' dis'2 |
        e'4^\< e'8 fis' g'4 g'\!
        a' g'8 a' b'4 b'
        b' b' c'' c''
        d'' a' b'2
        g'4^\> g' a' g'\!
        fis'8(e') fis'4 e'2
      }
      \new Voice {
        \voiceTwo
        b4 b b b
        c' c' b2
        b4 b8 b e'4 e'
        e' e'8 e' dis'4 dis'
        e' d' c' e'
        d'8(e') fis'4 <d' g'>2
        e'4 e' fis' e' e' dis' e'2
      }
    >>
    \break
  }

  \new Lyrics \lyricsto "melodia" {
    Ve -- ni San -- cte Spi -- ri -- tus,
    tu -- i a -- mo -- ris i -- gnem ac -- cen -- de.
    Ve -- ni San -- cte Spi -- ri -- tus,
    ve -- ni San -- cte Spi __ ri -- tus.
  }

  \new Staff {
    \omit Score.BarNumber
    \clef "bass"
    \key g \major

    <<
      {
        \voiceOne
        g4 g fis fis
        g a fis2
        g4 g8 fis e4 e
        a b8 a fis4 fis
        g g a g
        fis8(g) a4 g2
        c'4 c' c' b
        b fis g2
      }
      \new Voice {
        \voiceTwo
        e4 e d d
        c a, b,2
        e4 e8 d c4 c
        c c8 c b,4 b,
        e e a, a,
        d d  g2
        c'4 b a e
        b, b, e2
      }
    >>
    
  }
>>

\paper {
  indent = 0\mm
}