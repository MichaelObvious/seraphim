from functools import reduce
from itertools import takewhile, chain
from math import sqrt
from operator import concat
import re
from statistics import mean, median, stdev, variance
from merger import merge_bible_citations
import os
from pathlib import Path

PARSED_GOSPELS = {}
PARSED_NT = {}
PARSED_AT = {}
PARSED_PS = {}
PARSED_BOOKS = {}
AVERAGE_VERSICLE_LENGTH = 1

DATA_PATH = Path(__file__).resolve().parent

def load_ps():
    global PARSED_PS
    MODULE_NAME = 'parsed_ps'
    PARSED_FILE = DATA_PATH / f'{MODULE_NAME}.py'
    if os.path.exists(PARSED_FILE):
        # try:
            parsed_at_module = __import__(MODULE_NAME, globals(), locals(), ['PARSED_PS'], 0)
            PARSED_PS = parsed_at_module.PARSED_PS
            return
        # except:
        #     pass

    with open(DATA_PATH / 'salmi.txt', 'r', encoding='utf-8') as file:
        text = file.read()
    
    # Split the text into psalms using the psalm headers
    psalm_pattern = r'LIBRO DEI SALMI - Salmo (\d+(?: \(\d+\))?)'
    psalm_sections = re.split(psalm_pattern, text)
    
    # The first element is empty, then we have alternating psalm numbers and content
    psalms = {}
    for i in range(1, len(psalm_sections), 2):
        if i + 1 < len(psalm_sections):
            psalm_num = psalm_sections[i].strip()
            content = psalm_sections[i + 1]
            
            # Extract versicles using number patterns
            versicle_pattern = r'\d+\s+(.*?)(?=\d+\s+|$)'
            versicles = re.findall(versicle_pattern, content, re.DOTALL)
            
            # Clean up the versicle text
            cleaned_versicles = []
            for versicle in versicles:
                # Remove extra whitespace and clean the text
                cleaned = versicle
                cleaned_versicles.append(cleaned)
            
            # Use the main psalm number (handle cases like "10 (9)")
            main_num = psalm_num.split()[0]
            psalms[main_num] = cleaned_versicles
            psalms[main_num][-1] = psalms[main_num][-1] + '\n'
    
    # Create the final structure with "Sal" key
    result = {"Sal": []}
    
    # Add psalms in numerical order
    for i in range(1, 151):  # Psalms 1-150
        psalm_key = str(i)
        if psalm_key in psalms:
            result["Sal"].append(psalms[psalm_key])
        else:
            # If psalm is missing, add empty array
            result["Sal"].append([])
    
    PARSED_PS = result

    with open(PARSED_FILE, 'w') as f:
        f.write('PARSED_PS = ')
        import pprint
        pprint.pprint(PARSED_PS, f)

import re
import pprint

BOOKS = {  # unchanged
    'Genesi': 'Gen', "Esodo": "Es", "Levitico": "Lv", "Numeri": "Nm",
    # ... rest of your dict ...
    "Malachia": "Ml",
}

SUP_DIGITS = '⁰¹²³⁴⁵⁶⁷⁸⁹'
SUP_TO_ASCII = str.maketrans(SUP_DIGITS, '0123456789')
# \d matches exactly the chars where str.isdecimal() is True (superscripts excluded)
TOKEN_RE = re.compile(rf'(?P<ch>\d+)|(?P<vs>[{SUP_DIGITS}]+)')


def _split_books(testo):
    """Locate every book once; return [(abbrev, body_text), ...]."""
    found = []  # (index of title, index where body starts)
    pos = 0
    BOOKS = {'Genesi': 'Gen',
    "Esodo": "Es",
    "Levitico": "Lv",
    "Numeri": "Nm",
    "Deuteronomio": "Dt",
    "Giosuè": "Gs",
    "Giudici": "Gdc",
    "Rut": "Rt",
    "1 Samuele": "1Sam",
    "2 Samuele": "2Sam",
    "1 Re": "1Re",
    "2 Re": "2Re",
    "Cronache 1": "1Cr",
    "Cronache 2": "2Cr",
    "Esdra": "Esd",
    "Neemia": "Ne",
    "Tobia": "Tb",
    "Giuditta": "Gdt",
    "Ester": "Est",
    "Maccabei 1": "1Mac",
    "Maccabei 2": "2Mac",
    "Giobbe": "Gb",
    "Proverbi": "Pr",
    "Qoelet": "Qo",
    "Cantico dei cantici": "Ct",
    "Sapienza": "Sap",
    "Siracide": "Sir",
    "Isaia": "Is",
    "Geremia": "Ger",
    "Lamentazioni": "Lam",
    "Baruc": "Bar",
    "Ezechiele": "Ez",
    "Daniele": "Dn",
    "Osea": "Os",
    "Gioele": "Gl",
    "Amos": "Am",
    "Abdia": "Abd",
    "Giona": "Gn",
    "Michea": "Mi",
    "Naum": "Na",
    "Abacuc": "Ab",
    "Sofonia": "Sof",
    "Aggeo": "Ag",
    "Zaccaria": "Zc",
    "Malachia": "Ml"
    }
    for i, book in enumerate(BOOKS):
        needle = book if i == 0 else '\n' + book
        idx = testo.find(needle, pos)
        if idx == -1:
            print(f'Book not found: {book!r}')
            raise ValueError(f'Book not found: {book!r}')
        pos = idx + len(needle) + 1          # skip the newline after the title
        found.append((idx, pos))

    ends = [idx for idx, _ in found[1:]] + [len(testo)]
    return [(abbrev, testo[start:end])
            for abbrev, (_, start), end in zip(BOOKS.values(), found, ends)]


def _parse_book(title, body):
    print('\n' + title)
    chapters = []
    versicles = []
    last = 0                                  # end of the previous token
    for m in TOKEN_RE.finditer(body):
        text = body[last:m.start()]           # text preceding this token
        last = m.end()
        if m.lastgroup == 'ch':               # chapter number
            print(f"  {m.group()}", end="")
            if int(m.group()) != 1:
                versicles.append(text)
                chapters.append(versicles)
                versicles = []
        else:                                 # superscript verse number
            if int(m.group().translate(SUP_TO_ASCII)) != 1:
                versicles.append(text)
    versicles.append(body[last:])             # tail of the book
    chapters.append(versicles)
    return chapters


def load_at():
    global PARSED_AT
    MODULE_NAME = 'parsed_at'
    PARSED_FILE = DATA_PATH / f'{MODULE_NAME}.py'
    if os.path.exists(PARSED_FILE):
        # try:
            parsed_at_module = __import__(MODULE_NAME, globals(), locals(), ['PARSED_AT'], 0)
            PARSED_AT = parsed_at_module.PARSED_AT
            return
        # except:
        #     pass

    if PARSED_FILE.exists():
        parsed_at_module = __import__(MODULE_NAME, globals(), locals(), ['PARSED_AT'], 0)
        PARSED_AT = parsed_at_module.PARSED_AT
        return
    
    # print("YO")

    # print("PARSING AT")
    with open(DATA_PATH / 'antico_testamento.txt', encoding='utf-8') as f:
        testo = f.read()
    print(len(testo))

    PARSED_AT = {title: _parse_book(title, body)
                 for title, body in _split_books(testo)}

    with open(PARSED_FILE, 'w', encoding='utf-8') as f:
        f.write('PARSED_AT = ')
        pprint.pprint(PARSED_AT, f)


# def load_at():
#     global PARSED_AT
#     MODULE_NAME = 'parsed_at'
#     PARSED_FILE = DATA_PATH / f'{MODULE_NAME}.py'
#     if os.path.exists(PARSED_FILE):
#         # try:
#             parsed_at_module = __import__(MODULE_NAME, globals(), locals(), ['PARSED_AT'], 0)
#             PARSED_AT = parsed_at_module.PARSED_AT
#             return
#         # except:
#         #     pass

#     print("PARSING AT")
#     BOOKS = {'Genesi': 'Gen',
#     "Esodo": "Es",
#     "Levitico": "Lv",
#     "Numeri": "Nm",
#     "Deuteronomio": "Dt",
#     "Giosuè": "Gs",
#     "Giudici": "Gdc",
#     "Rut": "Rt",
#     "1 Samuele": "1Sam",
#     "2 Samuele": "2Sam",
#     "1 Re": "1Re",
#     "2 Re": "2Re",
#     "Cronache 1": "1Cr",
#     "Cronache 2": "2Cr",
#     "Esdra": "Esd",
#     "Neemia": "Ne",
#     "Tobia": "Tb",
#     "Giuditta": "Gdt",
#     "Ester": "Est",
#     "Maccabei 1": "1Mac",
#     "Maccabei 2": "2Mac",
#     "Giobbe": "Gb",
#     "Salmi": "Sal",
#     "Proverbi": "Pr",
#     "Qoelet": "Qo",
#     "Cantico dei Cantici": "Ct",
#     "Sapienza": "Sap",
#     "Siracide": "Sir",
#     "Isaia": "Is",
#     "Geremia": "Ger",
#     "Lamentazioni": "Lam",
#     "Baruc": "Bar",
#     "Ezechiele": "Ez",
#     "Daniele": "Dn",
#     "Osea": "Os",
#     "Gioele": "Gl",
#     "Amos": "Am",
#     "Abdia": "Abd",
#     "Giona": "Gn",
#     "Michea": "Mi",
#     "Naum": "Na",
#     "Abacuc": "Ab",
#     "Sofonia": "Sof",
#     "Aggeo": "Ag",
#     "Zaccaria": "Zc",
#     "Malachia": "Ml"
#     }
#     SUP_DIGITS = '⁰¹²³⁴⁵⁶⁷⁸⁹'
#     SUP_DIGITS_MAP = {d:str(v) for v,d in enumerate(SUP_DIGITS)}

#     testo = ''
#     with open(DATA_PATH / 'antico_testamento.txt') as f:
#         testo = f.read()

#     for book_idx, book in enumerate(BOOKS):
#         assert book in testo
#         if book_idx != 0:
#             to_find_book = '\n'+book
#         else:
#             to_find_book = book
#         testo = testo[testo.find(to_find_book)+len(to_find_book)+1:]
#         title = BOOKS[book]
#         print('\n' + title)
#         chapters = []
#         versicles = []
#         while True:
#             next_book_idx = testo.find('\n'+list(BOOKS.keys())[book_idx+1] if book_idx+1 < len(BOOKS) else 'ashfbshkasjkadbajs1214312asda')
#             if next_book_idx == -1:
#                 next_book_idx = len(testo)

#             chapters_indexes = [i for i,x in enumerate(testo) if x.isdecimal()]
#             chapter_idx = chapters_indexes[0] if len(chapters_indexes) > 0 else len(testo)
#             versicle_indexes = [i for i,x in enumerate(testo) if x in SUP_DIGITS]
#             versicle_idx = versicle_indexes[0] if len(versicle_indexes) > 0 else len(testo)
#             min_idx = min(next_book_idx, chapter_idx, versicle_idx)
#             versicle = testo[:min_idx]

#             if min_idx == next_book_idx:
#                 versicles.append(versicle)
#                 chapters.append(versicles)
#                 versicles = []
#                 PARSED_AT[title] = chapters
#                 break

#             if min_idx == chapter_idx:
#                 testo = testo[chapter_idx:]
#                 ch_str = ''.join(takewhile(lambda x: x.isdecimal(), testo))
#                 testo = testo[len(ch_str):]
#                 print(f" {ch_str}", end="", flush=True)
#                 if int(ch_str) != 1:
#                     versicles.append(versicle)
#                     chapters.append(versicles)
#                     versicles = []
#             elif min_idx == versicle_idx:
#                 testo = testo[versicle_idx:]
#                 vs_str = ''.join(map(lambda x: SUP_DIGITS_MAP[x], takewhile(lambda x: x in SUP_DIGITS, testo)))
#                 testo = testo[len(vs_str):]
#                 if int(vs_str) != 1:
#                     versicles.append(versicle)

#     with open(PARSED_FILE, 'w') as f:
#         f.write('PARSED_AT = ')
#         import pprint
#         pprint.pprint(PARSED_AT, f)

