import copy
import re
import unicodedata

from apps.core.choices import Condition

STRING = {'type': 'STRING'}
INTEGER = {'type': 'INTEGER'}


# ------------------------------------------------------------------------------
MODULES = {
    Condition.DYSLEXIA: {
        'step_fields': {},
        'step_required': ['keyword'],
        'fields': {'reading_words': {'type': 'ARRAY', 'items': {
            'type': 'OBJECT', 'properties': {'word': STRING, 'syllables': STRING}, 'required': ['word', 'syllables']}}},
        'required': ['reading_words'],
        'instructions': (
            'Dislexia: cada paso lleva su "keyword" (la palabra clave de la consigna). En "reading_words" pon de 3 a '
            '6 palabras largas o difíciles de la guía con sus sílabas separadas por guiones (por ejemplo '
            '{"word": "membrana", "syllables": "mem-bra-na"}), según las reglas del español: los grupos pr, pl, br, '
            'bl, tr, dr, cr, cl, gr, gl, fr y fl van en la misma sílaba (Ka-pre-kar, ta-bla, cua-dri-cu-la) y ch, '
            'll y rr nunca se separan (co-che, ca-lle, pe-rro).'
        ),
        'sentence_limit': 15,
    },
    Condition.DYSCALCULIA: {
        'step_fields': {'concrete_support': STRING},
        'step_required': ['concrete_support'],
        'fields': {},
        'required': [],
        'instructions': (
            'Discalculia: en cada paso que tiene números o cantidades, "concrete_support" dice con qué material '
            'concreto o dibujo se representa esa cantidad (por ejemplo "12 tapas repartidas en 3 vasos"); en los '
            'pasos sin números déjalo vacío. El material representa la cantidad real del paso (para 35 × 35 no '
            'sirven 35 círculos: usa la cuadrícula con decenas y unidades).'
        ),
        'one_operation': True,
    },
    Condition.ADHD: {
        'step_fields': {'minutes': INTEGER},
        'step_required': ['minutes'],
        'fields': {'active_break': STRING, 'break_after_step': INTEGER},
        'required': ['active_break', 'break_after_step'],
        'instructions': (
            'TDAH: cada paso es un bloque corto; en "minutes" indica cuántos minutos toma (de 1 a 8). En '
            '"active_break" describe una pausa activa de 1 minuto (por ejemplo "Ponte de pie, estira los brazos y '
            'respira 3 veces") y en "break_after_step" el número del paso después del cual se hace, a la mitad de '
            'la ficha. En "intro" di cuántos pasos tiene la ficha.'
        ),
        'max_minutes': 8,
        'one_operation': True,
    },
    Condition.ASD: {
        'step_fields': {},
        'step_required': [],
        'fields': {'routine': {'type': 'OBJECT', 'properties': {'first': STRING, 'then': STRING, 'last': STRING},
                               'required': ['first', 'then', 'last']},
                   'finish_signal': STRING},
        'required': ['routine', 'finish_signal'],
        'instructions': (
            'TEA: en "routine" escribe la rutina de la ficha en tres frases literales: "first" (Primero…), "then" '
            '(Después…) y "last" (Al final…). En "finish_signal" di con exactitud cuándo termina la actividad (por '
            'ejemplo "Terminaste cuando marcaste los 4 pasos y respondiste las 2 preguntas"). Todos los pasos con '
            'la misma estructura y lenguaje literal: sin metáforas, refranes ni ironías.'
        ),
    },
    Condition.ID_MILD: {
        'step_fields': {'worked_example': STRING},
        'step_required': ['worked_example'],
        'fields': {},
        'required': ['glossary'],
        'instructions': (
            'Discapacidad intelectual leve: cada paso lleva en "worked_example" un ejemplo ya resuelto del mismo '
            'tipo de actividad, que el estudiante ve antes de intentarlo, con OTROS datos: nunca la respuesta ni las '
            'opciones del paso (si el paso pide las regiones del Ecuador, el ejemplo usa otra cosa, como los días '
            'de la semana). El "glossary" explica con palabras de uso diario de 2 a 5 palabras difíciles.'
        ),
        'sentence_limit': 15,
        'one_operation': True,
    },
    Condition.ID_MODERATE: {
        'step_fields': {'worked_example': STRING},
        'step_required': ['worked_example'],
        'fields': {},
        'required': ['glossary'],
        'instructions': (
            'Discapacidad intelectual moderada: como máximo 4 pasos, solo los del objetivo esencial. Cada paso '
            'lleva en "worked_example" un ejemplo ya resuelto del mismo tipo de actividad con OTROS datos (nunca la '
            'respuesta ni las opciones del paso) y se responde eligiendo o marcando ("answer_type" SELECCION o MARCAR), nunca escribiendo. '
            'Frases de máximo 10 palabras. El "glossary" explica de 2 a 5 palabras difíciles.'
        ),
        'sentence_limit': 10,
        'max_steps': 4,
        'closed_answers': True,
        'one_operation': True,
    },
}


