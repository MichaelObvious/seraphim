\version "2.21"

stemOff = \hide Staff.Stem
stemOn = \undo \hide Staff.Stem

%\header { composer = \markup {\italic ""} }

\score {

  \new Staff \with {\remove "Time_signature_engraver"} {

    \key g \major

    \cadenzaOn
    
    ^\markup {\italic Solista}
    b'1 d'' b'4 b' \bar "||" \break
  }
  
  \addlyrics {
    \override LyricText.self-alignment-X = #LEFT
    Benedi -- ciamo~il_Si
    \override LyricText.self-alignment-X = #CENTER
    gno -- re:
  }
}

<<
  \new Staff \with {\remove "Time_signature_engraver"} {
    \key g \major

    \cadenzaOn

    ^\markup {\italic Tutti}
    b'8 g'4 g'8 g' g' fis' g' a'4 a' \bar "" d''8 b'(a') g' a' b'4 b' \bar "" r8 c''8(b') a'4 \fermata \bar "|"
    b'8 g'4 g'8 g' a' b' c''4 c'' d''8 d''4 c''8 d'' b'(a') b'4. \bar "" r8 c''8(b') a'4 \fermata \bar "|"
    b'8 c''4 b'8 g' a' b'4 b' \bar "" d'' d'' c''8 b' c'' d''4 d'' r8 \bar "|" d''8(c'') a'4 g'(a') b'2 \fermata \bar "|."
  }

  \addlyrics {
    A te, cre -- a -- to -- re del mon -- do, la lo __ de per sem -- pre.
    A __ men!
    A te, no -- stro Sal -- va -- to -- re, o -- no -- re e glo __ ria.
    A __ men!
    A te, Fuo -- co d'A -- mo -- re, l'in -- no il can -- to nuo -- vo.
    A __ men! A __ men!
  }

  \new Staff \with {\remove "Time_signature_engraver"} {
    \key g \major

    \cadenzaOn
    <<
      {
        \voiceOne
        b'8 g'4 d''8 d'' e'' b' c'' d''4 e''
        a'8 g'(fis') g' e' fis'4 fis'
      }
      \new Voice {
        \voiceTwo
        b'8 g'4 b8 b c' d' e' fis'4 g'
        fis'8 g'(dis') e' c' b4 b
      }
    >>
    \oneVoice
    r8
    <<
      {
        \voiceOne
        g'4  fis'
        b'8 g'4 g'8 g' g' fis' e'4 e'
        fis'8 fis'4 g'8 g' e'(e') fis'4.
      }
      \new Voice {
        \voiceTwo
        a4 dis'
        b'8 g'4 e'8 e' e' dis' a4 a
        dis'8 b4 e'8 e' c'(c') b4.
      }
    >>
    \oneVoice
    r8
    <<
      {
        \voiceOne
        g'4 fis'
        b'8 c''4 e''8 e'' e'' d''4 d''
        fis'4 g' a'8 b' g' fis'4 fis'
      }
      \new Voice {
        \voiceTwo
        a4 dis'
        b'8 a'4  g'8 e' c' g'4 g'
        dis'4 e' fis'8 g' e' dis'4 c'
      }
    >>
    \oneVoice
    r8
    <<
      {
        \voiceOne
        d''8(e'') d''4
        b'4(d'') d''2
      }
      \new Voice {
        \voiceTwo
        g'4 fis'
        g'4(<fis' dis'>) <g g'>2
      }
    >>
  }
>>


\paper {
  indent = 0\mm
}