def load_nt():
    global PARSED_NT
    MODULE_NAME = 'parsed_nt'
    PARSED_FILE = DATA_PATH / f'{MODULE_NAME}.py'
    if os.path.exists(PARSED_FILE):
        try:
            parsed_nt_module = __import__(MODULE_NAME, globals(), locals(), ['PARSED_NT'], 0)
            PARSED_NT = parsed_nt_module.PARSED_NT
            return
        except:
            pass

    print("PARSING NT")
    BOOKS = {'Atti degli Apostoli': 'At',
 'Lettera ai Romani ': 'Rm',
 'Prima lettera ai Corinzi ': '1Cor',
 'Seconda lettera ai Corinzi ': '2Cor',
 'Lettera ai Gàlati ': 'Gal',
 'Lettera agli Efesini ': 'Ef',
 'Lettera ai Filippesi ': 'Fil',
 'Lettera ai Colossesi ': 'Col',
 'Prima lettera ai Tessalonicesi ': '1Ts',
 'Seconda lettera ai Tessalonicesi': '2Ts',
 'Prima lettera a Timòteo ': '1Tm',
 'Seconda lettera a Timòteo ': '2Tm',
 'Lettera a Tito ': 'Tt',
 'Lettera a Filèmone ': 'Fm',
 'Lettera agli Ebrei ': 'Eb',
 'Lettera di Giacomo ': 'Gc',
 'Prima lettera di Pietro ': '1Pt',
 'Seconda lettera di Pietro ': '2Pt',
 'Prima lettera di Giovanni ': '1Gv',
 'Seconda lettera di Giovanni ': '2Gv',
 'Terza lettera di Giovanni ': '3Gv',
 'Lettera di Giuda ': 'Gd',
 'Libro dell’Apocalisse': 'Ap'
    }
    SUP_DIGITS = '⁰¹²³⁴⁵⁶⁷⁸⁹'
    SUP_DIGITS_MAP = {d:str(v) for v,d in enumerate(SUP_DIGITS)}

    testo = ''
    with open(DATA_PATH / 'nuovo_testamento.txt') as f:
        testo = f.read()

    for book_idx, book in enumerate(BOOKS):
        assert book in testo
        if i != 0:
            to_find_book = '\n'+book
        else:
            to_find_book = book
        testo = testo[testo.find(to_find_book)+len(to_find_book)+1:]
        title = BOOKS[book]
        print(title)
        chapters = []
        versicles = []
        while True:
            next_book_idx = testo.find('\n'+list(BOOKS.keys())[book_idx+1] if book_idx+1 < len(BOOKS) else 'ashfbshkasjkadbajs1214312aaskjfbahdsfsda')
            if next_book_idx == -1:
                next_book_idx = len(testo)

            chapters_indexes = [i for i,x in enumerate(testo) if x.isdecimal()]
            chapter_idx = chapters_indexes[0] if len(chapters_indexes) > 0 else len(testo)
            versicle_indexes = [i for i,x in enumerate(testo) if x in SUP_DIGITS]
            versicle_idx = versicle_indexes[0] if len(versicle_indexes) > 0 else len(testo)
            min_idx = min(next_book_idx, chapter_idx, versicle_idx)
            versicle = testo[:min_idx]

            if min_idx == next_book_idx:
                versicles.append(versicle)
                chapters.append(versicles)
                versicles = []
                PARSED_NT[title] = chapters
                break

            if min_idx == chapter_idx:
                testo = testo[chapter_idx:]
                ch_str = ''.join(takewhile(lambda x: x.isdecimal(), testo))
                testo = testo[len(ch_str):]
                if int(ch_str) != 1:
                    versicles.append(versicle)
                    chapters.append(versicles)
                    versicles = []
            elif min_idx == versicle_idx:
                testo = testo[versicle_idx:]
                vs_str = ''.join(map(lambda x: SUP_DIGITS_MAP[x], takewhile(lambda x: x in SUP_DIGITS, testo)))
                testo = testo[len(vs_str):]
                if int(vs_str) != 1:
                    versicles.append(versicle)

    with open(PARSED_FILE, 'w') as f:
        f.write('PARSED_NT = ')
        import pprint
        pprint.pprint(PARSED_NT, f)

def load_gospels():
    global PARSED_GOSPELS
    MODULE_NAME = 'parsed_gospels'
    PARSED_FILE = DATA_PATH / f'{MODULE_NAME}.py'
    if os.path.exists(PARSED_FILE):
        try:
            parsed_gospels_module = __import__(MODULE_NAME, globals(), locals(), ['PARSED_GOSPELS'], 0)
            PARSED_GOSPELS = parsed_gospels_module.PARSED_GOSPELS
            return
        except:
            pass
    
    print("PARSING GOSPELS")
    EVANGELIST_BOOKS = {
        'Matteo': 'Mt',
        'Marco': 'Mc',
        'Luca': 'Lc',
        'Giovanni': 'Gv',
    }
    SUP_DIGITS = '⁰¹²³⁴⁵⁶⁷⁸⁹'
    SUP_DIGITS_MAP = {d:str(v) for v,d in enumerate(SUP_DIGITS)}

    vangeli = ''
    with open(DATA_PATH / 'vangeli.txt') as f:
        vangeli = f.read()

    evangelista = ''
    for iteration in range(4):
        assert 'Vangelo secondo ' in vangeli
        vangeli = vangeli[vangeli.find('Vangelo secondo '):]
        _, _, vangeli = vangeli.split(' ', 2)
        evangelista, vangeli = vangeli.split('\n', 1)

        evangelista = EVANGELIST_BOOKS[evangelista]
        chapters = []
        versicles = []
        while True:
            evgst_idx = vangeli.find('Vangelo secondo ')
            if evgst_idx == -1:
                evgst_idx = len(vangeli)

            chapters_indexes = [i for i,x in enumerate(vangeli) if x.isdecimal()]
            chapter_idx = chapters_indexes[0] if len(chapters_indexes) > 0 else len(vangeli)
            versicle_indexes = [i for i,x in enumerate(vangeli) if x in SUP_DIGITS]
            versicle_idx = versicle_indexes[0] if len(versicle_indexes) > 0 else len(vangeli)
            min_idx = min(evgst_idx, chapter_idx, versicle_idx)
            versicle = vangeli[:min_idx]

            if min_idx == evgst_idx:
                versicles.append(versicle)
                chapters.append(versicles)
                versicles = []
                PARSED_GOSPELS[evangelista] = chapters
                break

            if min_idx == chapter_idx:
                vangeli = vangeli[chapter_idx:]
                ch_str = ''.join(takewhile(lambda x: x.isdecimal(), vangeli))
                vangeli = vangeli[len(ch_str):]
                if int(ch_str) != 1:
                    versicles.append(versicle)
                    chapters.append(versicles)
                    versicles = []
            elif min_idx == versicle_idx:
                vangeli = vangeli[versicle_idx:]
                vs_str = ''.join(map(lambda x: SUP_DIGITS_MAP[x], takewhile(lambda x: x in SUP_DIGITS, vangeli)))
                vangeli = vangeli[len(vs_str):]
                if int(vs_str) != 1:
                    versicles.append(versicle)

    with open(PARSED_FILE, 'w') as f:
        f.write('PARSED_GOSPELS = ')
        import pprint
        pprint.pprint(PARSED_GOSPELS, f)

def get_book_text(ref: str) -> str:
    FILL_BEFORE = 1
    FILL_AFTER = 2
    
    global PARSED_GOSPELS
    global PARSED_NT
    global PARSED_AT
    global PARSED_BOOKS
    global AVERAGE_VERSICLE_LENGTH
    
    if len(PARSED_GOSPELS) == 0:
        load_gospels()
        PARSED_BOOKS = PARSED_GOSPELS | PARSED_NT | PARSED_AT | PARSED_PS
        AVERAGE_VERSICLE_LENGTH = mean(len(versicle) for book in PARSED_BOOKS.values() for chapter in book for versicle in chapter)
        # print(AVERAGE_VERSICLE_LENGTH)
    if len(PARSED_NT) == 0:
        load_nt()
        PARSED_BOOKS = PARSED_GOSPELS | PARSED_NT | PARSED_AT | PARSED_PS
        AVERAGE_VERSICLE_LENGTH = mean(len(versicle) for book in PARSED_BOOKS.values() for chapter in book for versicle in chapter)
    if len(PARSED_PS) == 0:
        load_ps()
        PARSED_BOOKS = PARSED_GOSPELS | PARSED_NT | PARSED_AT | PARSED_PS
        AVERAGE_VERSICLE_LENGTH = mean(len(versicle) for book in PARSED_BOOKS.values() for chapter in book for versicle in chapter)
    if len(PARSED_AT) == 0:
        load_at()
        PARSED_BOOKS = PARSED_GOSPELS | PARSED_NT | PARSED_AT | PARSED_PS
        AVERAGE_VERSICLE_LENGTH = mean(len(versicle) for book in PARSED_BOOKS.values() for chapter in book for versicle in chapter)
    # print(AVERAGE_VERSICLE_LENGTH)
        
    
    assert len(set(PARSED_GOSPELS.keys()).intersection(PARSED_NT.keys())) == 0
    
    ref = re.sub(r"\(.*?\);*", "", ref)
    book = ''
    versicles = []
    for part in filter(lambda x: len(x) > 0, re.split(r"[;\n\r]", ref)):
        part = part.strip()
        if any(map(lambda c: c.isalpha(), part)):
            prev_part = part
            temp_book_number = ''
            if part[0].isdigit():
                temp_book_number = ''.join(takewhile(lambda c: c.isdigit() or c.isspace(), part))
                part = part[len(temp_book_number):]
            temp_book_name = temp_book_number + ''.join(takewhile(lambda c: c.isalpha(), part))
            
            part = part[len(temp_book_name):].strip()
            
            if any(map(lambda c: c.isalpha(), temp_book_name)):
                book = temp_book_name
            else:
                part = prev_part

        if len(part) == 0:
            versicles.append((book, -1, -1, None))
            continue
        
        chapter = 1
        if len(PARSED_BOOKS[book]) != 1:
            chapter_str = ''.join(takewhile(lambda c: c.isdecimal(), part))
            chapter = int(chapter_str)
            part = part[len(chapter_str):].strip()

            if len(part) == 0 or part[0] != ',':
                versicles.append((book, chapter-1, -1, None))
                continue
        
        if part[0] == ',':
            part = part[1:].strip() # ','
        else:
            part = part.strip()
        
        if ',' not in part:
            for range_ in part.split('.'):
                endpoints = range_.split('-')
                assert 0 < len(endpoints) <= 2
                if len(endpoints) == 1:
                    v = int(''.join(takewhile(lambda x: x.isdecimal(), endpoints[0].strip())))
                    versicles.append((book, chapter-1, v-1, None))
                elif len(endpoints) == 2:
                    [start, end] = endpoints
                    start = int(''.join(takewhile(lambda x: x.isdecimal(), start.strip())))
                    end = int(''.join(takewhile(lambda x: x.isdecimal(), end.strip())))
                    for v in range(start, end+1):
                        versicles.append((book, chapter-1, v-1, None))
        else:
            chapter_start = chapter
            v_str = ''.join(takewhile(lambda x: x.isdecimal(), part))
            versicle_start = int(v_str)
            part = part[len(v_str):].strip()
            
            assert part[0] == '-'
            part = part[1:].strip() # '-'
            
            chapter_str = ''.join(takewhile(lambda c: c.isdecimal(), part))
            chapter_end = int(chapter_str)
            part = part[len(chapter_str):].strip()
            
            assert part[0] == ','
            part = part[1:].strip() # ','
            
            v_str = ''.join(takewhile(lambda x: x.isdecimal(), part))
            versicle_end = int(v_str)
            part = part[len(v_str):].strip()
            
            versicles.append((book, chapter_start-1, versicle_start-1, FILL_AFTER))
            for c in range(chapter_start+1, chapter_end):
                versicles.append((book, c, -1, None))
            versicles.append((book, chapter_end-1, versicle_end-1, FILL_BEFORE))
            
            assert all(map(lambda x: not x.isdecimal(), part))

        versicles.append(('',-1,-1, None))
    
    text = ''
    for (book, ch, v, fill) in versicles:
        if len(book) == 0:
            text += '\n\n'
            continue
        assert book in PARSED_BOOKS, book
        assert ch < len(PARSED_BOOKS[book])
        assert v < len(PARSED_BOOKS[book][ch])
        if fill is None:
            if ch == -1:
                assert v == -1
                text += ''.join(''.join(c) for c in PARSED_BOOKS[book])
            elif v == -1:
                text += ''.join(PARSED_BOOKS[book][ch])
            else:
                text += PARSED_BOOKS[book][ch][v]
        else:
            assert fill in [FILL_BEFORE, FILL_AFTER]
            if fill == FILL_BEFORE:
                for v_ in range(v+1):
                    text += PARSED_BOOKS[book][ch][v_]
            elif fill == FILL_AFTER:
                 for v_ in range(v, len(PARSED_BOOKS[book][ch])):
                    text += PARSED_BOOKS[book][ch][v_]
            else:
                assert False, "Unreacheable"
    
    text = re.sub(r"\n{3,}", "\n\n", text)
    
    return text


