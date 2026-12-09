from sys import argv
from datetime import date, timedelta
from merger import merge_bible_citations
from liturgical_calendar import CALENDARS as cals, liturgical_year, SUNDAYS_AND_FEAST_GOSPELS
from books import get_book_text, matins_gospels
from pathlib import Path
from prayers import weekly_intercessions_2
from collette import COLLETTE
from os import listdir
import subprocess

def day_title(d: date) -> str:
    day_name = cals.get_day_name(d)
    color = cals.get_day_color(d)
    content =  f"""
<h1 style="color: {color}">{day_name}</h1>
"""
    if cals.is_saint(d):
        content += f"""<em>{cals.get_day_saint(d)}</em>"""
    return content


def morning(d: date) -> str:
    gospel = merge_bible_citations(cals.get_gospel_of_day(d, False))
    gospel_text = get_book_text(gospel)
    psalms = merge_bible_citations(cals.get_psalms_of_day(d, 0))
    psalms_text = get_book_text(psalms)
    psalms_text = psalms_text.replace('\n\n', '<br/><br/>')
    color = cals.get_day_color(d)
    return f"""
<p><span style="color: {color}">N</span>el nome del Padre, del Figlio e dello Spirito Santo. Amen.</p><br/>

<p><span style="color: {color}">P</span>adre nostro che sei nei cieli, sia santificato il tuo nome, venga il tuo regno, sia fatta la tua volontà come in cielo così in terra. Dacci oggi il nostro pane quotidiano, e rimetti a noi i nostri debiti come anche noi li rimettiamo ai nostri debitori, e non abbandonarci alla tentazione, ma liberaci dal male. Amen.&nbsp;&nbsp;&nbsp;&nbsp;<em>(×3)</em></p> <br/>
<p><span style="color: {color}">A</span>ve, o Maria, piena di grazia, il Signore è con te. Tu sei benedetta fra le donne e benedetto è il frutto del tuo seno, Gesù. Santa Maria, Madre di Dio, prega per noi peccatori, adesso e nell'ora della nostra morte. Amen.&nbsp;&nbsp;&nbsp;&nbsp;<em>(×3)</em></p><br/>
<p><span style="color: {color}">C</span>redo in un solo Dio, Padre onnipotente, Creatore del cielo e della terra, di tutte le cose visibili e invisibili.</p>
<p>Credo in un solo Signore, Gesù Cristo, unigenito Figlio di Dio, nato dal Padre prima di tutti i secoli: Dio da Dio, Luce da Luce, Dio vero da Dio vero, generato, non creato, della stessa sostanza del Padre; per mezzo di lui tutte le cose sono state create. Per noi uomini e per la nostra salvezza discese dal cielo, e per opera dello Spirito Santo si è incarnato nel seno della Vergine Maria e si è fatto uomo. Fu crocifisso per noi sotto Ponzio Pilato, morì e fu sepolto. Il terzo giorno è risuscitato, secondo le Scritture, è salito al cielo, siede alla destra del Padre. E di nuovo verrà, nella gloria, per giudicare i vivi e i morti, e il suo regno non avrà fine.</p>
<p>Credo nello Spirito Santo, che è Signore e dà la vita, e procede dal Padre e dal Figlio. Con il Padre e il Figlio è adorato e glorificato, e ha parlato per mezzo dei profeti.</p>
<p>Credo la Chiesa, una santa cattolica e apostolica. Professo un solo Battesimo per il perdono dei peccati. Aspetto la risurrezione dei morti e la vita del mondo che verrà. Amen.</p><br/>


<h3>SALMODIA [{psalms}]</h3>
<p style="width: fit-content; margin-inline: auto;"><em>{psalms_text}</em></p><br/>

<h2>EVANGELO [{gospel}]</h2>
<p>{gospel_text.replace('\n', '</p><p>')}</p><br/>

<br/>
<p style="text-align: left;">
Singore Gesù Cristo, Fonte d'acqua viva.&nbsp;&nbsp;&nbsp;&nbsp;<em>Kyrie, eleison.</em><br/>
Singore Gesù Cristo, Via, Verità e Vita.&nbsp;&nbsp;&nbsp;&nbsp;<em>Kyrie, eleison.</em><br/>
Singore Gesù Cristo, Figlio del Dio vivente.&nbsp;&nbsp;&nbsp;&nbsp;<em>Kyrie, eleison.</em><br/>
</p>
<br/>

<p><span style="color: {color}">N</span>el nome del Padre, del Figlio e dello Spirito Santo. Amen.</p>
"""


