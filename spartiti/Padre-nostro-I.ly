\version "2.21"

stemOff = \hide Staff.Stem
stemOn = \undo \hide Staff.Stem

divisioMaior = {
  \once \override BreathingSign.stencil = #ly:breathing-sign::divisio-maior
  \once \override BreathingSign.Y-offset = #0
  \bar ""
  \breathe
}

\header { composer = \markup {\italic "melodia ambrosiana"} }

\score {

  \new Staff \with {\remove "Time_signature_engraver"} {

    \cadenzaOn
    \stemOff
        
    f'4 g' a' a' a' g' a' g' f' \bar "'"
    f' g' a' a' a' a' a' a' g' f' g' g' \bar "'"
    bes' a' a' g' a' g' f' \bar "'"
    a' a' a' a' a' a' a' g' f' g' \bar "'"
    f' g' a' a' a' a' g' f' g'4. g'4. \bar "|"
    
    f'4 g' a' a' a' a' a' a' a' g' a' g' f' \bar "'"
    f' g' a' a' a' a' a' g' a' g' f' f' \bar "'"
    f' g' a' a' a' a' a' a' a' a' a' a' a' g' f' g' g' \bar "'"
    e' f' g' g' g' a' g' g' g' g' f' g' e' \bar "'"
    g' g' g' g' g' a' g'4. e'4. \bar "|."
  }
  
  \addlyrics {
    Pa -- dre no -- stro che sei nei cie -- li,
    si -- a san -- ti -- fi -- ca -- to il tu -- o no -- me,
    ven -- ga il tu -- o re -- gno,
    si -- a fat -- ta la tu -- a vo -- lon -- tà,
    co -- me in cie -- lo co -- sì in ter -- ra.

    Dac -- ci og -- gi il no -- stro pa -- ne quo -- ti -- dia -- no,
    e ri -- met -- ti a noi i no -- stri de -- bi -- ti
    co -- me an -- che noi li ri -- met -- tia -- mo ai no -- stri de -- bi -- to -- ri,
    e non ab -- ban -- do -- nar -- ci al -- la ten -- ta -- zio -- ne,
    ma li -- be -- ra -- ci dal ma -- le.
  }
}


\paper {
  indent = 0\mm
}