versetti_per_capitolo_at = [
    31, 25, 24, 26, 32, 22, 24, 22, 29, 32, 32, 20, 18, 24, 21, 16, 27, 33, 38, 18, 34, 24, 20, 67, 34, 35, 46, 22, 35, 43, 54, 33, 20, 31, 29, 43, 36, 30, 23, 23, 57, 38, 34, 34, 28, 34, 31, 22, 33, 26, # Gen
    22, 25, 22, 31, 23, 30, 29, 28, 35, 29, 10, 51, 22, 31, 27, 36, 16, 27, 25, 26, 37, 30, 33, 18, 40, 38, 21, 43, 46, 38, 18, 35, 23, 35, 35, 38, 29, 31, 43, 38, # Es
    17, 16, 17, 35, 26, 23, 38, 36, 24, 20, 46, 8, 59, 57, 33, 34, 16, 30, 37, 27, 24, 33, 44, 23, 55, 46, 34, # Lv
    54, 34, 51, 49, 31, 27, 89, 26, 23, 36, 35, 16, 33, 45, 41, 35, 28, 32, 22, 29, 35, 41, 30, 25, 18, 65, 23, 31, 39, 17, 54, 42, 56, 29, 34, 13, # Nm
    46, 37, 29, 49, 33, 25, 26, 20, 29, 22, 32, 31, 19, 29, 23, 21, 20, 22, 21, 20, 23, 29, 26, 22, 19, 19, 26, 69, 28, 20, 30, 52, 29, 12, # Dt
    18, 24, 17, 24, 15, 27, 26, 35, 27, 43, 23, 24, 33, 15, 63, 10, 18, 28, 51, 9, 45, 34, 16, 33, # Gs
    36, 23, 31, 24, 31, 40, 25, 35, 56, 18, 40, 15, 25, 20, 20, 31, 13, 31, 30, 48, 25, # Gdc
    22, 23, 18, 22, # Rt
    28, 36, 21, 22, 12, 21, 17, 22, 27, 27, 15, 25, 23, 52, 35, 23, 58, 30, 24, 42, 16, 23, 28, 23, 44, 25, 12, 25, 11, 31, 13, # 1Sam
    27, 32, 39, 12, 25, 23, 29, 18, 13, 19, 27, 31, 39, 33, 37, 23, 29, 32, 44, 26, 22, 51, 39, 25, # 2Sam
    53, 46, 28, 20, 32, 38, 51, 66, 28, 29, 43, 33, 34, 31, 34, 34, 24, 46, 21, 43, 29, 54, # 1Re
    18, 25, 27, 44, 27, 33, 20, 29, 37, 36, 20, 22, 25, 29, 38, 20, 41, 37, 37, 21, 26, 20, 37, 20, 30, # 2Re
    54, 55, 24, 43, 41, 66, 40, 40, 44, 14, 47, 41, 14, 17, 29, 43, 27, 17, 19, 8, 30, 19, 32, 31, 31, 32, 34, 21, 30, # 1Cr
    18, 17, 17, 22, 14, 42, 22, 18, 31, 19, 23, 16, 23, 14, 19, 14, 19, 34, 11, 37, 20, 12, 21, 27, 28, 23, 9, 27, 36, 27, 21, 33, 25, 33, 27, 23, # 2Cr
    11, 70, 13, 24, 17, 22, 28, 36, 15, 44, # Esd
    11, 20, 38, 17, 19, 19, 72, 18, 37, 40, 36, 47, 31, # Ne
    22, 14, 17, 21, 23, 19, 17, 21, 6, 14, 19, 22, 18, 15, # Tb
    16, 28, 10, 15, 24, 21, 32, 36, 14, 23, 23, 20, 20, 19, 14, 25, # Gdt
    22 * 2 + 17, 23 * 2, 15 * 2 + 7, 17 * 2 + 1 + 24, 14 * 2 + 6 + 2, 14 * 2, 10 * 2, 17 * 2 + 21, 32 * 2 + 1, 3 * 2 + 11, # Est
    64, 70, 60, 61, 68, 63, 50, 32, 73, 89, 74, 53, 53, 49, 41, 24, # 1 Mac
    36, 32, 40, 50, 27, 31, 42, 36, 29, 38, 38, 45, 26, 46, 39, # 2 Mac
    22, 13, 26, 21, 27, 30, 21, 22, 35, 22, 20, 25, 28, 22, 35, 22, 16, 21, 29, 29, 34, 30, 17, 25, 6, 14, 23, 28, 25, 31, 40, 22, 33, 37, 16, 33, 24, 41, 30, 32, 26, 17, # Gb
    # 6, 12, 9, 9, 13, 11, 18, 10, 21, 18, 7, 9, 6, 7, 5, 11, 15, 51, 15, 10, 14, 32, 6, 10, 22, 12, 14, 9, 11, 13, 25, 11, 22, 23, 28, 13, 40, 23, 14, 18, 14, 12, 5, 27, 18, 12, 10, 15, 21, 23, 21, 11, 7, 9, 24, 14, 12, 12, 18, 14, 9, 13, 12, 11, 14, 20, 8, 36, 37, 6, 24, 20, 28, 23, 11, 13, 21, 72, 13, 20, 17, 8, 19, 13, 14, 17, 7, 19, 53, 17, 16, 16, 5, 23, 11, 13, 12, 9, 9, 5, 8, 29, 22, 35, 45, 48, 43, 14, 31, 7, 10, 10, 9, 8, 18, 19, 2, 29, 176, 7, 8, 9, 4, 8, 5, 6, 5, 6, 8, 8, 3, 18, 3, 3, 21, 26, 9, 8, 24, 14, 10, 8, 12, 15, 21, 10, 20, 14, 9, 6, # Sal
    33, 22, 35, 27, 23, 35, 27, 36, 18, 32, 31, 28, 25, 35, 33, 33, 28, 24, 29, 30, 31, 29, 35, 34, 28, 28, 27, 28, 27, 33, 31, # Pr
    18, 26, 22, 17, 19, 12, 29, 17, 18, 20, 10, 14, # Ct
    17, 17, 11, 16, 16, 12, 14, 14, 16, 24, 19, 20, 23, 25, 30, 21, 18, 21, 26, 27, 19, 31, 29, 29, 20, 25, 22, # Sap
    30, 18, 31, 31, 15, 37, 36, 19, 18, 31, 34, 18, 26, 27, 20, 30, 32, 33, 30, 32, 28, 27, 28, 34, 26, 29, 30, 26, 28, 25, 31, 24, 33, 31, 26, 28, 31, 34, 35, 30, 22, 25, 33, 23, 26, 20, 25, 25, 16, 29, 30,  # Sir
    31, 22, 26, 6, 30, 13, 25, 23, 20, 34, 16, 6, 22, 32, 9, 14, 14, 7, 25, 6, 17, 25, 18, 23, 12, 21, 13, 29, 24, 33, 9, 20, 24, 17, 10, 22, 38, 22, 8, 31, 29, 25, 28, 28, 25, 13, 15, 22, 26, 11, 23, 15, 12, 17, 13, 12, 21, 14, 21, 22, 11, 12, 19, 11, 25, 24, # Is
    19, 37, 25, 31, 31, 30, 34, 23, 25, 25, 23, 17, 27, 22, 21, 21, 27, 23, 15, 18, 14, 30, 40, 10, 38, 24, 22, 17, 32, 24, 40, 44, 26, 22, 19, 32, 21, 28, 18, 16, 18, 22, 13, 30, 5, 28, 7, 47, 39, 46, 64, 34, # Ger
    22, 22, 66, 22, 22, # Lam
    22, 35, 38, 37, 9, 72, # Bar
    28, 10, 27, 17, 17, 14, 27, 18, 11, 22, 25, 28, 23, 23, 8, 63, 24, 32, 14, 44, 37, 31, 49, 27, 17, 21, 36, 26, 21, 26, 18, 32, 33, 31, 15, 38, 28, 23, 29, 49, 26, 20, 27, 31, 25, 24, 23, 35, # Ez
    21, 49, 100, 34, 30, 29, 28, 27, 27, 21, 45, 13, 64, 42, # Dn
    9, 25, 5, 19, 15, 11, 16, 14, 17, 15, 11, 15, 15, 10, # Os
    20, 27, 5, 21, # Gl
    15, 16, 15, 13, 27, 14, 17, 14, 15, # Am
    21, # Abd
    16, 11, 10, 11, # Gn
    16, 13, 12, 14, 14, 16, 20, # Mi
    14, 14, 19, # Na
    17, 20, 19, # Ab
    18, 15, 20, # Sof
    15, 23, # Ag
    17, 16, 10, 14, 11, 15, 14, 23, 17, 12, 17, 14, 9, 21,
    14, 17, 24,
]

versetti_per_capitolo_nt_mutilato = [
    26, 47, 26, 37, 42, 15, 60, 40, 43, 48, 30, 25, 52, 28, 41, 40, 34, 28, 40, 38, 40, 30, 35, 27, 27, 32, 44, 31,
    32, 29, 31, 25, 21, 23, 25, 39, 33, 21, 36, 21, 14, 23, 33, 27,
    31, 16, 23, 21, 13, 20, 40, 13, 27, 33, 34, 31, 13, 40, 58, 24,
    24, 17, 18, 18, 21, 18, 16, 24, 15, 18, 33, 21, 13,
    24, 21, 29, 31, 26, 18,
    23, 22, 21, 32, 33, 24,
    30, 30, 21, 23,
    29, 23, 25, 18,
    10, 20, 13, 18, 28,
    12, 17, 18,
    20, 15, 16, 16, 25, 21,
    18, 26, 17, 22,
    16, 15, 15,
    25,
    14, 18, 19, 16, 14, 20, 28, 13, 28, 39, 40, 29, 25,
    27, 26, 18, 4, 20,
    25, 25, 22, 19, 14,
    21, 22, 18,
    10, 29, 24, 21, 21,
    13,
    15,
    25,
    20, 29, 22, 11, 14, 17, 17, 13, 21, 11, 19, 18, 18, 20, 8, 21, 18, 24, 21, 15, 27, 21
]

indice_dei_libri = [
    ("Gen", 50),
    ("Es", 40),
    ("Lv", 27),
    ("Nm", 36),
    ("Dt", 34),
    ("Gs", 24),
    ("Gdc", 21),
    ("Rt", 4),
    ("1 Sam", 31),
    ("2 Sam", 24),
    ("1 Re", 22),
    ("2 Re", 25),
    ("1 Cr", 29),
    ("2 Cr", 36),
    ("Esd", 10),
    ("Ne", 13),
    ("Tb", 14),
    ("Gdt", 16),
    ("Est", 10),
    ("1 Mac", 16),
    ("2 Mac", 15),
    ("Gb", 42),
    # ("Sal", 150),
    ("Pr", 31),
    ("Qo", 12),
    ("Ct", 8),
    ("Sap", 19),
    ("Sir", 51),
    ("Is", 66),
    ("Ger", 52),
    ("Lam", 5),
    ("Bar", 6),
    ("Ez", 48),
    ("Dn", 14),
    ("Os", 14),
    ("Gl", 4),
    ("Am", 9),
    ("Abd", 1),
    ("Gn", 4),
    ("Mi", 7),
    ("Na", 3),
    ("Ab", 3),
    ("Sof", 3),
    ("Ag", 2),
    ("Zc", 14),
    ("Ml", 3)
]

nt_indice = [
    ("At", 28),
    ("Rm", 16),
    ("1Cor", 16),
    ("2 Cor", 13),
    ("Gal", 6),
    ("Ef", 6),
    ("Fil", 4),
    ("Col", 4),
    ("1 Ts", 5),
    ("2 Ts", 3),
    ("1 Tm", 6),
    ("2 Tm", 4),
    ("Tt", 3),
    ("Fm", 1),
    ("Eb", 13),
    ("Gc", 5),
    ("1 Pt", 5),
    ("2 Pt", 3),
    ("1 Gv", 5),
    ("2 Gv", 1),
    ("3 Gv", 1),
    ("Gd", 1),
    ("Ap", 22),
]

psalms = [("1", 6), ("2", 12), ("3", 9), ("4", 9), ("5", 13), ("6", 11), ("7", 18), ("8", 10), ("9", 21), ("10", 18), ("11", 7), ("12", 9), ("13", 6), ("14", 7), ("15", 5), ("16", 11), ("17", 15), ("18", 51), ("19", 15), ("20", 10), ("21", 14), ("22", 32), ("23", 6), ("24", 10), ("25", 22), ("26", 12), ("27", 14), ("28", 9), ("29", 11), ("30", 13), ("31", 25), ("32", 11), ("33", 22), ("34", 23), ("35", 28), ("36", 13), ("37", 40), ("38", 23), ("39", 14), ("40", 18), ("41", 14), ("42", 12), ("43", 5), ("44", 27), ("45", 18), ("46", 12), ("47", 10), ("48", 15), ("49", 21), ("50", 23), ("51", 21), ("52", 11), ("53", 7), ("54", 9), ("55", 24), ("56", 14), ("57", 12), ("58", 12), ("59", 18), ("60", 14), ("61", 9), ("62", 13), ("63", 12), ("64", 11), ("65", 14), ("66", 20), ("67", 8), ("68", 36), ("69", 37), ("70", 6), ("71", 24), ("72", 20), ("73", 28), ("74", 23), ("75", 11), ("76", 13), ("77", 21), ("78", 72), ("79", 13), ("80", 20), ("81", 17), ("82", 8), ("83", 19), ("84", 13), ("85", 14), ("86", 17), ("87", 7), ("88", 19), ("89", 53), ("90", 17), ("91", 16), ("92", 16), ("93", 5), ("94", 23), ("95", 11), ("96", 13), ("97", 12), ("98", 9), ("99", 9), ("100", 5), ("101", 8), ("102", 29), ("103", 22), ("104", 35), ("105", 45), ("106", 48), ("107", 43), ("108", 14), ("109", 31), ("110", 7), ("111", 10), ("112", 10), ("113", 9), ("114", 8), ("115", 18), ("116", 19), ("117", 2), ("118", 29), ("119 Alef", 8), ("119 Bet", 8), ("119 Ghimel", 8), ("119 Dalet", 8), ("119 He", 8), ("119 Vau", 8), ("119 Zain", 8), ("119 Het", 8), ("119 Tet", 8), ("119 Iod", 8), ("119 Caf", 8), ("119 Lamed", 8), ("119 Mem", 8), ("119 Nun", 8), ("119 Samec", 8), ("119 Ain", 8), ("119 Pe", 8), ("119 Sade", 8), ("119 Kof", 8), ("119 Res", 8), ("119 Sin", 8), ("119 Tau", 8), ("120", 7), ("121", 8), ("122", 9), ("123", 4), ("124", 8), ("125", 5), ("126", 6), ("127", 5), ("128", 6), ("129", 8), ("130", 8), ("131", 3), ("132", 18), ("133", 3), ("134", 3), ("135", 21), ("136", 26), ("137", 9), ("138", 8), ("139", 24), ("140", 14), ("141", 10), ("142", 8), ("143", 12), ("144", 15), ("145", 21), ("146", 10), ("147", 20), ("148", 14), ("149", 9), ("150", 6)]


# def vers_length(ref: str) -> float:
#     d = 1
#     try:
#         d = len(get_book_text(ref))/AVERAGE_VERSICLE_LENGTH
#     except KeyboardInterrupt:
#         exit(1)
#     except:
#         # print("PASSAGE LEN ERROR, fallback to naive length")
#         if re.match(r"\w+\s(\d+),\s(\d+)[abcd]*$", ref) == None:
#             groups = re.match(r"\w+\s(\d+),\s(\d+)[abcd]*-(\d+)[abcd]*$", ref).groups()
#             d = int(groups[2]) - int(groups[1]) + 1
#     return d

def vers_length(ref: str) -> float:
    try:
        return len(get_book_text(ref)) / AVERAGE_VERSICLE_LENGTH
    except KeyboardInterrupt:
        raise
    except Exception:
        pass  # Fall back to parsing the reference

    # Single verse, e.g. "Gen 1, 5" or "Gen 1, 5a"
    if re.fullmatch(r"(.+?)\s(\d+),\s(\d+)[abcd]*", ref):
        return 1.0

    # Verse range, e.g. "Gen 1, 5-7" or "Gen 1, 5a-7b"
    m = re.fullmatch(r"(.+?)\s(\d+),\s(\d+)[abcd]*-(\d+)[abcd]*", ref)
    if m:
        start, end = int(m.group(3)), int(m.group(4))
        return float(end - start + 1)

    raise ValueError(f"Unrecognised passage reference: {ref!r}")

def calculate_lengths(refs: list[str]) -> list[tuple[str, float]]:
    out = []
    for ref in refs:
        out.append((ref, vers_length(ref)))
    return out