# ------------------------------------------------------------------------------
ONE_OPERATION_RULE = ('Cada paso con números pide UNA sola operación (multiplicar, sumar, restar o dividir): si la '
                      'actividad de la guía tiene dos (por ejemplo "multiplica 55 por 55 y suma las partes"), '
                      'divídela en dos pasos seguidos.')
GENERAL_RULES = ('Las preguntas de comprobación nunca son de sí o no ni tienen opciones como "Tal vez", "No sé" o '
                 '"Ninguna", y no preguntan algo que la ficha ya responde tal cual. La pista de un paso que pide '
                 'buscar o descubrir algo no menciona números ni la respuesta: da una estrategia.')


# ------------------------------------------------------------------------------
def total_minutes(content):
    minutes = [s.get('minutes') for s in content.get('steps', []) if isinstance(s.get('minutes'), int)]
    return sum(minutes) or None


def modules_for(conditions):
    return [MODULES[Condition(value)] for value in conditions]


def schema_for(base_schema, conditions):
    schema = copy.deepcopy(base_schema)
    step = schema['properties']['steps']['items']
    for module in modules_for(conditions):
        step['properties'].update(copy.deepcopy(module['step_fields']))
        step['required'] = list(dict.fromkeys(step['required'] + module['step_required']))
        schema['properties'].update(copy.deepcopy(module['fields']))
        schema['required'] = list(dict.fromkeys(schema['required'] + module['required']))
        if module.get('closed_answers'):
            step['properties']['answer_type'] = {'type': 'STRING', 'enum': ['SELECCION', 'MARCAR', 'NINGUNA']}
    return schema


def needs_one_operation(conditions):
    return any(module.get('one_operation') for module in modules_for(conditions))


def sentence_limit(conditions):
    limits = [m['sentence_limit'] for m in modules_for(conditions) if m.get('sentence_limit')]
    return min(limits) if limits else None


def instructions_for(conditions):
    lines = [module['instructions'] for module in modules_for(conditions)]
    if needs_one_operation(conditions):
        lines.append(ONE_OPERATION_RULE)
    lines.append(GENERAL_RULES)
    limit = sentence_limit(conditions)
    if limit:
        lines.append(f'Cada frase que lee el estudiante tiene como máximo {limit} palabras, también las de '
                     '"explanation", "example", "intro", "hint" y "worked_example": si una idea es larga, divídela en '
                     'dos frases (por ejemplo "Ana y Quito son sustantivos propios. Nombran a una persona y a una '
                     'ciudad.").')
    return 'Campos propios de las condiciones del estudiante (obligatorios):\n' + '\n'.join(f'- {line}' for line in lines)


# ------------------------------------------------------------------------------
SENTENCE_END = re.compile(r'[.!?;:\n]+')
WORD = re.compile(r'[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+')
DIGIT = re.compile(r'\d')
FIGURATIVE = [
    'pan comido', 'manos a la obra', 'ponte las pilas', 'echar una mano', 'echa una mano', 'en un abrir y cerrar de ojos',
    'como pez en el agua', 'en las nubes', 'cuesta arriba', 'dar en el clavo', 'da en el clavo', 'con las manos en la masa',
    'a la primera de cambio', 'romper el hielo', 'rompe el hielo', 'meter la pata', 'pan de cada dia', 'vuela tu imaginacion',
    'a toda maquina', 'pilas puestas', 'mas facil que', 'pedazo de pastel', 'como anillo al dedo', 'estar en la luna',
]


# ------------------------------------------------------------------------------
def _plain(text):
    text = unicodedata.normalize('NFKD', str(text or ''))
    return ''.join(c for c in text if not unicodedata.combining(c)).lower()


def _student_texts(content):
    texts = [content.get('intro', ''), content.get('learning_goal', ''), content.get('closing_message', '')]
    for concept in content.get('concepts', []):
        texts += [concept.get('explanation', ''), concept.get('example', '')]
    for step in content.get('steps', []):
        texts += [step.get('instruction', ''), step.get('hint', ''), step.get('worked_example', '')]
    return [t for t in texts if t]


