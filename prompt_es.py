"""Prompt Lint ES: Prompt Lint for prompts written in Spanish. Same colours, same engine, its own word lists.

Spanish needs three things English does not:
- people type accents or skip them, so every vowel matches both ways: "función" and "funcion", "arréglalo" and "arreglalo"
- accented letters are part of a word, so "error" is not found inside "errór" and a phrase never stops at an "ó"
- the lists carry both tú and vos forms where they differ by more than an accent: "hazlo" and "hacelo"

Write the lists lower case and without accents, but keep the ñ: "año" and "ano" are different words.
"""
import shutil
from prompt import *

ACCENTS = dict(a='á', e='é', i='í', o='ó', u='úü')
EXTRA = 'áéíóúüñ' + 'áéíóúüñ'.upper()


class PromptES(Prompt):
    chars, word = CHARS + list(EXTRA + '¿¡«»'), ALNUM_ + EXTRA

    def sets(self, phrase): return [s + ''.join(x + x.upper() for x in ACCENTS.get(s[0], '')) for s in super().sets(phrase)]

    def save(self, features):
        """Join neighbouring highlights: without this, thin lines show between letters, most of all in dark mode.

        Each background reaches under the next letter, but only when that letter is highlighted too, so it never covers a comma.
        """
        for t in self.tones:
            bg, ink = TONE[t]
            if not bg: continue
            plain = [f'{self.g(c)}.{t}' for c in self.chars]
            for c in self.chars:
                g = self.g(c); w = self.width(g); drawn = [(g, ink)] if c != ' ' else []
                self.color(f'{g}.{t}.joined', w, [(rect(-1, -215, w + 91, 1130), bg)] + drawn, plain=[x[0] for x in drawn])
            features += f"lookup join_{t} {{\n lookupflag IgnoreMarks;\n sub {cls(plain)}' {cls(plain)} by {cls(p + '.joined' for p in plain)};\n}} join_{t};\n"
        super().save(features)

    def drop(self, phrases, flag, unless=(), left=None, right=None):
        """Like the English one, but words that cancel a phrase from the left are checked once per flag, not once per phrase.

        That keeps the font inside OpenType's size limit, and lets "o " mean the word "o" and not the end of "tono ".
        """
        before = sorted((a for a, b in unless if a and not b), key=len, reverse=True)
        super().drop(phrases, flag, [(a, b) for a, b in unless if not (a and not b)], left, right)
        if not before: return
        dead = self.flag('dead'); firsts = self.any(dict.fromkeys(c for p in phrases for c in self.sets(p)[0])); rules_ = ''
        for word in before:
            here = ' '.join(self.any(x) for x in self.sets(word)) + f" {firsts} {flag}'"
            rules_ += f' ignore sub {self.any(self.word)} {here};\n sub {here} by {dead};\n'
        self.i += 1; self.fea += f'lookup n{self.i} {{\n lookupflag UseMarkFilteringSet [{flag}];\n{rules_}}} n{self.i};\n'

    def mark(self, seqs, tone, unless=(), left=None, right=None, never=()):
        fold = lambda s: self.sets(s) if isinstance(s, str) else s
        super().mark([fold(s) for s in seqs], tone, [(fold(a), fold(b)) for a, b in unless], self.word if left is None else left, self.word if right is None else right, never)


def words(text): return [w for w in text.strip().replace('\n', '|').split('|') if w]


VAGUE = words('''bonito|bonita|bonitos|bonitas|lindo|linda|lindos|lindas|chevere|genial|bacano|bacana|copado|copada|chido|chida|guay|moderno|moderna|modernos|modernas|elegante|llamativo|llamativa|atractivo|atractiva|agradable
mas pro|mas profesional|mas limpio|mas limpia|mas dinamico|mas dinamica|mas rapido|mas rapida|mas divertido|mas divertida|mas facil de usar|intuitivo|intuitiva|robusto|robusta|amigable|amigables|facil de usar
hazlo mejor|hacelo mejor|hazlo bien|hacelo bien|que se vea bien|que se vea mejor|que quede bien|que quede mejor|que funcione bien|que funcione mejor|se ve raro|se ve rara|se ve feo|se ve fea|se ve mal|que tenga sentido|que impacte|que destaque
cosas|cosa|algun tipo de|alguna forma de|de alguna manera|de alguna forma|etc|etcetera|y demas|y todo eso|y esas cosas|y cosas asi|o algo asi|o algo por el estilo|o lo que sea|unos cuantos|unas cuantas|algunos|algunas|varios|varias|un par de|un poco|un poquito|un monton de
si es necesario|si hace falta|de ser necesario|en caso necesario|segun corresponda|segun sea necesario|cuando corresponda|como corresponda|adecuado|adecuada|adecuadamente|apropiado|apropiada|apropiadamente|correctamente|razonable
alta calidad|buena calidad|buenas practicas|mejores practicas|interesante|interesantes|lo antes posible|cuanto antes|pronto|mejora|mejorar|mejoralo|optimiza|optimizar|optimizalo|quizas|tal vez|capaz que|no tan|no muy''')
MORE_THAN = [('', ' que')]
NOT_VAGUE = {
    'mas rapido': MORE_THAN, 'mas rapida': MORE_THAN, 'mas limpio': MORE_THAN, 'mas limpia': MORE_THAN, 'mas facil de usar': MORE_THAN,
    'cosas': [('internet de las ', '')], 'cosa': [('otra ', '')], 'algunos': [('', ' de ')], 'algunas': [('', ' de ')], 'pronto': [('de ', ''), ('tan ', ''), ('hasta ', '')],
}