load_ps()
wip_psalms_pericopes = []
for psidx, psalm in enumerate(PARSED_PS["Sal"]):
    last_versicle = 0
    for i, versicle in enumerate(psalm):
        # if any(map(lambda x: x in versicle, ["Salmo.", "Maskil", "Di Davide", "Di Salomone", "Cantico.", "delle salite.", "Eman", "Etan", "Ezraita"])):
        #     last_versicle = i+1
        #     continue
        if versicle.strip().endswith(".") or versicle.strip().endswith("!") or versicle.strip().endswith("?"):
            if last_versicle != i:
                wip_psalms_pericopes.append(f"Sal {psidx + 1}, {last_versicle+1}-{i+1}")
            else:
                wip_psalms_pericopes.append(f"Sal {psidx + 1}, {i+1}")
            last_versicle = i+1
    assert last_versicle == len(psalm)
    # if last_versicle != len(psalm):
    #     psalms_pericopes.append(f"Sal {psidx + 1}, {last_versicle+1}-{len(psalm)}")
    # else:
    #     psalms_pericopes.append(f"Sal {psidx + 1}, {len(psalm)}")
psalms_pericopes = calculate_lengths(wip_psalms_pericopes)

SCHEME_B_PSALMS = {
    # Invitatory, 2nd Nocturn, Lauds
    'morning': [
        81, 45, 9, 10, 72, 93, 3, 30, 147,          # Sunday
        29, 94, 105, 112, 100, 63, 101, 135,        # Monday
        67, 74, 73, 77, 98, 90, 65, 117,            # Tuesday
        46, 19, 58, 49, 82, 97, 36, 57, 108, 149,   # Wednesday
        24, 50, 68, 83, 47, 76, 5, 148,             # Thursday
        8, 60, 106, 79, 96, 143, 64, 146,           # Friday
        95, 137, 89, 80, 99, 51, 92, 150,           # Saturday
    ],
    # Terce, Sext, None
    'day': [
        119, 118, 136,         # Sunday (119 is Terce all week)
        25, 120, 121, 122,     # Monday
        42, 43, 123, 124, 125, # Tuesday
        44, 126, 127, 128,     # Wednesday
        55, 129, 130, 131,     # Thursday
        22, 11, 12, 13,        # Friday
        35, 52, 14, 53, 54,    # Saturday
    ],
    # Vespers, Compline, 1st Nocturn
    'evening': [
        110, 18, 2, 113, 114, 115, 116, 4, 91, 134,        # Sunday
        1, 104, 71, 33, 61, 28, 48, 34,                    # Monday
        6, 107, 7, 75, 140, 26, 145, 139,                  # Tuesday
        78, 132, 103, 86, 85, 87, 32, 62, 133,             # Wednesday
        39, 37, 41, 111, 23, 84, 40, 70, 102,              # Thursday
        88, 69, 38, 144, 141, 142, 27, 31,                 # Friday
        59, 109, 56, 66, 20, 21, 138, 15, 17, 16,          # Saturday
    ],
}

for k in SCHEME_B_PSALMS:
    SCHEME_B_PSALMS[k] = list(set(sorted(SCHEME_B_PSALMS[k])))

morning_psalms_pericopes = [
    pericope
    for psalm_number in SCHEME_B_PSALMS["morning"]
    for pericope in psalms_pericopes
    if pericope[0].startswith(f"Sal {psalm_number},")
]

day_psalms_pericopes = [
    pericope
    for psalm_number in SCHEME_B_PSALMS["day"]
    for pericope in psalms_pericopes
    if pericope[0].startswith(f"Sal {psalm_number},")
]

evening_psalms_pericopes = [
    pericope
    for psalm_number in SCHEME_B_PSALMS["evening"]
    for pericope in psalms_pericopes
    if pericope[0].startswith(f"Sal {psalm_number},")
]

assert len(morning_psalms_pericopes) + len(day_psalms_pericopes) + len(evening_psalms_pericopes) == len(psalms_pericopes), f"{len(morning_psalms_pericopes) + len(day_psalms_pericopes) + len(evening_psalms_pericopes)} != {len(psalms_pericopes)}"

matthew_pericopes = calculate_lengths([
    "Mt 1, 1-17",
    "Mt 1, 18-25",
    "Mt 2, 1-12",
    "Mt 2, 13-18",
    "Mt 2, 19-23",
    "Mt 3, 1-12",
    "Mt 3, 13-17",
    "Mt 4, 1-11",
    "Mt 4, 12-17",
    "Mt 4, 18-22",
    "Mt 4, 23-25",
    "Mt 5, 1-12",
    "Mt 5, 13-16",
    "Mt 5, 17-19",
    "Mt 5, 20-26",
    "Mt 5, 27-32",
    "Mt 5, 33-41",
    "Mt 5, 42-48",
    "Mt 6, 1-4",
    "Mt 6, 5-6",
    "Mt 6, 7-15",
    "Mt 6, 16-18",
    "Mt 6, 19-21",
    "Mt 6, 22-23",
    "Mt 6, 24",
    "Mt 6, 25-34",
    "Mt 7, 1-5",
    "Mt 7, 6",
    "Mt 7, 7-11",
    "Mt 7, 12",
    "Mt 7, 13-14",
    "Mt 7, 15-20",
    "Mt 7, 21-23",
    "Mt 7, 24-27",
    "Mt 7, 28-29",
    "Mt 8, 1-4",
    "Mt 8, 5-13",
    "Mt 8, 14-15",
    "Mt 8, 16-17",
    "Mt 8, 18-22",
    "Mt 8, 23-27",
    "Mt 8, 28-33",
    "Mt 9, 1-8",
    "Mt 9, 9",
    "Mt 9, 10-13",
    "Mt 9, 14-17",
    "Mt 9, 18-26",
    "Mt 9, 27-31",
    "Mt 9, 32-34",
    "Mt 9, 35-38",
    "Mt 10, 1-4",
    "Mt 10, 5-8",
    "Mt 10, 9-16",
    "Mt 10, 17-22",
    "Mt 10, 23-25",
    "Mt 10, 26-31",
    "Mt 10, 32-33",
    "Mt 10, 34-36",
    "Mt 10, 37-39",
    "Mt 10, 40-42",
    "Mt 11, 1",
    "Mt 11, 2-15",
    "Mt 11, 16-19",
    "Mt 11, 20-24",
    "Mt 11, 25-27",
    "Mt 11, 28-30",
    "Mt 12, 1-8",
    "Mt 12, 9-14",
    "Mt 12, 15-21",
    "Mt 12, 22-30",
    "Mt 12, 31-32",
    "Mt 12, 33-37",
    "Mt 12, 38-42",
    "Mt 12, 43-45",
    "Mt 12, 46-50",
    "Mt 13, 1-3a",
    "Mt 13, 3b-9",
    "Mt 13, 10-17",
    "Mt 13, 18-23",
    "Mt 13, 24-30",
    "Mt 13, 31-32",
    "Mt 13, 33",
    "Mt 13, 34-35",
    "Mt 13, 36-43",
    "Mt 13, 44",
    "Mt 13, 45-46",
    "Mt 13, 47-50",
    "Mt 13, 51-52",
    "Mt 13, 53-58",
    "Mt 14, 1-2",
    "Mt 14, 3-12",
    "Mt 14, 13-21",
    "Mt 14, 22-33",
    "Mt 14, 34-36",
    "Mt 15, 1-9",
    "Mt 15, 10-20",
    "Mt 15, 21-28",
    "Mt 15, 29-31",
    "Mt 15, 32-39",
    "Mt 16, 1-4",
    "Mt 16, 5-12",
    "Mt 16, 13-20",
    "Mt 16, 21-23",
    "Mt 16, 23-28",
    "Mt 17, 1-8",
    "Mt 17, 9-13",
    "Mt 17, 14-18",
    "Mt 17, 19-21",
    "Mt 17, 22-23",
    "Mt 17, 24-27",
    "Mt 18, 1-4",
    "Mt 18, 5-11",
    "Mt 18, 12-14",
    "Mt 18, 15-18",
    "Mt 18, 19-20",
    "Mt 18, 21-22",
    "Mt 18, 23-35",
    "Mt 19, 1-2",
    "Mt 19, 3-9",
    "Mt 19, 10-12",
    "Mt 19, 13-15",
    "Mt 19, 16-22",
    "Mt 19, 23-26",
    "Mt 19, 27-30",
    "Mt 20, 1-16",
    "Mt 20, 17-19",
    "Mt 20, 20-23",
    "Mt 20, 24-28",
    "Mt 20, 29-34",
    "Mt 21, 1-11",
    "Mt 21, 12-17",
    "Mt 21, 18-22",
    "Mt 21, 23-27",
    "Mt 21, 28-32",
    "Mt 21, 33-42",
    "Mt 21, 43-46",
    "Mt 22, 1-14",
    "Mt 22, 15-22",
    "Mt 22, 23-33",
    "Mt 22, 34-40",
    "Mt 22, 41-46",
    "Mt 23, 1-12",
    "Mt 23, 13-22",
    "Mt 23, 23-28",
    "Mt 23, 29-32",
    "Mt 23, 33-36",
    "Mt 23, 37-39",
    "Mt 24, 1-3",
    "Mt 24, 4-14",
    "Mt 24, 15-25",
    "Mt 24, 26-28",
    "Mt 24, 29-31",
    "Mt 24, 32-36",
    "Mt 24, 37-44",
    "Mt 24, 45-51",
    "Mt 25, 1-13",
    "Mt 25, 14-30",
    "Mt 25, 31-46",
    "Mt 26, 1-5",
    "Mt 26, 6-13",
    "Mt 26, 14-16",
    "Mt 26, 17-19",
    "Mt 26, 20-25",
    "Mt 26, 26-29",
    "Mt 26, 30-35",
    "Mt 26, 36-46",
    "Mt 26, 47-56",
    "Mt 26, 57-68",
    "Mt 26, 69-74",
    "Mt 27, 1-2",
    "Mt 27, 3-10",
    "Mt 27, 11-26",
    "Mt 27, 27-31",
    "Mt 27, 32-38",
    "Mt 27, 39-44",
    "Mt 27, 45-56",
    "Mt 27, 57-61",
    "Mt 27, 62-66",
    "Mt 28, 1-8",
    "Mt 28, 9-10",
    "Mt 28, 11-15",
    "Mt 28, 16-20",
])
mark_pericopes = calculate_lengths([
    "Mc 1, 1-8",
    "Mc 1, 9-11",
    "Mc 1, 12-13",
    "Mc 1, 14-15",
    "Mc 1, 16-20",
    "Mc 1, 21-28",
    "Mc 1, 29-31",
    "Mc 1, 32-34",
    "Mc 1, 35-39",
    "Mc 1, 40-45",
    "Mc 2, 1-12",
    "Mc 2, 13-14",
    "Mc 2, 15-17",
    "Mc 2, 18-22",
    "Mc 2, 23-28",
    "Mc 3, 1-6",
    "Mc 3, 7-12",
    "Mc 3, 13-19",
    "Mc 3, 20-21",
    "Mc 3, 22-30",
    "Mc 3, 31-35",
    "Mc 4, 1-9",
    "Mc 4, 10-12",
    "Mc 4, 13-20",
    "Mc 4, 21-23",
    "Mc 4, 24-25",
    "Mc 4, 26-29",
    "Mc 4, 30-32",
    "Mc 4, 33-34",
    "Mc 4, 35-41",
    "Mc 5, 1-20",
    "Mc 5, 21-43",
    "Mc 6, 1-6",
    "Mc 6, 7-13",
    "Mc 6, 14-16",
    "Mc 6, 17-29",
    "Mc 6, 30-44",
    "Mc 6, 45-52",
    "Mc 6, 53-56",
    "Mc 7, 1-8",
    "Mc 7, 9-13",
    "Mc 7, 14-23",
    "Mc 7, 24-30",
    "Mc 7, 31-37",
    "Mc 8, 1-10",
    "Mc 8, 11-13",
    "Mc 8, 14-21",
    "Mc 8, 22-26",
    "Mc 8, 27-30",
    "Mc 8, 31-33",
    "Mc 8, 34-38",
    "Mc 9, 1",
    "Mc 9, 2-8",
    "Mc 9, 9-13",
    "Mc 9, 14-29",
    "Mc 9, 30-32",
    "Mc 9, 33-37",
    "Mc 9, 38-40",
    "Mc 9, 41",
    "Mc 9, 42-50",
    "Mc 10, 1-12",
    "Mc 10, 13-16",
    "Mc 10, 17-22",
    "Mc 10, 23-27",
    "Mc 10, 28-31",
    "Mc 10, 32-34",
    "Mc 10, 35-40",
    "Mc 10, 41-45",
    "Mc 10, 46-52",
    "Mc 11, 1-11",
    "Mc 11, 12-14",
    "Mc 11, 15-19",
    "Mc 11, 20-26",
    "Mc 11, 27-33",
    "Mc 12, 1-12",
    "Mc 12, 13-17",
    "Mc 12, 18-27",
    "Mc 12, 28-34",
    "Mc 12, 35-37",
    "Mc 12, 38-40",
    "Mc 12, 41-44",
    "Mc 13, 1-4",
    "Mc 13, 5-13",
    "Mc 13, 14-23",
    "Mc 13, 24-27",
    "Mc 13, 28-32",
    "Mc 13, 33-37",
    "Mc 14, 1-2",
    "Mc 14, 3-9",
    "Mc 14, 10-11",
    "Mc 14, 12-16",
    "Mc 14, 17-21",
    "Mc 14, 22-25",
    "Mc 14, 26-31",
    "Mc 14, 32-42",
    "Mc 14, 43-52",
    "Mc 14, 53-65",
    "Mc 14, 66-72",
    "Mc 15, 1-15",
    "Mc 15, 16-20",
    "Mc 15, 21-22",
    "Mc 15, 23-28",
    "Mc 15, 29-32",
    "Mc 15, 33-39",
    "Mc 15, 40-41",
    "Mc 15, 42-47",
    "Mc 16, 1-8",
    "Mc 16, 9-20",
])
luke_pericopes = calculate_lengths([
    "Lc 1, 1-4",
    "Lc 1, 5-25",
    "Lc 1, 26-38",
    "Lc 1, 39-45",
    "Lc 1, 46-56",
    "Lc 1, 57-58",
    "Lc 1, 59-66",
    "Lc 1, 67-79",
    "Lc 1, 80",
    "Lc 2, 1-20",
    "Lc 2, 21",
    "Lc 2, 22-28",
    "Lc 2, 29-32",
    "Lc 2, 33-35",
    "Lc 2, 36-38",
    "Lc 2, 39-40",
    "Lc 2, 41-50",
    "Lc 2, 51-52",
    "Lc 3, 1-18",
    "Lc 3, 19-20",
    "Lc 3, 21-22",
    "Lc 3, 23-38",
    "Lc 4, 1-13",
    "Lc 4, 14-15",
    "Lc 4, 16-21",
    "Lc 4, 22-30",
    "Lc 4, 31-37",
    "Lc 4, 38-39",
    "Lc 4, 40-41",
    "Lc 4, 42-44",
    "Lc 5, 1-11",
    "Lc 5, 12-16",
    "Lc 5, 17-26",
    "Lc 5, 27-28",
    "Lc 5, 28-32",
    "Lc 5, 33-39",
    "Lc 6, 1-5",
    "Lc 6, 6-11",
    "Lc 6, 12-16",
    "Lc 6, 17-19",
    "Lc 6, 20-23",
    "Lc 6, 24-26",
    "Lc 6, 27-35",
    "Lc 6, 36-38",
    "Lc 6, 39-45",
    "Lc 6, 46-49",
    "Lc 7, 1-10",
    "Lc 7, 11-17",
    "Lc 7, 18-23",
    "Lc 7, 24-30",
    "Lc 7, 31-35",
    "Lc 7, 36-50",
    "Lc 8, 1-3",
    "Lc 8, 4-8",
    "Lc 8, 9-10",
    "Lc 8, 11-15",
    "Lc 8, 16-18",
    "Lc 8, 19-21",
    "Lc 8, 22-25",
    "Lc 8, 26-39",
    "Lc 8, 40-56",
    "Lc 9, 1-6",
    "Lc 9, 7-9",
    "Lc 9, 10-17",
    "Lc 9, 18-21",
    "Lc 9, 22",
    "Lc 9, 23-26",
    "Lc 9, 27",
    "Lc 9, 28-36",
    "Lc 9, 37-43",
    "Lc 9, 44-45",
    "Lc 9, 46-48",
    "Lc 9, 49-50",
    "Lc 9, 51-56",
    "Lc 9, 57-62",
    "Lc 10, 1-12",
    "Lc 10, 13-16",
    "Lc 10, 17-20",
    "Lc 10, 21-22",
    "Lc 10, 23-24",
    "Lc 10, 25-28",
    "Lc 10, 29-37",
    "Lc 10, 38-42",
    "Lc 11, 1-4",
    "Lc 11, 5-8",
    "Lc 11, 9-13",
    "Lc 11, 14-22",
    "Lc 11, 23",
    "Lc 11, 24-26",
    "Lc 11, 27-28",
    "Lc 11, 29-32",
    "Lc 11, 33-36",
    "Lc 11, 37-42",
    "Lc 11, 43-46",
    "Lc 11, 47-54",
    "Lc 12, 1-7",
    "Lc 12, 8-12",
    "Lc 12, 13-15",
    "Lc 12, 16-21",
    "Lc 12, 22-32",
    "Lc 12, 33-34",
    "Lc 12, 35-38",
    "Lc 12, 39-48",
    "Lc 12, 49-50",
    "Lc 12, 51-53",
    "Lc 12, 54-59",
    "Lc 13, 1-5",
    "Lc 13, 6-9",
    "Lc 13, 10-17",
    "Lc 13, 18-19",
    "Lc 13, 20-21",
    "Lc 13, 22-30",
    "Lc 13, 31-33",
    "Lc 13, 34-35",
    "Lc 14, 1-6",
    "Lc 14, 7-11",
    "Lc 14, 12-14",
    "Lc 14, 15-24",
    "Lc 14, 25-27",
    "Lc 14, 28-33",
    "Lc 14, 34-35",
    "Lc 15, 1-7",
    "Lc 15, 8-10",
    "Lc 15, 11-32",
    "Lc 16, 1-8",
    "Lc 16, 9-13",
    "Lc 16, 14-15",
    "Lc 16, 16",
    "Lc 16, 17",
    "Lc 16, 18",
    "Lc 16, 19-31",
    "Lc 17, 1-2",
    "Lc 17, 3-4",
    "Lc 17, 5-6",
    "Lc 17, 7-10",
    "Lc 17, 11-19",
    "Lc 17, 20-21",
    "Lc 17, 22-37",
    "Lc 18, 1-8",
    "Lc 18, 9-14",
    "Lc 18, 15-17",
    "Lc 18, 18-23",
    "Lc 18, 24-27",
    "Lc 18, 28-30",
    "Lc 18, 31-34",
    "Lc 18, 35-43",
    "Lc 19, 1-10",
    "Lc 19, 11-27",
    "Lc 19, 28-38",
    "Lc 19, 39-40",
    "Lc 19, 41-44",
    "Lc 19, 45-46",
    "Lc 19, 47-48",
    "Lc 20, 1-8",
    "Lc 20, 9-19",
    "Lc 20, 20-26",
    "Lc 20, 27-40",
    "Lc 20, 41-47",
    "Lc 21, 1-4",
    "Lc 21, 5-7",
    "Lc 21, 8-19",
    "Lc 21, 20-23",
    "Lc 21, 24",
    "Lc 21, 25-28",
    "Lc 21, 29-33",
    "Lc 21, 34-36",
    "Lc 21, 37-38",
    "Lc 22, 1-6",
    "Lc 22, 7-13",
    "Lc 22, 14-18",
    "Lc 22, 19-20",
    "Lc 22, 21-23",
    "Lc 22, 24-27",
    "Lc 22, 28-30",
    "Lc 22, 31-34",
    "Lc 22, 35-38",
    "Lc 22, 39-46",
    "Lc 22, 47-53",
    "Lc 22, 54-62",
    "Lc 22, 63-65",
    "Lc 22, 66-71",
    "Lc 23, 1",
    "Lc 23, 2-7",
    "Lc 23, 8-12",
    "Lc 23, 13-25",
    "Lc 23, 26-32",
    "Lc 23, 33-34",
    "Lc 23, 35-38",
    "Lc 23, 39-43",
    "Lc 23, 44-46",
    "Lc 23, 47-49",
    "Lc 23, 50-56",
    "Lc 24, 1-8",
    "Lc 24, 9-11",
    "Lc 24, 12",
    "Lc 24, 13-35",
    "Lc 24, 36-43",
    "Lc 24, 44-49",
    "Lc 24, 50-53",
])
john_pericopes = calculate_lengths([
    "Gv 1, 1-18",
    "Gv 1, 19-28",
    "Gv 1, 29-34",
    "Gv 1, 35-42",
    "Gv 1, 43-51",
    "Gv 2, 1-12",
    "Gv 2, 13-25",
    "Gv 3, 1-15",
    "Gv 3, 16-21",
    "Gv 3, 22-36",
    "Gv 4, 1-42",
    "Gv 4, 43-45",
    "Gv 4, 46-54",
    "Gv 5, 1-9",
    "Gv 5, 10-18",
    "Gv 5, 19-23",
    "Gv 5, 24-30",
    "Gv 5, 30-47",
    "Gv 6, 1-15",
    "Gv 6, 16-21",
    "Gv 6, 22-40",
    "Gv 6, 41-47",
    "Gv 6, 48-57",
    "Gv 6, 58-66",
    "Gv 6, 67-71",
    "Gv 7, 1-13",
    "Gv 7, 14-24",
    "Gv 7, 25-30",
    "Gv 7, 31-36",
    "Gv 7, 37-39",
    "Gv 7, 40-53",
    "Gv 8, 1-11",
    "Gv 8, 12",
    "Gv 8, 13-20",
    "Gv 8, 21-30",
    "Gv 8, 31-42",
    "Gv 8, 43-51",
    "Gv 8, 52-59",
    "Gv 9, 1-7",
    "Gv 9, 8-12",
    "Gv 9, 13-38",
    "Gv 9, 39-41",
    "Gv 10, 1-8",
    "Gv 10, 9-16",
    "Gv 10, 17-21",
    "Gv 10, 22-27",
    "Gv 10, 28-39",
    "Gv 10, 40-42",
    "Gv 11, 1-44",
    "Gv 11, 45-54",
    "Gv 11, 55-57",
    "Gv 12, 1-11",
    "Gv 12, 12-19",
    "Gv 12, 20-36",
    "Gv 12, 37-50",
    "Gv 13, 1-11",
    "Gv 13, 12-20",
    "Gv 13, 21-32",
    "Gv 13, 33-38",
    "Gv 14, 1-14",
    "Gv 14, 15-21",
    "Gv 14, 22-24",
    "Gv 14, 25-31",
    "Gv 15, 1-8",
    "Gv 15, 9-11",
    "Gv 15, 12-17",
    "Gv 15, 18-25",
    "Gv 15, 26-27",
    "Gv 16, 1-4",
    "Gv 16, 5-11",
    "Gv 16, 12-15",
    "Gv 16, 16-20",
    "Gv 16, 21-23",
    "Gv 16, 24-28",
    "Gv 16, 29-33",
    "Gv 17, 1-11a",
    "Gv 17, 11b-19",
    "Gv 17, 20-26",
    "Gv 18, 1-11",
    "Gv 18, 12-27",
    "Gv 18, 28-40",
    "Gv 19, 1-11",
    "Gv 19, 12-16",
    "Gv 19, 17-22",
    "Gv 19, 23-24",
    "Gv 19, 25-27",
    "Gv 19, 28-30",
    "Gv 19, 30-37",
    "Gv 19, 38-42",
    "Gv 20, 1-10",
    "Gv 20, 11-18",
    "Gv 20, 19-23",
    "Gv 20, 24-29",
    "Gv 20, 30-31",
    "Gv 21, 1-14",
    "Gv 21, 15-23",
    "Gv 21, 24-25",
])
gospels_pericopes = matthew_pericopes + mark_pericopes + luke_pericopes + john_pericopes