def midday(d: date) -> str:
    apostle = merge_bible_citations(cals.get_apostle_of_day(d))
    apostle_text = get_book_text(apostle)
    psalms = merge_bible_citations(cals.get_psalms_of_day(d, 1))
    psalms_text = get_book_text(psalms)
    psalms_text = psalms_text.replace('\n\n', '<br/><br/>')
    intercessions = '<br/>'.join(map(lambda x: f"{x}:&nbsp;&nbsp;&nbsp;&nbsp;<em>Kyrie, eleison.</em>", weekly_intercessions_2[(d.weekday()+1)%7][0]))
    color = cals.get_day_color(d)
    
    return f"""
<p><span style="color: {color}">N</span>el nome del Padre, del Figlio e dello Spirito Santo. Amen.</p><br/>

<p><span style="color: {color}">P</span>adre nostro che sei nei cieli, sia santificato il tuo nome, venga il tuo regno, sia fatta la tua volontà come in cielo così in terra. Dacci oggi il nostro pane quotidiano, e rimetti a noi i nostri debiti come anche noi li rimettiamo ai nostri debitori, e non abbandonarci alla tentazione, ma liberaci dal male. Amen.&nbsp;&nbsp;&nbsp;&nbsp;<em>(×3)</em></p> <br/>
<p><span style="color: {color}">A</span>ve, o Maria, piena di grazia, il Signore è con te. Tu sei benedetta fra le donne e benedetto è il frutto del tuo seno, Gesù. Santa Maria, Madre di Dio, prega per noi peccatori, adesso e nell'ora della nostra morte. Amen.&nbsp;&nbsp;&nbsp;&nbsp;<em>(×3)</em></p><br/>
<p><span style="color: {color}">I</span>o credo in Dio, Padre onnipotente, Creatore del cielo e della terra.</p>
<p>E in Gesù Cristo, Suo unico Figlio, nostro Signore, il quale fu concepito di Spirito Santo nacque da Maria Vergine, patì sotto Ponzio Pilato, fu crocifisso, morì e fu sepolto; discese agli inferi; il terzo giorno risuscitò da morte; salì al cielo, siede alla destra di Dio Padre onnipotente: di là verrà a giudicare i vivi e i morti.</p>
<p>Credo nello Spirito Santo, la santa Chiesa cattolica, la comunione dei santi, la remissione dei peccati, la risurrezione della carne, la vita eterna. Amen.</p><br/>

<h3>SALMODIA [{psalms}]</h3>
<p style="width: fit-content; margin-inline: auto;"><em>{psalms_text}</em></p><br/>

<h2>LETTURA [{apostle}]</h2>
<p>{apostle_text.replace('\n', '</p><p>')}</p><br/>

<br/>
<p style="text-align: left;">{intercessions}</p>
<br/>

<p><span style="color: {color}">N</span>el nome del Padre, del Figlio e dello Spirito Santo. Amen.</p>
"""