def long_sentences(content, limit):
    found = []
    for text in _student_texts(content):
        for sentence in SENTENCE_END.split(text):
            if len(WORD.findall(sentence)) > limit:
                found.append(sentence.strip())
    return found


def reveals_answer(step):
    example = _plain(step.get('worked_example', ''))
    if not example:
        return False
    if re.search(r'\b(respuesta|opcion correcta|la correcta es)\b', example):
        return True
    options = [_plain(option).strip() for option in step.get('options', []) if len(str(option).strip()) > 2]
    return sum(1 for option in options if option in example) >= 2


# ------------------------------------------------------------------------------
ALWAYS_ACCENTED = re.compile(
    r'\b(?:\w+cion|despues|tambien|ademas|aqui|alli|ultimo|ultima|numero|numeros|linea|lineas|'
    r'pais|paises|arbol|arboles|facil|dificil|rapido|rapida|musica|matematica|matematicas|geografia|energia|dia|'
    r'dias|raiz|maiz|ingles|pagina|paginas|caracteristica|caracteristicas|sabado|miercoles|telefono|simbolo|'
    r'publico|economia|biologia|tecnologia|fisica|quimica|organo|organos|celula|celulas|oceano|oceanos|'
    r'region|articulo|articulos|silaba|silabas|parrafo|parrafos|pajaro|pajaros|lapiz|util|utiles|angulo|'
    r'angulos|triangulo|triangulos|rectangulo|circulo|circulos|cuadricula|metodo|heroe|heroes|historico|'
    r'mamifero|mamiferos)\b')


# ------------------------------------------------------------------------------
def missing_accents(content):
    found = []
    for text in _student_texts(content) + [q.get('question', '') for q in content.get('check_questions', [])]:
        for word in re.findall(r'[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+', str(text)):
            if word.isascii() and ALWAYS_ACCENTED.fullmatch(word.lower()) and word.lower() not in found:
                found.append(word.lower())
    return found


# ------------------------------------------------------------------------------
OPERATIONS = {
    'multiplicar': re.compile(r'\bmultiplic\w*|\d\s*(?:x|×|\*|por)\s*\d', re.IGNORECASE),
    'sumar': re.compile(r'\bsum(?:a|as|ar|en|amos|alas|alos|ando|e)\b|\bsúm\w*|\d\s*\+\s*\d', re.IGNORECASE),
    'restar': re.compile(r'\brest(?:a|as|ar|en|amos|ando|e)\b|\brést\w*|\d\s*[−-]\s*\d', re.IGNORECASE),
    'dividir': re.compile(r'\bdivid\w*|\breparte\w*|\brepartir\b|\d\s*[÷/:]\s*\d', re.IGNORECASE),
}
SEARCH_STEP = re.compile(r'\b(busca|encuentra|descubre|averigua|adivina|halla)\w*', re.IGNORECASE)
GIVES_ANSWER = re.compile(r'\b(la respuesta es|el resultado es|la solución es|es igual a)\b|=\s*\d', re.IGNORECASE)
WEAK_OPTIONS = {'si', 'no', 'tal vez', 'no se', 'ninguna', 'quizas', 'a veces', 'todas', 'ninguna de las anteriores'}
SPLIT_GROUP = re.compile(r'[pbtdcgf]-[rl]|c-h|l-l|r-r', re.IGNORECASE)


# ------------------------------------------------------------------------------
EARLIER_RESULT = re.compile(r'\b(?:resultado|producto|cuadrado|total)\s+(?:anterior\s+)?(?:de|del)\s+'
                            r'(?:\d+\s*(?:x|×|\*|por|\+|[−-])\s*\d+|la\s+\w+)', re.IGNORECASE)


# ------------------------------------------------------------------------------
def operations_in(text):
    text = EARLIER_RESULT.sub('', str(text or ''))
    return [name for name, pattern in OPERATIONS.items() if pattern.search(text)]


def weak_question(question):
    options = {_plain(option).strip(' .¿?¡!') for option in question.get('options', [])}
    return bool(options & WEAK_OPTIONS)


def answer_in_question(question):
    answer = _plain(question.get('answer', '')).strip(' .')
    return len(answer) > 3 and answer in _plain(question.get('question', ''))