nt_pericopes = calculate_lengths([
    "At 1, 1-5",
    "At 1, 6-11",
    "At 1, 12-14",
    "At 1, 15-26",
    "At 2, 1-13",
    "At 2, 14-21",
    "At 2, 22-36",
    "At 2, 37-41",
    "At 2, 42-47",
    "At 3, 1-10",
    "At 3, 11-16",
    "At 4, 17-26",
    "At 4, 1-12",
    "At 4, 13-22",
    "At 4, 23-31",
    "At 4, 32-35",
    "At 4, 36-37",
    "At 5, 1-11",
    "At 5, 12-16",
    "At 5, 17-21a",
    "At 5, 21b-26",
    "At 5, 27-33",
    "At 5, 34-42",
    "At 6, 1-7",
    "At 6, 8-15",
    "At 7, 1-16",
    "At 7, 17-29",
    "At 7, 30-34",
    "At 7, 35-43",
    "At 7, 44-50",
    "At 7, 51-54",
    "At 7, 55-60",
    "At 8, 1-3",
    "At 8, 4-8",
    "At 8, 9-17",
    "At 8, 18-25",
    "At 8, 26-40",
    "At 9, 1-19",
    "At 9, 20-25",
    "At 9, 26-30",
    "At 9, 31",
    "At 9, 32-35",
    "At 9, 36-43",
    "At 10, 1-16",
    "At 10, 17-20",
    "At 10, 21-33",
    "At 10, 34-43",
    "At 10, 44-48",
    "At 11, 1-10",
    "At 11, 11-18",
    "At 11, 19-26",
    "At 11, 27-30",
    "At 12, 1-11",
    "At 12, 12-17",
    "At 12, 18-19",
    "At 12, 20-23",
    "At 12, 24-25",
    "At 13, 1-3",
    "At 13, 4-12",
    "At 13, 13-25",
    "At 13, 26-31",
    "At 13, 32-43",
    "At 13, 44-52",
    "At 14, 1-7",
    "At 14, 8-18",
    "At 14, 19-28",
    "At 15, 1-4",
    "At 15, 5-6",
    "At 15, 7-12",
    "At 15, 13-21",
    "At 15, 22-29",
    "At 15, 30-35",
    "At 15, 36-41",
    "At 16, 1-5",
    "At 16, 6-10",
    "At 16, 11-15",
    "At 16, 16-24",
    "At 16, 25-34",
    "At 16, 35-40",
    "At 17, 1-9",
    "At 17, 10-15",
    "At 17, 16-21",
    "At 17, 22-34",
    "At 18, 1-8",
    "At 18, 9-11",
    "At 18, 12-17",
    "At 18, 18-23",
    "At 18, 24-28",
    "At 19, 1-7",
    "At 19, 8-10",
    "At 19, 11-20",
    "At 19, 21-22",
    "At 19, 23-32",
    "At 19, 33-40",
    "At 20, 1-6",
    "At 20, 7-12",
    "At 20, 13-16",
    "At 20, 17-27",
    "At 20, 28-38",
    "At 21, 1-7",
    "At 21, 8-14",
    "At 21, 15-26",
    "At 21, 27-32",
    "At 21, 33-40",
    "At 22, 1-5",
    "At 22, 6-11",
    "At 22, 12-16",
    "At 22, 17-21",
    "At 22, 22-29",
    "At 22, 30",
    "At 23, 1-5",
    "At 23, 6-11",
    "At 23, 12-15",
    "At 23, 16-22",
    "At 23, 23-30",
    "At 23, 31-35",
    "At 24, 1-9",
    "At 24, 10-21",
    "At 24, 22-23",
    "At 24, 24-27",
    "At 25, 1-5",
    "At 25, 6-12",
    "At 25, 13-22",
    "At 25, 23-27",
    "At 26, 1-11",
    "At 26, 12-23",
    "At 26, 24-32",
    "At 27, 1-8",
    "At 27, 9-12",
    "At 27, 13-20",
    "At 27, 21-26",
    "At 27, 27-38",
    "At 27, 39-44",
    "At 28, 1-6",
    "At 28, 7-10",
    "At 28, 11-16",
    "At 28, 17-22",
    "At 28, 23-29",
    "At 28, 30-31",
    "Rm 1, 1-7",
    "Rm 1, 8-15",
    "Rm 1, 16-17",
    "Rm 1, 18-25",
    "Rm 1, 26-32",
    "Rm 2, 1-11",
    "Rm 2, 12-16",
    "Rm 2, 17-29",
    "Rm 3, 1-8",
    "Rm 3, 9-18",
    "Rm 3, 19-20",
    "Rm 3, 21-26",
    "Rm 3, 27-31",
    "Rm 4, 1-8",
    "Rm 4, 9-12",
    "Rm 4, 13-17",
    "Rm 4, 18-25",
    "Rm 5, 1-5",
    "Rm 5, 6-11",
    "Rm 5, 12-19",
    "Rm 5, 20-21",
    "Rm 6, 1-11",
    "Rm 6, 12-18",
    "Rm 6, 19-23",
    "Rm 7, 1-6",
    "Rm 7, 7-13",
    "Rm 7, 14-25",
    "Rm 8, 1-11",
    "Rm 8, 12-17",
    "Rm 8, 18-25",
    "Rm 8, 26-27",
    "Rm 8, 28-30",
    "Rm 8, 31-39",
    "Rm 9, 1-5",
    "Rm 9, 6-13",
    "Rm 9, 14-19",
    "Rm 9, 20-24",
    "Rm 9, 25-29",
    "Rm 9, 30-33",
    "Rm 10, 1-13",
    "Rm 10, 14-21",
    "Rm 11, 1-12",
    "Rm 11, 13-15",
    "Rm 11, 16-24",
    "Rm 11, 25-32",
    "Rm 11, 33-36",
    "Rm 12, 1-2",
    "Rm 12, 3-8",
    "Rm 12, 9-13",
    "Rm 12, 14-16",
    "Rm 12, 17-21",
    "Rm 13, 1-7",
    "Rm 13, 8-10",
    "Rm 13, 11-14",
    "Rm 14, 1-6",
    "Rm 14, 7-9",
    "Rm 14, 10-12",
    "Rm 14, 13-18",
    "Rm 14, 19-23",
    "Rm 15, 1-6",
    "Rm 15, 7-13",
    "Rm 15, 14-16",
    "Rm 15, 17-21",
    "Rm 15, 22-29",
    "Rm 15, 30-33",
    "Rm 16, 1-16",
    "Rm 16, 17-20",
    "Rm 16, 21-24",
    "Rm 16, 25-27",
    "1Cor 1, 1-3",
    "1Cor 1, 4-9",
    "1Cor 1, 10-16",
    "1Cor 1, 17-21",
    "1Cor 1, 22-25",
    "1Cor 1, 26-31",
    "1Cor 2, 1-5",
    "1Cor 2, 6-10",
    "1Cor 2, 11-16",
    "1Cor 3, 1-4",
    "1Cor 3, 5-9",
    "1Cor 3, 10-17",
    "1Cor 3, 18-23",
    "1Cor 4, 1-5",
    "1Cor 4, 6-8",
    "1Cor 4, 9-15",
    "1Cor 4, 16-21",
    "1Cor 5, 1-5",
    "1Cor 5, 6-8",
    "1Cor 5, 9-13",
    "1Cor 6, 1-11",
    "1Cor 6, 12-20",
    "1Cor 7, 1-11",
    "1Cor 7, 12-16",
    "1Cor 7, 17-24",
    "1Cor 7, 25-28",
    "1Cor 7, 29-31",
    "1Cor 7, 32-35",
    "1Cor 7, 36-40",
    "1Cor 8, 1-7",
    "1Cor 8, 8-13",
    "1Cor 9, 1-12",
    "1Cor 9, 13-18",
    "1Cor 9, 19-23",
    "1Cor 9, 24-27",
    "1Cor 10, 1-4",
    "1Cor 10, 5-13",
    "1Cor 10, 14-22",
    "1Cor 10, 23-30",
    "1Cor 10, 31-33",
    "1Cor 11, 1",
    "1Cor 11, 2-6",
    "1Cor 11, 7-16",
    "1Cor 11, 17-22",
    "1Cor 11, 23-26",
    "1Cor 11, 27-32",
    "1Cor 11, 33-34",
    "1Cor 12, 1-3",
    "1Cor 12, 4-11",
    "1Cor 12, 12-26",
    "1Cor 12, 27-30",
    "1Cor 12, 31",
    "1Cor 13, 1-8",
    "1Cor 13, 9-13",
    "1Cor 14, 1-5",
    "1Cor 14, 6-19",
    "1Cor 14, 20-25",
    "1Cor 14, 26-40",
    "1Cor 15, 1-8",
    "1Cor 15, 9-11",
    "1Cor 15, 12-19",
    "1Cor 15, 20-28",
    "1Cor 15, 29-34",
    "1Cor 15, 35-38",
    "1Cor 15, 39-45",
    "1Cor 15, 46-53",
    "1Cor 15, 54-58",
    "1Cor 16, 1-4",
    "1Cor 16, 5-12",
    "1Cor 16, 13-18",
    "1Cor 16, 19-21",
    "1Cor 16, 22",
    "1Cor 16, 23-24",
    "2Cor 1, 1-7",
    "2Cor 1, 8-11",
    "2Cor 1, 12-17",
    "2Cor 1, 18-20",
    "2Cor 1, 20-22",
    "2Cor 1, 23-24",
    "2Cor 2, 1-4",
    "2Cor 2, 5-11",
    "2Cor 2, 12-17",
    "2Cor 3, 1-3",
    "2Cor 3, 4-11",
    "2Cor 3, 12-18",
    "2Cor 4, 1-6",
    "2Cor 4, 7-15",
    "2Cor 4, 16-18",
    "2Cor 5, 1-10",
    "2Cor 5, 11-13",
    "2Cor 5, 14-17",
    "2Cor 5, 17-21",
    "2Cor 6, 1-10",
    "2Cor 6, 11-18",
    "2Cor 7, 1-4",
    "2Cor 7, 5-10",
    "2Cor 7, 11-16",
    "2Cor 8, 1-6",
    "2Cor 8, 7-9",
    "2Cor 8, 10-15",
    "2Cor 8, 16-24",
    "2Cor 9, 1-5",
    "2Cor 9, 6-11",
    "2Cor 9, 12-15",
    "2Cor 10, 1-6",
    "2Cor 10, 7-11",
    "2Cor 10, 12-18",
    "2Cor 11, 1-6",
    "2Cor 11, 7-11",
    "2Cor 11, 12-20",
    "2Cor 11, 21-30",
    "2Cor 11, 31-33",
    "2Cor 12, 1-10",
    "2Cor 12, 11-19",
    "2Cor 12, 20-21",
    "2Cor 13, 1-2",
    "2Cor 13, 3-10",
    "2Cor 13, 11-13",
    "Gal 1, 1-5",
    "Gal 1, 6-10",
    "Gal 1, 11-12",
    "Gal 1, 13-20",
    "Gal 1, 21-24",
    "Gal 2, 1-5",
    "Gal 2, 6-10",
    "Gal 2, 11-14",
    "Gal 2, 15-21",
    "Gal 3, 1-5",
    "Gal 3, 6-7",
    "Gal 3, 8-14",
    "Gal 3, 15-18",
    "Gal 3, 19-22",
    "Gal 3, 23-29",
    "Gal 4, 1-3",
    "Gal 4, 4-7",
    "Gal 4, 8-11",
    "Gal 4, 12-14",
    "Gal 4, 15-20",
    "Gal 4, 21-31",
    "Gal 5, 1-6",
    "Gal 5, 7-10",
    "Gal 5, 11-12",
    "Gal 5, 13-15",
    "Gal 5, 16-18",
    "Gal 5, 19-23",
    "Gal 5, 24-26",
    "Gal 6, 1-2",
    "Gal 6, 3-5",
    "Gal 6, 6-10",
    "Gal 6, 11-13",
    "Gal 6, 14-17",
    "Gal 6, 18",
    "Ef 1, 1-2",
    "Ef 1, 3-14",
    "Ef 1, 15-19",
    "Ef 1, 20-23",
    "Ef 2, 1-3",
    "Ef 2, 4-10",
    "Ef 2, 11-13",
    "Ef 2, 14-18",
    "Ef 2, 19-22",
    "Ef 3, 1-7",
    "Ef 3, 8-13",
    "Ef 3, 14-19",
    "Ef 3, 20-21",
    "Ef 4, 1-6",
    "Ef 4, 7-10",
    "Ef 4, 11-13",
    "Ef 4, 14-16",
    "Ef 4, 17-25",
    "Ef 4, 26-32",
    "Ef 5, 1-8",
    "Ef 5, 9-14",
    "Ef 5, 15-20",
    "Ef 5, 21-24",
    "Ef 5, 25-33",
    "Ef 6, 1-4",
    "Ef 6, 5-9",
    "Ef 6, 10-13",
    "Ef 6, 14-18",
    "Ef 6, 19-20",
    "Ef 6, 21-22",
    "Ef 6, 23-24",
    "Fil 1, 1-2",
    "Fil 1, 3-7",
    "Fil 1, 8-11",
    "Fil 1, 12-14",
    "Fil 1, 15-20",
    "Fil 1, 21-26",
    "Fil 1, 27-30",
    "Fil 2, 1-5",
    "Fil 2, 6-11",
    "Fil 2, 12-18",
    "Fil 2, 19-24",
    "Fil 2, 25-30",
    "Fil 3, 1-7",
    "Fil 3, 8-14",
    "Fil 3, 15-16",
    "Fil 3, 17-21",
    "Fil 4, 1",
    "Fil 4, 2-3",
    "Fil 4, 4-7",
    "Fil 4, 8-9",
    "Fil 4, 10-13",
    "Fil 4, 14-20",
    "Fil 4, 21-22",
    "Fil 4, 23",
    "Col 1, 1-2",
    "Col 1, 3-8",
    "Col 1, 9-11",
    "Col 1, 12-14",
    "Col 1, 15-20",
    "Col 1, 21-23",
    "Col 1, 24-29",
    "Col 2, 1-5",
    "Col 2, 6-8",
    "Col 2, 9-15",
    "Col 2, 16-23",
    "Col 3, 1-4",
    "Col 3, 5-11",
    "Col 3, 12-15",
    "Col 3, 16-17",
    "Col 3, 18-25",
    "Col 4, 1",
    "Col 4, 2-6",
    "Col 4, 7-9",
    "Col 4, 10-18",
    "1Ts 1, 1",
    "1Ts 1, 2-5",
    "1Ts 1, 6-10",
    "1Ts 2, 1-8",
    "1Ts 2, 9-13",
    "1Ts 2, 14-16",
    "1Ts 2, 17-20",
    "1Ts 3, 1-5",
    "1Ts 3, 6-8",
    "1Ts 3, 9-13",
    "1Ts 4, 1-8",
    "1Ts 4, 9-12",
    "1Ts 4, 13-18",
    "1Ts 5, 1-6",
    "1Ts 5, 7-11",
    "1Ts 5, 12-15",
    "1Ts 5, 16-22",
    "1Ts 5, 23-24",
    "1Ts 5, 25-28",
    "2Ts 1, 1-2",
    "2Ts 1, 3-10",
    "2Ts 1, 11-12",
    "2Ts 2, 1-2",
    "2Ts 2, 3-12",
    "2Ts 2, 13-17",
    "2Ts 3, 1-5",
    "2Ts 3, 6-12",
    "2Ts 3, 13-15",
    "2Ts 3, 16-18",
    "1Tm 1, 1-2",
    "1Tm 1, 3-7",
    "1Tm 1, 8-11",
    "1Tm 1, 12-14",
    "1Tm 1, 15-17",
    "1Tm 1, 18-20",
    "1Tm 2, 1-8",
    "1Tm 2, 9-15",
    "1Tm 3, 1-7",
    "1Tm 3, 8-13",
    "1Tm 3, 14-16",
    "1Tm 4, 1-8",
    "1Tm 4, 9-11",
    "1Tm 4, 12-16",
    "1Tm 5, 1-2",
    "1Tm 5, 3-10",
    "1Tm 5, 11-16",
    "1Tm 5, 17-21",
    "1Tm 5, 22-25",
    "1Tm 6, 1-2",
    "1Tm 6, 3-10",
    "1Tm 6, 11-12",
    "1Tm 6, 13-16",
    "1Tm 6, 17-19",
    "1Tm 6, 20-21",
    "2Tm 1, 1-2",
    "2Tm 1, 3-5",
    "2Tm 1, 6-8",
    "2Tm 1, 9-14",
    "2Tm 1, 15-18",
    "2Tm 2, 1-2",
    "2Tm 2, 3-7",
    "2Tm 2, 8-10",
    "2Tm 2, 11-15",
    "2Tm 2, 16-21",
    "2Tm 2, 22-26",
    "2Tm 3, 1-9",
    "2Tm 3, 10-17",
    "2Tm 4, 1-5",
    "2Tm 4, 6-8",
    "2Tm 4, 9-15",
    "2Tm 4, 16-18",
    "2Tm 4, 19-21",
    "2Tm 4, 22",
    "Tt 1, 1-4",
    "Tt 1, 5-9",
    "Tt 1, 10-14",
    "Tt 1, 15-16",
    "Tt 2, 1-10",
    "Tt 2, 11-15",
    "Tt 3, 1-2",
    "Tt 3, 3-7",
    "Tt 3, 8-11",
    "Tt 3, 12-14",
    "Tt 3, 15",
    "Fm 1-3",
    "Fm 4-7",
    "Fm 8-21",
    "Fm 22",
    "Fm 23-24",
    "Fm 25",
    "Eb 1, 1-6",
    "Eb 1, 7-9",
    "Eb 1, 10-14",
    "Eb 2, 1-4",
    "Eb 2, 5-9",
    "Eb 2, 10-13",
    "Eb 2, 14-18",
    "Eb 3, 1-4",
    "Eb 3, 5-6",
    "Eb 3, 7-11",
    "Eb 3, 12-14",
    "Eb 3, 15-19",
    "Eb 4, 1-5",
    "Eb 4, 6-11",
    "Eb 4, 12-13",
    "Eb 4, 14-16",
    "Eb 5, 1-6",
    "Eb 5, 7-10",
    "Eb 5, 11-14",
    "Eb 6, 1-8",
    "Eb 6, 9-12",
    "Eb 6, 13-20",
    "Eb 7, 1-3",
    "Eb 7, 4-6",
    "Eb 7, 7-10",
    "Eb 7, 11-14",
    "Eb 7, 15-17",
    "Eb 7, 18-19",
    "Eb 7, 20-25",
    "Eb 7, 26-28",
    "Eb 8, 1-2",
    "Eb 8, 3-6",
    "Eb 8, 7-13",
    "Eb 9, 1-7",
    "Eb 9, 8-10",
    "Eb 9, 11-14",
    "Eb 9, 15-23",
    "Eb 9, 24-28",
    "Eb 10, 1-3",
    "Eb 10, 4-10",
    "Eb 10, 11-18",
    "Eb 10, 19-25",
    "Eb 10, 26-31",
    "Eb 10, 32-35",
    "Eb 10, 36-39",
    "Eb 11, 1-2",
    "Eb 11, 3-7",
    "Eb 11, 8-16",
    "Eb 11, 17-19",
    "Eb 11, 20-22",
    "Eb 11, 23-29",
    "Eb 11, 30-31",
    "Eb 11, 32-38",
    "Eb 11, 39-40",
    "Eb 12, 1-3",
    "Eb 12, 4-7",
    "Eb 12, 8-10",
    "Eb 12, 11-13",
    "Eb 12, 14-17",
    "Eb 12, 18-24",
    "Eb 12, 25-29",
    "Eb 13, 1-6",
    "Eb 13, 7-8",
    "Eb 13, 9",
    "Eb 13, 10-16",
    "Eb 13, 17-19",
    "Eb 13, 20-21",
    "Eb 13, 22-25",
    "Gc 1, 1",
    "Gc 1, 2-4",
    "Gc 1, 5-8",
    "Gc 1, 9-11",
    "Gc 1, 12-15",
    "Gc 1, 16-18",
    "Gc 1, 19-25",
    "Gc 1, 26-27",
    "Gc 2, 1-5",
    "Gc 2, 6-9",
    "Gc 2, 10-13",
    "Gc 2, 14-24",
    "Gc 2, 25-26",
    "Gc 3, 1-10",
    "Gc 3, 11-12",
    "Gc 3, 13-18",
    "Gc 4, 1-6",
    "Gc 4, 7-10",
    "Gc 4, 11-12",
    "Gc 4, 13-17",
    "Gc 5, 1-6",
    "Gc 5, 7-9",
    "Gc 5, 10-11",
    "Gc 5, 12",
    "Gc 5, 13-18",
    "Gc 5, 19-20",
    "1Pt 1, 1-2",
    "1Pt 1, 3-5",
    "1Pt 1, 6-9",
    "1Pt 1, 10-12",
    "1Pt 1, 13-16",
    "1Pt 1, 17-19",
    "1Pt 1, 20-21",
    "1Pt 1, 22-25",
    "1Pt 2, 1-3",
    "1Pt 2, 4-10",
    "1Pt 2, 11-12",
    "1Pt 2, 13-17",
    "1Pt 2, 18-19",
    "1Pt 2, 20-25",
    "1Pt 3, 1-7",
    "1Pt 3, 8-9",
    "1Pt 3, 10-12",
    "1Pt 3, 13-16",
    "1Pt 3, 17-22",
    "1Pt 4, 1-6",
    "1Pt 4, 7-11",
    "1Pt 4, 12-13",
    "1Pt 4, 14-16",
    "1Pt 4, 17-19",
    "1Pt 5, 1-4",
    "1Pt 5, 5-7",
    "1Pt 5, 8-9",
    "1Pt 5, 10-11",
    "1Pt 5, 12-14",
    "2Pt 1, 1-2",
    "2Pt 1, 3-11",
    "2Pt 1, 12-15",
    "2Pt 1, 16-18",
    "2Pt 1, 19-21",
    "2Pt 2, 1-3",
    "2Pt 2, 4-8",
    "2Pt 2, 9-19",
    "2Pt 2, 20-22",
    "2Pt 3, 1-2",
    "2Pt 3, 3-7",
    "2Pt 3, 8-10",
    "2Pt 3, 11-14",
    "2Pt 3, 15-16",
    "2Pt 3, 17-18",
    "1Gv 1, 1-4",
    "1Gv 1, 5-7",
    "1Gv 1, 8-10",
    "1Gv 2, 1-2",
    "1Gv 2, 3-6",
    "1Gv 2, 7-11",
    "1Gv 2, 12-17",
    "1Gv 2, 18-21",
    "1Gv 2, 22-28",
    "1Gv 2, 29",
    "1Gv 3, 1-2",
    "1Gv 3, 3-6",
    "1Gv 3, 7-10",
    "1Gv 3, 11-20",
    "1Gv 3, 21-24",
    "1Gv 4, 1-6",
    "1Gv 4, 7-10",
    "1Gv 4, 11-16",
    "1Gv 4, 17-18",
    "1Gv 4, 19-21",
    "1Gv 5, 1-4",
    "1Gv 5, 5-6",
    "1Gv 5, 7-9",
    "1Gv 5, 10-13",
    "1Gv 5, 14-15",
    "1Gv 5, 16-17",
    "1Gv 5, 18-21",
    "2Gv 1-3",
    "2Gv 4-6",
    "2Gv 7-9",
    "2Gv 10-11",
    "2Gv 12-13",
    "3Gv 1-2",
    "3Gv 3-4",
    "3Gv 5-8",
    "3Gv 9-11",
    "3Gv 12",
    "3Gv 13-15",
    "Gd 1-2",
    "Gd 3-4",
    "Gd 5-7",
    "Gd 8-10",
    "Gd 11-16",
    "Gd 17-19",
    "Gd 20-23",
    "Gd 24-25",
    "Ap 1, 1-3",
    "Ap 1, 4-8",
    "Ap 1, 9-20",
    "Ap 2, 1-7",
    "Ap 2, 8-11",
    "Ap 2, 12-17",
    "Ap 2, 18-29",
    "Ap 3, 1-6",
    "Ap 3, 7-13",
    "Ap 3, 14-22",
    "Ap 4, 1-11",
    "Ap 5, 1-5",
    "Ap 5, 6-10",
    "Ap 5, 11-14",
    "Ap 6, 1-2",
    "Ap 6, 3-4",
    "Ap 6, 5-6",
    "Ap 6, 7-8",
    "Ap 6, 9-11",
    "Ap 6, 12-17",
    "Ap 7, 1-3",
    "Ap 7, 4-8",
    "Ap 7, 9-12",
    "Ap 7, 13-17",
    "Ap 8, 1",
    "Ap 8, 2-5",
    "Ap 8, 6-13",
    "Ap 9, 1-12",
    "Ap 9, 13-19",
    "Ap 9, 20-21",
    "Ap 10, 1-4",
    "Ap 10, 5-7",
    "Ap 10, 8-11",
    "Ap 11, 1-2",
    "Ap 11, 3-14",
    "Ap 11, 15-19",
    "Ap 12, 1-6",
    "Ap 12, 7-9",
    "Ap 12, 10-12",
    "Ap 12, 13-18",
    "Ap 13, 1-8",
    "Ap 13, 9-10",
    "Ap 13, 11-18",
    "Ap 14, 1-5",
    "Ap 14, 6-8",
    "Ap 14, 9-13",
    "Ap 14, 14-20",
    "Ap 15, 1-4",
    "Ap 15, 5-8",
    "Ap 16, 1-7",
    "Ap 16, 8-14",
    "Ap 16, 15",
    "Ap 16, 16-21",
    "Ap 17, 1-7",
    "Ap 17, 8-14",
    "Ap 17, 15-18",
    "Ap 18, 1-3",
    "Ap 18, 4-8",
    "Ap 18, 9-10",
    "Ap 18, 11-20",
    "Ap 18, 21-24",
    "Ap 19, 1-8",
    "Ap 19, 9-10",
    "Ap 19, 11-16",
    "Ap 19, 17-21",
    "Ap 20, 1-6",
    "Ap 20, 7-10",
    "Ap 20, 11-15",
    "Ap 21, 1-4",
    "Ap 21, 5-8",
    "Ap 21, 9-14",
    "Ap 21, 15-21",
    "Ap 21, 22-27",
    "Ap 22, 1-2",
    "Ap 22, 3-5",
    "Ap 22, 6-7",
    "Ap 22, 8-11",
    "Ap 22, 12-15",
    "Ap 22, 16-21",
])

