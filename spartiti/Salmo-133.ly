\version "2.21"

stemOff = \hide Staff.Stem
stemOn = \undo \hide Staff.Stem

\header { composer = \markup {\italic "ST"} }

\score {

  \new Staff \with {\remove "Time_signature_engraver"} {

    \cadenzaOn
    
    ^\markup {\italic Solista}
    e'1 d' e'8 d' c'4 c' \bar "!"

    ^\markup {\italic Tutti}
    c'1 d' c'8 d' e'4 e' \breathe \bar ""
    e'1 a' b' c''4 c'' c''8 b'4 c''8 b' a'4 a' \bar "!"
    a'1 a'8 g' g' a' g' e'4 e' \bar ""
    e'1 d' e'8 f' e'4 e'4 \bar "!"
    e'8 a'1 b' c''4 c'' \bar ""
    c''1 b' c''8 b' a'4 a' \bar "!"

    a'1 g' g'4 g' \bar "" g'8 g'1 f' e'4 e' \bar "!"
    e'1 a' b' c''4 4 \bar "" 4 b'1 c''8 b'4 \bar "|"
    a'4 a' \bar "|."
  }
  
  \addlyrics {
    \override LyricText.self-alignment-X = #LEFT
    Ecco,_bene -- dite
    \override LyricText.self-alignment-X = #CENTER
    il Si -- gno -- re,
    
    \override LyricText.self-alignment-X = #LEFT
    voi_tutti, servi
    \override LyricText.self-alignment-X = #CENTER
    del Si -- gno -- re;
    \override LyricText.self-alignment-X = #LEFT
    voi_che state_nella casa_del_Si --
    \override LyricText.self-alignment-X = #CENTER
    gno -- re du -- ran -- te le not -- ti.
    
    \override LyricText.self-alignment-X = #LEFT
    Alzate
    \override LyricText.self-alignment-X = #CENTER
    le ma -- ni ver -- so~il tem -- pio
    \override LyricText.self-alignment-X = #LEFT
    e_bene -- dite
    \override LyricText.self-alignment-X = #CENTER
    il Si -- gno -- re.

    Da
    \override LyricText.self-alignment-X = #LEFT
    Sion_ti_bene -- dica~il_Si --
    \override LyricText.self-alignment-X = #CENTER
    gno -- re
    \override LyricText.self-alignment-X = #LEFT
    che~ha fatto
    \override LyricText.self-alignment-X = #CENTER
    cie -- lo~e ter -- ra.

    \override LyricText.self-alignment-X = #LEFT
    Gloria~al Padre_e~al
    \override LyricText.self-alignment-X = #CENTER
    Fi -- glio e
    \override LyricText.self-alignment-X = #LEFT
    allo Spirito
    \override LyricText.self-alignment-X = #CENTER
    san -- to,
    \override LyricText.self-alignment-X = #LEFT
    come era_in_prin -- cipio_e_ora_e
    \override LyricText.self-alignment-X = #CENTER
    sem -- pre nei
    \override LyricText.self-alignment-X = #LEFT
    secoli_dei_se --
    \override LyricText.self-alignment-X = #CENTER
    co -- li.
    
    A -- men!
  }
}


\paper {
  indent = 0\mm
}