def general_problems(content):
    found = []
    steps = content.get('steps', [])
    revealing = []
    for number, step in enumerate(steps, 1):
        hint = str(step.get('hint', ''))
        new_numbers = _digits(hint) - _digits(step.get('instruction', ''))
        if GIVES_ANSWER.search(hint) or (SEARCH_STEP.search(str(step.get('instruction', ''))) and new_numbers):
            revealing.append(number)
    if revealing:
        found.append(f'la pista de los pasos {", ".join(map(str, revealing))} da números o la respuesta; '
                     'cámbiala por una estrategia sin números')
    weak = [n for n, q in enumerate(content.get('check_questions', []), 1) if weak_question(q) or answer_in_question(q)]
    if weak:
        found.append(f'las preguntas de comprobación {", ".join(map(str, weak))} son de sí/no, tienen opciones de '
                     'relleno o traen la respuesta en la pregunta; usa 3 opciones con errores creíbles')
    return found


# ------------------------------------------------------------------------------
COUNTABLE = (r'bloques|objetos|tapas|tapitas|fichas|c[ií]rculos|palitos|semillas|cubos|piedras|cuadros|cuadritos|'
             r'botones|granos|fr[eé]joles|canicas|puntos|filas|columnas|vasos|cajas|caramelos')
TOO_MANY_OBJECTS = re.compile(rf'\b(\d[\d .]*\d|\d)\s+(?:{COUNTABLE})\b', re.IGNORECASE)
MAX_COUNTABLE = 20


# ------------------------------------------------------------------------------
def counts_too_many(text):
    for match in TOO_MANY_OBJECTS.finditer(str(text or '')):
        if int(re.sub(r'\D', '', match.group(1))) > MAX_COUNTABLE:
            return True
    return False


# ------------------------------------------------------------------------------
EXERCISE_MARK = re.compile(r'(?:^|(?<=[.:;!?]\s)|(?<=\n))(\d{1,2})\s*[.)]\s+(?=[¿¡A-Za-zÁÉÍÓÚÑáéíóúñ])')
BIG_NUMBER = re.compile(r'\b\d{1,3}(?: \d{3})+\b|\b\d{4,}\b')


# ------------------------------------------------------------------------------
def exercise_count(text):
    count, last = 0, 0
    for match in EXERCISE_MARK.finditer(str(text or '')):
        number = int(match.group(1))
        if number == 1 or number == last + 1:
            count, last = count + 1, number
    return count


def exercise_problems(content, expected=0):
    items = content.get('exercise_adaptations') or []
    if not items:
        return ['falta "exercise_adaptations": una corrección por cada ejercicio de la guía original, con la barrera, '
                'qué cambiaste y el apoyo del docente sombra']
    if expected and len(items) < expected:
        return [f'la guía original tiene {expected} ejercicios numerados y "exercise_adaptations" explica solo '
                f'{len(items)}; agrega una corrección por cada ejercicio que falta, también los de "Practicamos" o '
                'los que eliminaste (con "action" ELIMINA y el motivo)']
    empty = [n for n, item in enumerate(items, 1)
             if len(str(item.get('adaptation', '')).strip()) < 15 or len(str(item.get('teacher_support', '')).strip()) < 15]
    if empty:
        return [f'las correcciones por ejercicio {", ".join(map(str, empty))} no dicen qué se cambió o qué apoyo concreto '
                'prepara el docente']
    return []


def _digits(text):
    return set(re.findall(r'\d+', str(text or '')))