matins_gospels = [
    "Mt 28, 16-20",
    "Mc 16, 1-8",
    "Mc 16, 9-20",
    "Lc 24, 1-12",
    "Lc 24, 12-35",
    "Lc 24, 36-53",
    "Gv 20, 1-10",
    "Gv 20, 11-18",
    "Gv 20, 19-31",
    "Gv 21, 1-14",
    "Gv 21, 15-25"
]
nt_len = reduce(lambda x,y: x+y, map(lambda x: x[1], nt_pericopes))
# print(nt_len)
half_nt_idx = 0
if True:
    acc = 0
    for i, (p, l) in enumerate(nt_pericopes):
        acc += l
        if acc >= nt_len / 2.0:
            half_nt_idx = i
            break
nt_pericopes_I = nt_pericopes[:half_nt_idx+1]
nt_pericopes_II = nt_pericopes[half_nt_idx+1:]
assert len(nt_pericopes_I) + len(nt_pericopes_II) == len(nt_pericopes)

# print(len(gospels_pericopes))
# print(list(sorted(gospels_pericopes, key=lambda x: x[1], reverse=True))[1:10])

# print(list(sorted(gospels_pericopes, key=lambda x: x[1], reverse=True))[1:10])

versicles_per_chapter_gospels = [
    25, 23, 17, 25, 48, 34, 29, 34, 38, 42, 30, 50, 58, 36, 39, 28, 27, 35, 30, 34, 46, 46, 39, 51, 46, 75, 66, 20,
    45, 28, 35, 41, 43, 56, 37, 38, 50, 52, 33, 44, 37, 72, 47, 20,
    80, 52, 38, 44, 39, 49, 50, 56, 62, 42, 54, 59, 35, 35, 32, 31, 37, 43, 48, 47, 38, 71, 56, 53,
    51, 25, 36, 54, 47, 71, 53, 59, 41, 42, 57, 50, 38, 31, 27, 33, 26, 40, 42, 31, 25,
]