def evening(d: date) -> str:
    gospel = merge_bible_citations(cals.get_gospel_of_day(d, False))
    gospel_text = get_book_text(gospel)
    psalms = merge_bible_citations(cals.get_psalms_of_day(d, 2))
    psalms_text = get_book_text(psalms)
    psalms_text = psalms_text.replace('\n\n', '<br/><br/>')
    color = cals.get_day_color(d)
    intercessions = '<br/>'.join(map(lambda x: f"{x}:&nbsp;&nbsp;&nbsp;&nbsp;<em>Kyrie, eleison.</em>", weekly_intercessions_2[(d.weekday()+1)%7][1]))
    return f"""
<p><span style="color: {color}">N</span>el nome del Padre, del Figlio e dello Spirito Santo. Amen.</p><br/>

<p><span style="color: {color}">P</span>adre nostro che sei nei cieli, sia santificato il tuo nome, venga il tuo regno, sia fatta la tua volontà come in cielo così in terra. Dacci oggi il nostro pane quotidiano, e rimetti a noi i nostri debiti come anche noi li rimettiamo ai nostri debitori, e non abbandonarci alla tentazione, ma liberaci dal male. Amen.&nbsp;&nbsp;&nbsp;&nbsp;<em>(×3)</em></p> <br/>
<p><span style="color: {color}">A</span>ve, o Maria, piena di grazia, il Signore è con te. Tu sei benedetta fra le donne e benedetto è il frutto del tuo seno, Gesù. Santa Maria, Madre di Dio, prega per noi peccatori, adesso e nell'ora della nostra morte. Amen.&nbsp;&nbsp;&nbsp;&nbsp;<em>(×3)</em></p><br/>
<p><span style="color: {color}">C</span>redo in un solo Dio, Padre onnipotente, Creatore del cielo e della terra, di tutte le cose visibili e invisibili.</p>
<p>Credo in un solo Signore, Gesù Cristo, unigenito Figlio di Dio, nato dal Padre prima di tutti i secoli: Dio da Dio, Luce da Luce, Dio vero da Dio vero, generato, non creato, della stessa sostanza del Padre; per mezzo di lui tutte le cose sono state create. Per noi uomini e per la nostra salvezza discese dal cielo, e per opera dello Spirito Santo si è incarnato nel seno della Vergine Maria e si è fatto uomo. Fu crocifisso per noi sotto Ponzio Pilato, morì e fu sepolto. Il terzo giorno è risuscitato, secondo le Scritture, è salito al cielo, siede alla destra del Padre. E di nuovo verrà, nella gloria, per giudicare i vivi e i morti, e il suo regno non avrà fine.</p>
<p>Credo nello Spirito Santo, che è Signore e dà la vita, e procede dal Padre e dal Figlio. Con il Padre e il Figlio è adorato e glorificato, e ha parlato per mezzo dei profeti.</p>
<p>Credo la Chiesa, una santa cattolica e apostolica. Professo un solo Battesimo per il perdono dei peccati. Aspetto la risurrezione dei morti e la vita del mondo che verrà. Amen.</p><br/>


<h3>SALMODIA [{psalms}]</h3>
<p style="width: fit-content; margin-inline: auto;"><em>{psalms_text}</em></p><br/>

<h2>EVANGELO [{gospel}]</h2>
<p>{gospel_text.replace('\n', '</p><p>')}</p><br/>

<br/>
<p style="text-align: left;">{intercessions}</p>
<br/>

<p><span style="color: {color}">N</span>el nome del Padre, del Figlio e dello Spirito Santo. Amen.</p>
"""

def _rubric(text: str, color: str) -> str:
    return f'<p style="color: {color}; font-style: italic; font-size: 1em; text-align: center;">{text}</p>'