def problems(content, conditions, subject_code=None, expected_exercises=0):
    found = []
    steps = content.get('steps', [])
    present = set(conditions)
    if unaccented := missing_accents(content):
        found.append(f'faltan tildes en: {", ".join(unaccented[:8])}; escribe todas las palabras con sus tildes')
    found += general_problems(content)
    found += exercise_problems(content, expected_exercises)
    if needs_one_operation(conditions):
        double = [n for n, s in enumerate(steps, 1) if len(operations_in(s.get('instruction', ''))) >= 2]
        if double:
            found.append(f'los pasos {", ".join(map(str, double))} piden dos operaciones; divide cada uno en dos '
                         'pasos con una sola operación')
    limit = sentence_limit(conditions)
    if limit:
        long = long_sentences(content, limit)
        if long:
            examples = '; '.join(f'«{s}»' for s in long[:4])
            found.append(f'{len(long)} frase(s) pasan de {limit} palabras; divídelas en frases más cortas: {examples}')
    if Condition.DYSLEXIA in present:
        missing = [n for n, s in enumerate(steps, 1) if not str(s.get('keyword', '')).strip()]
        if missing:
            found.append(f'los pasos {", ".join(map(str, missing))} no tienen "keyword"')
        words = content.get('reading_words') or []
        if not (2 <= len(words) <= 8) or any('-' not in str(w.get('syllables', '')) for w in words):
            found.append('"reading_words" debe tener de 3 a 6 palabras con sus sílabas separadas por guiones')
        badly_split = [str(w.get('syllables')) for w in words if SPLIT_GROUP.search(str(w.get('syllables', '')))]
        if badly_split:
            found.append(f'sílabas mal separadas: {", ".join(badly_split)} (pr, bl, tr… van juntos; ch, ll y rr no se '
                         'separan)')
    if Condition.DYSCALCULIA in present:
        missing = [n for n, s in enumerate(steps, 1)
                   if DIGIT.search(str(s.get('instruction', ''))) and not str(s.get('concrete_support', '')).strip()]
        if missing:
            found.append(f'los pasos {", ".join(map(str, missing))} tienen números pero no "concrete_support"')
        too_many = [n for n, s in enumerate(steps, 1) if counts_too_many(s.get('concrete_support'))]
        if too_many:
            found.append(f'el apoyo concreto de los pasos {", ".join(map(str, too_many))} pide contar más de '
                         f'{MAX_COUNTABLE} objetos; para números grandes usa la tabla de valor posicional, bloques de '
                         'base 10 (centenas, decenas, unidades), la recta numérica o la calculadora')
    if Condition.ADHD in present:
        limit = MODULES[Condition.ADHD]['max_minutes']
        wrong = [n for n, s in enumerate(steps, 1) if not isinstance(s.get('minutes'), int) or not 1 <= s['minutes'] <= limit]
        if wrong:
            found.append(f'los pasos {", ".join(map(str, wrong))} deben durar de 1 a {limit} minutos ("minutes")')
        if not str(content.get('active_break', '')).strip():
            found.append('falta la pausa activa ("active_break")')
        after = content.get('break_after_step')
        if steps and not (isinstance(after, int) and 1 <= after <= len(steps)):
            found.append('"break_after_step" debe ser el número de uno de los pasos')
    if Condition.ASD in present:
        routine = content.get('routine') or {}
        if not all(str(routine.get(key, '')).strip() for key in ('first', 'then', 'last')):
            found.append('la rutina ("routine") debe tener "first", "then" y "last"')
        if not str(content.get('finish_signal', '')).strip():
            found.append('falta decir cuándo termina la actividad ("finish_signal")')
        text = _plain(' '.join(_student_texts(content)))
        figurative = [f for f in FIGURATIVE if f in text]
        if figurative:
            found.append(f'usa lenguaje figurado, reescríbelo de forma literal: {", ".join(figurative)}')
    if present & {Condition.ID_MILD, Condition.ID_MODERATE}:
        missing = [n for n, s in enumerate(steps, 1) if not str(s.get('worked_example', '')).strip()]
        if missing:
            found.append(f'los pasos {", ".join(map(str, missing))} no tienen ejemplo resuelto ("worked_example")')
        revealing = [n for n, s in enumerate(steps, 1) if reveals_answer(s)]
        if revealing:
            found.append(f'el ejemplo resuelto de los pasos {", ".join(map(str, revealing))} repite la respuesta o las '
                         'opciones del paso; usa un ejemplo con otros datos')
        if not content.get('glossary'):
            found.append('falta el glosario ("glossary") con las palabras difíciles')
    if subject_code == 'MAT' and present & {Condition.ID_MILD, Condition.ID_MODERATE}:
        big = [n for n, s in enumerate(steps, 1) if BIG_NUMBER.search(str(s.get('instruction', '')))]
        if big:
            found.append(f'los pasos {", ".join(map(str, big))} tienen números de 4 cifras o más; usa números de 1 o 2 '
                         'cifras de la misma operación (por ejemplo 65 : 7 en lugar de 6540 : 7)')
    if Condition.ID_MODERATE in present:
        limit = MODULES[Condition.ID_MODERATE]['max_steps']
        if len(steps) > limit:
            found.append(f'tiene {len(steps)} pasos; deja como máximo {limit}, solo los del objetivo esencial')
        open_steps = [n for n, s in enumerate(steps, 1) if s.get('answer_type') == 'ESPACIO']
        if open_steps:
            found.append(f'los pasos {", ".join(map(str, open_steps))} piden escribir; usa SELECCION o MARCAR')
    return found