gospels_index = [
    ("Mt", 28),
    ("Mc", 16),
    ("Lc", 24),
    ("Gv", 21)
]

def condense_books(index: list[tuple[str, int]], versicles: list[int]) -> list[tuple[str, int]]:
    i = 0
    out = []
    for name, chapters in index:
        if chapters == 1:
            out.append((f"{name}", versicles[i]))
            i += 1
            continue
        for idx in range(chapters):
            out.append((f"{name} {idx+1}", versicles[i + idx]))
        i += chapters
    return out

gospel_chapters = condense_books(gospels_index, versicles_per_chapter_gospels)
matthew_chapters = list(filter(lambda x: "Mt" in x[0], gospel_chapters))
mark_chapters = list(filter(lambda x:    "Mc" in x[0], gospel_chapters))
luke_chapters = list(filter(lambda x:    "Lc" in x[0], gospel_chapters))
john_chapters = list(filter(lambda x:    "Gv" in x[0], gospel_chapters))

small_readings = [
    ("1 Ts 5, 9-10", "Dio infatti non ci ha destinati alla sua ira, ma ad ottenere la salvezza per mezzo del Signore nostro Gesù Cristo. Egli è morto per noi perché, sia che vegliamo sia che dormiamo, viviamo insieme con lui."),
    ("1 Pt 5, 8-9a", "Siate sobri, vegliate. Il vostro nemico, il diavolo, come leone ruggente va in giro cercando chi divorare. Resistetegli saldi nella fede."),
    ("Ef 4, 26-27.31-32", "Non peccate; non tramonti il sole sopra la vostra ira, e non date spazio al diavolo. Scompaiano da voi ogni asprezza, sdegno, ira, grida e maldicenze con ogni sorta di malignità. Siate invece benevoli gli uni verso gli altri, misericordiosi, perdonandovi a vicenda come Dio ha perdonato a voi in Cristo."),
    ("1 Ts 5, 23", "Il Dio della pace vi santifichi interamente, e tutta la vostra persona, spirito, anima e corpo, si conservi irreprensibile per la venuta del Signore nostro Gesù Cristo."),
    ("Ger 14, 9", "Tu sei in mezzo a noi, Signore, il tuo nome è invocato su di noi, non abbandonarci!"),
    ("Dt 6, 4-7", "Ascolta, Israele: il Signore è il nostro Dio, unico è il Signore. Tu amerai il Signore, tuo Dio, con tutto il cuore, con tutta l'anima e con tutte le forze. Questi precetti che oggi ti do, ti stiano fissi nel cuore. Li ripeterai ai tuoi figli, ne parlerai quando ti troverai in casa tua, quando camminerai per via, quando ti coricherai e quando ti alzerai."),
    ("Ap 22, 4-5", "I suoi servi vedranno il suo volto e porteranno il suo nome sulla fronte. Non vi sarà più notte, e non avranno più bisogno di luce di lampada né di luce di sole, perché il Signore Dio li illuminerà."),
]

assert(len(list(filter(lambda x: x[1] <= 0, gospels_pericopes))) == 0)

gospels = []
rest = []

for i in range(28):
    gospels.append(f"Mt {i+1}")

for i in range(16):
    gospels.append(f"Mc {i+1}")

for i in range(24):
    gospels.append(f"Lc {i+1}")

for i in range(21):
    gospels.append(f"Gv {i+1}")
    