MISSING = words('''el bug|ese bug|este bug|el error|ese error|este error|el problema|ese problema|este problema|el fallo|ese fallo|este fallo|la falla|esa falla|esta falla
hay un error|hay un bug|hay un problema|hay un fallo|me da error|me da un error|da error|tira error|tira un error|me tira error|sale un error|me sale un error|me sale error
arreglalo|arreglala|arreglame esto|arreglame eso|arregla esto|arregla eso|corrigelo|corrigela|corregilo|corregila|corrige esto|corrige eso|corregi esto|corregi eso
no funciona|no me funciona|no anda|no me anda|no sirve|no me sirve|dejo de funcionar|dejo de andar|se rompio|se cae|falla todo|esta roto|esta rota|algo anda mal|algo esta mal|algo salio mal
como antes|igual que antes|como la otra vez|como la ultima vez|como te dije|como ya te dije|como hablamos|como quedamos|lo de siempre|lo mismo de antes|lo de antes|tu ya sabes|vos ya sabes|ya sabes que
el otro archivo|este archivo|ese archivo|esta funcion|esa funcion|este componente|ese componente|este codigo|ese codigo''')
# Only at the start of a line: "mejora esto" on its own needs an answer, "traduce esto que escribí" goes on to give one.
MISSING_START = [f'{v} {o}' for v in 'haz hace cambia mejora actualiza reescribe reescribi resume resumi explica explicame traduce traduci termina rehaz rehace acorta edita revisa verifica refactoriza'.split() for o in ('esto', 'eso')]
MISSING_START += 'mejoralo mejorala cambialo cambiala actualizalo actualizala refactorizalo terminalo terminala rehazlo rehacelo deshazlo deshacelo resumelo resumilo traducelo traducilo explicalo revisalo'.split()
# "el problema de memoria" and "el error que sale al abrir" already say which one.
NOT_MISSING = [('', f' {w} ') for w in 'de del que en al con entre donde es'.split()]
CONTEXT = words('porque|ya que|debido a|cuando|despues de|al hacer|al abrir|en vez de|en lugar de|deberia|deberian|tendria que|esperaba|se espera|adjunto|adjunta|adjunte|linea')