def holy_hour(d: date) -> str:
    day_name = cals.get_day_name(d)
    color = cals.get_day_color(d)
    content =  f"""
<h1 style="color: {color}; text-align: center;">Ora santa</h1>
<h2 style="color: {color}; font-style: italic; font-weight: normal; text-align: center;">in preparazione a {day_name}</h2>
"""

    content += """
<div class="divider"><span>Preghiere introduttive&nbsp;&nbsp;(5')</span></div>
"""
    # Christe Lux Mundi
    content += _rubric("Accendendo una candela, si canta per tre volte il seguente lucernario.", color)
    
    content += '<img src="spartiti/Christe-lux-mundi.cropped.svg">'

    # Atto penitenziale

    
    
    # Salmo 133
    content += _rubric("Poi si canta il <b>Salmo 134 [133]</b>. Ci si segna con la croce alle parole «Da Sion ti benedica il Signore».", color)
    content += '<img src="spartiti/Salmo-133.cropped.svg"><br/>'

    orazione = COLLETTE[liturgical_year(d)][cals.day_code(d)]    
    orazione = orazione.replace('\n', ' ')
    orazione = f'<span style="color: {color}">{orazione[0]}</span>' + orazione[1:]
    content += f"<p>{orazione} Amen.</p>"
    content += "<br/>"
    
    
    content += """
<div class="divider"><span>Scrittura&nbsp;&nbsp;(10')</span></div>
"""
    # Psalm
    # Canticle

    gospel = merge_bible_citations(cals.get_gospel_of_day(d, True))
    if gospel in matins_gospels:
        content += f"""
<h2>EVANGELO DELLA RISURREZIONE DI NOSTRO SIGNORE GESÙ CRISTO [{gospel}]</h2>
"""
    else:
        content += f"""
<h2>EVANGELO [{gospel}]</h2>
"""
    gospel_text = get_book_text(gospel)
    content += f"""
    <p>{gospel_text.replace('\n', '</p><p>')}</p>
"""
    content += "<br/>"
    
    content += """
    <div class="divider"><span>Preghiera silenziosa&nbsp;&nbsp;(20')</span></div>
    """
    
    # Veni Sancte Spiritus (Taizé)
    content += '<img src="spartiti/Veni-Sancte-Spiritus.cropped.svg">'
    
    content += "<br/>"*12
    
    content += """
    <div class="divider"><span>Preghiera di intercessione&nbsp;&nbsp;(10')</span></div>
    """
    
    content += "<br/>"*3
    
    content += '<em style="text-align: center;"></em>'
    
    content += "<br/>"*3
    
    # Padre nostro
    content += '<img src="spartiti/Padre-nostro-I.cropped.svg">'
    
    content += """
    <div class="divider"><span>Preghiera di ringraziamento&nbsp;&nbsp;(5')</span></div>
    """
    
    
    # Magnificat
    # Grande Dossologia
    content += '<img src="spartiti/Grande-dossologia.cropped.svg">'
     
    return content


def dump_to(path: str, content: str):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        f.write(content)

if __name__ == '__main__':
    # spartiti_path = Path(__file__).resolve().parent.parent / "spartiti"
    # for file in filter(lambda x: x.endswith(".ly"), listdir(spartiti_path)):
    #     print(file)
    #     subprocess.run(["lilypond", "--svg", "-dcrop", "-dno-print-pages", "-o", spartiti_path, spartiti_path / file])
    
    
    YEAR = date.today().year
    if len(argv) > 1:
        try:
            YEAR = int(argv[1])
        except:
            pass

    START_DATE = date(YEAR, 1, 1)
    END_DATE = date(((YEAR//5)+1)*5+1, 1, 1)
    
    curr_date = START_DATE
    while curr_date < END_DATE:
        dump_to(f"./pages/titles/{curr_date.year}/{curr_date.month:02}_{curr_date.day:02}-title.html", day_title(curr_date))
        dump_to(f"./pages/daytime/{curr_date.year}/{curr_date.month:02}_{curr_date.day:02}-morning.html", morning(curr_date))
        dump_to(f"./pages/daytime/{curr_date.year}/{curr_date.month:02}_{curr_date.day:02}-midday.html", midday(curr_date))
        dump_to(f"./pages/daytime/{curr_date.year}/{curr_date.month:02}_{curr_date.day:02}-evening.html", evening(curr_date))
        # if cals.is_feast(curr_date):
        #     dump_to(f"./pages/holy_hours/{curr_date.year}_{curr_date.month:02}_{curr_date.day:02}-holy_hour.html", holy_hour(curr_date))

        curr_date += timedelta(1)