for i in range(28//2):
    rest.append(f"At {(i)*2+1}--{(i+1)*2}")
for i in range(16//2):
    rest.append(f"Rom {(i)*2+1}--{(i+1)*2}")
for i in range(16//2):
    rest.append(f"1Cor {(i)*2+1}--{(i+1)*2}")
for i in range(13//2):
    rest.append(f"2Cor {(i)*2+1}--{(i+1)*2}")
rest.append(f"2Cor 13; Gal 1")
for i in range(5//2):
    rest.append(f"Gal {(i+1)*2}--{(i+1)*2+1}")
rest.append(f"Gal 6; Ef 1")
for i in range(5//2):
    rest.append(f"Ef {(i+1)*2}--{(i+1)*2+1}")
rest.append(f"Ef 6; Fil 1")
for i in range(3//2):
    rest.append(f"Fil {(i+1)*2}--{(i+1)*2+1}")
rest.append(f"Fil 4; Col 1")
for i in range(3//2):
    rest.append(f"Col {(i+1)*2}--{(i+1)*2+1}")
rest.append(f"Col 4; 1Ts 1")
for i in range(4//2):
    rest.append(f"1Ts {(i+1)*2}--{(i+1)*2+1}")
for i in range(3//2):
    rest.append(f"2Ts {(i)*2+1}--{(i+1)*2}")
rest.append(f"2Ts 3; 1Tm 1")
for i in range(5//2):
    rest.append(f"1Tm {(i+1)*2}--{(i+1)*2+1}")
rest.append(f"1Tm 6; 2Tm 1")
for i in range(3//2):
    rest.append(f"2Tm {(i+1)*2}--{(i+1)*2+1}")
rest.append(f"2Tm 4; Tt 1")
for i in range(3//2):
    rest.append(f"Tt {(i+1)*2}--{(i+1)*2+1}")
rest.append(f"Fm; Eb 1")
for i in range(12//2):
    rest.append(f"Eb {(i+1)*2}--{(i+1)*2+1}")
for i in range(5//2):
    rest.append(f"Gc {(i)*2+1}--{(i+1)*2}")
rest.append(f"Gc 5; 1Pt 1")
for i in range(5//2):
    rest.append(f"1Pt {(i+1)*2}--{(i+1)*2+1}")
rest.append(f"2Pt 1--2")
rest.append(f"2Pt 3--1Gv 1")
for i in range(5//2):
    rest.append(f"1Gv {(i+1)*2}--{(i+1)*2+1}")
rest.append(f"2Gv; 3Gv")
rest.append(f"Gd; Ap 1")
for i in range(15//2):
    rest.append(f"Ap {(i+1)*2}--{(i+1)*2+1}")
for i in range(7):
    rest.append(f"Ap {i + 16}")

trad_canticles = [
    ("Es 15, 1-18", 18),
    ("Dt 32, 1-43", 43),
    ("1Sam 2, 1-10", 10),
    ("Is 12, 1-6", 6),
    ("Is 26, 9-20", 12),
    ("Is 38, 10-20", 12),
    ("Dn 3, 26-45", 20),
    ("Dn 3, 52-88", 37),
    ("Gn 2, 2-9", 8),
    ("Ab 3, 2-19", 18),
    # ("Lc 1, 68-79", 12),
    # ("Lc 1, 46-55", 10),
    # ("Lc 2, 29-32", 4),
    # (" ", 1)
]

trad_canticles_split = [
    ("Es 15, 1-18", 18),
    ("Dt 32, 1-12", 12),
    ("Dt 32, 13-43", 31),
    ("1Sam 2, 1-10", 10),
    ("Is 12, 1-6", 6),
    ("Is 26, 9-20", 12),
    ("Is 38, 10-20", 12),
    ("Dn 3, 26-45", 20),
    ("Dn 3, 52-57", 6),
    ("Dn 3, 56-88", 33),
    ("Gn 2, 2-9", 8),
    ("Ab 3, 2-19", 18),
]

benedictus = "Lc 1, 68-79"
magnificat = "Lc 1, 46-55"
nunc_dimittis = "Lc 2, 29-32"

at_canticles = [
    ("Es 15, 1-19", 19),
    ("Dt 32, 1-12", 12),
    ("Dt 32, 13-43", 31),
    ("1 Sam 2, 1-10", 10),
    ("1 Cr 29, 10-13", 4),
    ("Tb 13, 1-18", 18),
    ("Gdt 16, 1-2a.13-15", 1.5+3),
    ("Sap 9, 1-6.9-11", 6+3),
    ("Sap 16, 20-21.26; 17, 1a", 3+0.5),
    ("Sir 36, 1-5.10-13", 5+4),
    ("Is 2, 2-5", 4),
    ("Is 12, 1-6", 6),
    ("Is 26, 1-12", 12),
    ("Is 26, 9-20", 12),
    ("Is 33, 13-16", 4),
    ("Is 38, 10-20", 11),
    # ("Is 40, 1-8", 8),
    # ("Is 40, 9-31", 23),
    ("Is 40, 10-17", 8),
    ("Is 42, 10-16", 7),
    ("Is 45, 15-25", 11),
    ("Is 49, 7-13", 7),
    # ("Is 52, 7.10; 55, 4-13", 2+10),
    # ("Is 61, 1-11", 11),
    ("Is 61, 10 - 62, 5", 7),
    # ("Is 62, 1-12", 12),
    ("Is 66, 10-14a", 4.5),
    ("Ger 7, 2-7", 6),
    ("Ger 14, 17-21", 5),
    ("Ger 31, 10-14", 5),
    ("Ez 36, 24-28", 5),
    ("Dn 3, 26-45", 20),
    ("Dn 3, 52-57", 6),
    ("Dn 3, 56-88", 33),
    # ("Am 4,13; 5,8; 9,5-6", 4),
    ("Sof 3, 8-13", 6),
    ("Gn 2, 3-10", 8),
    ("Ab 3, 2-19", 18),
]

nt_canticles = [
     # ("Mt 5, 3-10", 8),
    # ("Lc 1, 46-55", 10),
    # ("Lc 1, 68-79", 12),
    # ("Lc 2, 29-32", 4),
#     ("Gv 1, 1.3-4.9-11.14.16", 8),
#     ("Rm 8, 14-17", 4),
#     ("Rm 8, 31-35.37-39", 8),
#     ("Rm 11, 33-36", 4),
#     ("1Cor 13, 1-7", 7),
    ("Ef 1, 3-10", 8),
    ("Fil 2, 6-11", 6),
    ("Col 1, 12-20", 9),
#     ("1 Tm 2, 5-6; 3, 16; 6, 15-16", 2+1+2),
#     ("Tt 3, 4-7", 4),
#     ("1 Pt 1, 3-9", 7),
    ("1 Pt 2, 21-24", 4),
    ("Ap 4, 11; 5,9-10.12-14", 6),
    ("Ap 11, 17-18; 12, 10b-12a", 5),
    ("Ap 15, 3-4", 2),
    ("Ap 19, 1-7", 7),
]

all_canticles = at_canticles + nt_canticles

gospel_canticles = [
    ("Lc 1, 68-79", 12),
    ("Lc 1, 46-55", 10),
    ("Lc 2, 29-32", 4)
]

def rebalance(piles):
    # Flatten
    flat = [pkg for pile in piles for pkg in pile]
    weights = [vers_length(p) for p in flat]
    k = len(piles)
    n = len(weights)

    prefix = [0.0] * (n + 1)
    for i in range(n):
        prefix[i+1] = prefix[i] + weights[i]

    # DP arrays
    M = [[0.0]*(k+1) for _ in range(n+1)]
    D = [[0.0]*(k+1) for _ in range(n+1)]

    # initialize
    for i in range(1, n+1):
        M[i][1] = prefix[i]

    # fill DP
    for j in range(2, k+1):
        for i in range(1, n+1):
            best = float("inf")
            best_x = -1
            # try all possible previous cuts
            for x in range(j-1, i):
                cost = max(M[x][j-1], prefix[i] - prefix[x])
                if cost < best:
                    best = cost
                    best_x = x
            M[i][j] = best
            D[i][j] = best_x

    # reconstruct solution
    cuts = []
    i, j = n, k
    while j > 1:
        x = D[i][j]
        cuts.append(x)
        i = x
        j -= 1
    cuts = list(reversed(cuts))

    # rebuild piles
    new_piles = []
    prev = 0
    for c in cuts:
        new_piles.append(flat[prev:c])
        prev = c
    new_piles.append(flat[prev:])

    return new_piles

def make_table(songs: list[tuple[str, float]], times: int, name: str | None = None, reserved: list[float] | None = None, force_break = None, should_rebalance = False) -> list[list[str]]:
    if reserved == None:
        reserved = [0.0]*times
    assert len(reserved) == times
    
    for multiplier in [1, -1]:
        versicle_rate = (sum(map(lambda x: x[1], songs)) + sum(reserved))/times
        step = versicle_rate/1000.0
        while versicle_rate > step/2 and versicle_rate < 3*versicle_rate:
            try:
                # print(versicle_rate)
                song_idx = 0
                amounts = []
                sqr_distances = []
                sum_versicles = 0
                old_sum_versicles = 0
                songs_table = []
                for i in range(times):
                    target_versicles = (versicle_rate * (i + 1))

                    sum_versicles += reserved[i]
                    current_songs = [songs[song_idx][0]]
                    sum_versicles += songs[song_idx][1]
                    song_idx += 1

                    while True:
                        # if count_salmo < len(salmi):
                        #     print(abs(sum_salmo - target_versicles), abs(sum_salmo + salmi[count_salmo] - target_versicles))
                        if (song_idx >= len(songs)
                            or abs(sum_versicles - target_versicles) < abs(sum_versicles + songs[song_idx][1] - target_versicles)):
                            break
                        should_force_break = force_break(songs[song_idx-1], songs[song_idx]) if force_break != None else False
                        if should_force_break and abs(sum_versicles - old_sum_versicles)/versicle_rate > 0.75:
                            break
                        sum_versicles += songs[song_idx][1]
                        current_songs.append(songs[song_idx][0])
                        song_idx += 1

                    amounts.append(sum_versicles - old_sum_versicles)
                    sqr_distances.append(abs(versicle_rate-(sum_versicles - old_sum_versicles))**2)
                    old_sum_versicles = sum_versicles

                        # continue

                    # print(f"{i+1:03}: {'; '.join(current_songs)}")# ({sum_versetti-last_sum})")
                    songs_table.append(current_songs)
                    # last_sum = sum_versetti
                # print(f"TRY({versicle_rate:.2f}): {len(list(chain.from_iterable(songs_table)))} / {len(songs)}")
                if len(list(chain.from_iterable(songs_table))) != len(songs):
                    continue
                
                
                if should_rebalance:
                    # previous_variance = 0.0
                    # try:
                    #     previous_variance = variance(map(lambda x: sum(map(vers_length, x)), songs_table))
                    # except:
                    #     pass
                    if force_break != None:
                        start_idx = 0
                        while start_idx < len(songs_table):
                            end_idx = start_idx + 1
                            while end_idx < len(songs_table) - 1 and not force_break([songs_table[end_idx-1][0], None], [songs_table[end_idx][0], None]):
                                end_idx += 1
                            # print("Rebalancing", list(map(merge_bible_citations, songs_table[start_idx:end_idx])))
                            songs_table[start_idx:end_idx] = rebalance(songs_table[start_idx:end_idx])
                            start_idx = end_idx
                    else:
                        try:
                            # print("Rebalancing", songs_table[0][0])
                            songs_table = rebalance(songs_table)
                        except KeyboardInterrupt:
                            continue
                        except:
                            pass
                    # try:
                    #     new_variance = variance(map(lambda x: sum(map(vers_length, x)), songs_table))
                    #     print(f"{previous_variance/new_variance}")
                    #     assert previous_variance >= new_variance
                    # except:
                    #     pass
                    
                if name != None:
                    print(f"{name+':':<16} {mean(amounts):<5.2f} ± {sqrt(variance(amounts))*3:<5.2f} [cf. {median(map(lambda x: x[1], songs)):.1f}]")
                return songs_table
            finally:
                versicle_rate -= multiplier*step
    
    raise ValueError("Impossible to spread chunks with such conditions")

whole_bible_except_gospels_and_psalms = []
at_except_psalms = []

for (l, cs) in indice_dei_libri:
    if cs == 1:
         whole_bible_except_gospels_and_psalms.append(f"{l}")
         at_except_psalms.append(f"{l}")
    else:
        for c in range(cs):
            whole_bible_except_gospels_and_psalms.append(f"{l} {c+1}")
            at_except_psalms.append(f"{l} {c+1}")

for (l, cs) in nt_indice:
    if cs == 1:
         whole_bible_except_gospels_and_psalms.append(f"{l}")
    else:
        for c in range(cs):
            whole_bible_except_gospels_and_psalms.append(f"{l} {c+1}")
            
assert len(whole_bible_except_gospels_and_psalms) == len(versetti_per_capitolo_at) + len(versetti_per_capitolo_nt_mutilato)
assert len(at_except_psalms) == len(versetti_per_capitolo_at)
whole_bible_except_gospels_and_psalms_versicles = list(zip(whole_bible_except_gospels_and_psalms, versetti_per_capitolo_at+versetti_per_capitolo_nt_mutilato))

acts_and_epistles_versicles = condense_books(nt_indice, versetti_per_capitolo_nt_mutilato)
acts_and_epistles_chapters = list(map(lambda x: x[0], acts_and_epistles_versicles))


def different_books(ref_1: tuple[str, int], ref_2: tuple[str, int]) -> bool:
    first = ref_1[0].strip()
    second = ref_2[0].strip()
    a = first[0] + ''.join(takewhile(lambda x: not x.isdigit(), first[1:]))
    return not second.startswith(a)

def different_psalms(psal_1, psal_2) -> bool:
    assert psal_1[0].startswith("Sal ")
    assert psal_2[0].startswith("Sal ")
    n_1 = int(''.join(takewhile(lambda x: x.isdigit(), psal_1[0][4:])))
    n_2 = int(''.join(takewhile(lambda x: x.isdigit(), psal_2[0][4:])))
    if n_1 != n_2:
        return True
    return False