NO = [(n, '') for n in ('no ', 'no me ', 'no lo ', 'no sea ', 'no seas ', 'no quiero ', 'no uses ', 'no escribas ', 'no hagas ', 'no agregues ', 'no pongas ', 'sin ', 'nunca ', 'ni ', 'tampoco ', 'nada ', 'nada de ', 'evita ', 'menos ', 'poco ')]
EITHER = [(p, '') for p in ('muy poco ', 'demasiado ', 'o ', 'u ')] + [('', [' ', 'oOuU', ' '])]
FIGHTS = [
    ('se breve|breve|breves|brevemente|se conciso|conciso|concisa|en una frase|en una oracion|en un parrafo|en una linea|en pocas palabras|hazlo corto|hacelo corto|respuesta corta|resumido|resumida|cortito|cortita|tldr', 'en detalle|con detalle|a detalle|al detalle|con lujo de detalle|con todos los detalles|detallado|detallada|detalladamente|exhaustivo|exhaustiva|explica todo|explicame todo|a fondo|en profundidad|extenso|extensa'),
    ('minimalista|minimo y simple|hazlo simple|hacelo simple|diseño simple|algo simple|algo sencillo', 'recargado|recargada|ostentoso|ostentosa|maximalista|todas las funciones|complejo|compleja|elaborado|elaborada|sofisticado|sofisticada'),
    ('formal|tono profesional|tono serio', 'informal|casual|coloquial|gracioso|graciosa|divertido|divertida|chistoso|chistosa|tono relajado|con jerga'),
    ('no cambies nada|no toques nada|no modifiques nada|no cambies el codigo|no toques el codigo|no modifiques el codigo|sin cambiar nada|sin tocar nada|deja todo como esta|deja todo igual', 'reescribe|reescribi|reescribelo|reescribilo|refactoriza|refactorizalo|rediseña|rediseñalo|desde cero|empieza de nuevo|empeza de nuevo'),
    ('solo lectura|no edites|no modifiques archivos|solo revisa|solo analiza|solo mira', 'arreglalo|arreglalos|corrigelo|corrigelos|corregilo|implementalo|aplica los cambios|haz los cambios|hace los cambios'),
    ('sin codigo|no escribas codigo|no hagas codigo|solo explica|solo explicame|solo el plan|solo planifica|solo planea', 'escribe el codigo|escribi el codigo|implementalo|programalo|codealo'),
    ('no crees archivos|no crees ningun archivo|sin crear archivos', 'crea un archivo|crea un nuevo archivo'),
    ('no borres nada|no elimines nada|sin borrar nada', 'borra todo|borra todos|borra todas|elimina todo|elimina todos|elimina todas'),
    ('no hagas commit|no hagas commits|no commitees|sin commit|sin commitear', 'haz commit|haz un commit|hace commit|hace un commit|commitea|commitealo'),
    ('no hagas push|no pushees|sin push|sin pushear|no lo subas', 'haz push|hace push|pushealo|subelo a github|subilo a github'),
    ('sin dependencias|sin librerias|sin bibliotecas|sin frameworks|sin paquetes|cero dependencias|no instales nada|javascript puro|js puro', 'usa react|usa tailwind|usa vue|usa lodash|usa axios|usa bootstrap|usa jquery|con react|con tailwind|con bootstrap|npm install|pip install|instala'),
    ('no busques|sin buscar en internet|sin internet', 'busca en internet|busca en la web|busca en google|buscalo en internet'),
    ('no preguntes|no me preguntes|sin preguntar|sin preguntas|sin preguntarme', 'preguntame|hazme preguntas|haceme preguntas|pregunta antes|pregunta primero|consultame|avisame antes'),
    ('lo antes posible|cuanto antes|lo mas rapido posible|es urgente|rapidito', 'tomate tu tiempo|tomate el tiempo|sin apuro|sin prisa|no hay apuro|no hay prisa|con calma'),
    ('texto plano|sin markdown|sin formato|sin listas|sin viñetas', 'usa markdown|usa viñetas|con viñetas|en una tabla|en forma de tabla|en forma de lista|en una lista|con titulos'),
    ('solo json|solo el json|solo el codigo|solo codigo|sin explicaciones|sin explicacion|sin explicar|no expliques|no me expliques', 'explica|explicame|explicalo|explicamelo|explicando|paso a paso|muestra tu razonamiento'),
    ('sin comentarios|no agregues comentarios|no pongas comentarios', 'agrega comentarios|agregale comentarios|con comentarios|comenta el codigo|comenta cada'),
    ('sin emojis|sin emoji|no uses emojis', 'usa emojis|agrega emojis|pon emojis|con emojis|muchos emojis'),
    ('responde en ingles|respondeme en ingles|contesta en ingles|escribelo en ingles|escribilo en ingles', 'responde en español|respondeme en español|contesta en español|escribelo en español|escribilo en español'),
    ('para principiantes|para un principiante|para novatos|como si tuviera 5 años|como si tuviera cinco años|como a un niño', 'para expertos|para un experto|nivel avanzado|nivel experto|soy experto|soy experta'),
    ('sin tests|sin pruebas|sin test|no escribas tests|no hagas tests|no agregues tests', 'escribe tests|escribi tests|agrega tests|agregale tests|con tests|con pruebas|tests unitarios|pruebas unitarias'),
    ('un solo archivo|un unico archivo|en un archivo', 'varios archivos|archivos separados|multiples archivos'),
    ('una sola pagina|una unica pagina', 'varias paginas|multiples paginas'),
    ('sin animaciones|sin animacion', 'agrega animaciones|agregale animaciones|con animaciones|muchas animaciones|animalo'),
    ('sin imagenes|sin fotos', 'agrega imagenes|agregale imagenes|con imagenes|con fotos'),
]
# "puedes" alone is often permission ("puedes usar React"), so only the question forms count as filler.
FILLER = words('''por favor|porfa|porfis|porfavor|plis|gracias|muchas gracias|gracias de antemano|de antemano|podrias|me podrias|¿puedes|¿podes|¿me puedes|¿me podes|me ayudas a|serias tan amable de
quiero que|quisiera que|necesito que|me gustaria que|te pido que|basicamente|realmente|simplemente|literalmente|la verdad|o sea|si puedes|si podes|si es posible|respira hondo|de clase mundial''')

SPANISH = dict(
    vague=VAGUE, not_vague=NOT_VAGUE, filler=FILLER, fights=FIGHTS, no=NO, not_a=[('no ', ''), ('no tan ', ''), ('no muy ', ''), ('no sea ', ''), ('menos ', '')],
    either=EITHER, missing=MISSING, missing_start=MISSING_START, not_missing=NOT_MISSING, context=CONTEXT, context_marks=[':', '"', '«', '`', '://', '@'])


if __name__ == '__main__':
    prompt(PromptES('Prompt Lint ES'), SPANISH)
    shutil.copy('fonts/PromptLintES.woff2', 'extension/')  # the browser extension carries its own copy
    print('built prompt_es')
