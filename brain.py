"""Cerebro offline de la mascota: respuestas basicas por reglas, sin API ni internet.

Contesta hora, fecha, chistes y cuentas; hace preguntas ("¿Cómo te llamás?", "¿mate o
café?"...) y se acuerda de las respuestas en memoria.json (junto a este archivo).
"""
import ast
import json
import operator
import random
import re
import time
import unicodedata
from pathlib import Path

MEMORY_FILE = Path(__file__).parent / "memoria.json"
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]

QUESTIONS = {
    "name": "¿Cómo te llamás?",
    "mood": "¿Cómo andás hoy?",
    "task": "¿En qué estás trabajando hoy?",
    "lang": "¿Qué lenguaje de programación te gusta más?",
    "food": "Pregunta seria: ¿mate o café?",
    "pet": "¿Perros o gatos?",
}
LANGS = {
    "python": "¡Python! Limpio y elegante 🐍", "javascript": "JavaScript: el rey de la web 👑",
    "typescript": "TypeScript, para dormir tranquilo sin undefined 😌", "java": "Java... el café de los lenguajes ☕",
    "c++": "C++: poder y dolor de cabeza en partes iguales 💪", "c#": "C#, muy prolijo 👌",
    "rust": "Rust: el compilador te reta pero te cuida 🦀", "go": "Go: simple y rapidito 🚀",
    "php": "PHP... ¡sigue vivo y funcionando!", "html": "HTML cuenta como lenguaje (hoy no peleo) 😄",
    "kotlin": "Kotlin, muy buena elección 👏", "swift": "Swift, elegante y veloz 🍎",
    "ruby": "Ruby, un lenguaje con mucho cariño 💎", "sql": "SQL: ¡el que nunca pasa de moda!",
}
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Mod: operator.mod, ast.FloorDiv: operator.floordiv,
       ast.Pow: operator.pow}


def norm(text):
    t = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn").strip()


def has(t, *words):
    """True si alguna palabra/frase aparece completa en el texto normalizado."""
    return any(re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", t) for w in words)


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = _eval(node.operand)
        return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        a, b = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow) and abs(b) > 100:
            raise ValueError("exponente enorme")
        return OPS[type(node.op)](a, b)
    raise ValueError("no permitido")


def calculate(text):
    """Resuelve una cuenta simple dentro del texto, o devuelve None."""
    for m in re.finditer(r"[\d(][\d+\-*/x×÷^%().,\s]*[\d)]", text):
        expr = m.group(0).strip()
        if not re.search(r"[+\-*/x×÷^%]", expr) or re.fullmatch(r"\d{1,4}-\d{1,2}-\d{1,4}", expr):
            continue
        py = expr.replace(",", ".").replace("x", "*").replace("×", "*").replace("÷", "/").replace("^", "**")
        try:
            v = _eval(ast.parse(py, mode="eval"))
        except Exception:
            continue
        v = int(v) if float(v).is_integer() else round(v, 4)
        return f"{expr} = {v}"
    return None


class Brain:
    def __init__(self, jokes=()):
        self.jokes = list(jokes)
        self.mem = {}
        try:
            self.mem = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
        self.pending = None
        self.asked = set()
        self.fallbacks = 0

    def save(self):
        try:
            MEMORY_FILE.write_text(json.dumps(self.mem, ensure_ascii=False, indent=1), encoding="utf-8")
        except Exception:
            pass

    # ----- saludos y preguntas -----
    @staticmethod
    def time_greeting():
        h = time.localtime().tm_hour
        return "¡Buen día" if 5 <= h < 12 else "¡Buenas tardes" if 12 <= h < 20 else "¡Buenas noches"

    def opening(self):
        name = self.mem.get("name")
        hi = self.time_greeting() + (f", {name}!" if name else "!")
        return self.with_question(hi + " Soy tu mini Claude. Preguntame hora, fecha, un chiste, una cuenta... o charlemos.", 1.0)

    def next_question(self):
        today = time.strftime("%Y-%m-%d")
        todo = []
        if "name" not in self.mem:
            todo.append("name")
        if self.mem.get("mood_day") != today:
            todo.append("mood")
        todo += [k for k in ("task", "lang", "food", "pet") if k not in self.mem]
        todo = [k for k in todo if k not in self.asked]
        if not todo:
            return None
        return todo[0] if todo[0] in ("name", "mood") else random.choice(todo)

    def with_question(self, text, p):
        if random.random() <= p:
            q = self.next_question()
            if q:
                self.asked.add(q)
                self.pending = q
                return f"{text}\n{QUESTIONS[q]}"
        return text

    def answer_pending(self, raw, t):
        key, self.pending = self.pending, None
        if key == "name":
            m = re.search(r"(?:me llamo|mi nombre es|soy|me dicen|decime)\s+([a-záéíóúñü]+)", raw, re.I)
            word = (m.group(1) if m else raw.split()[0] if raw.split() else "").strip(".,!¡¿?")
            if not word or len(raw.split()) > 5:
                return None
            self.mem["name"] = word.capitalize()
            self.save()
            return f"¡Un gusto, {self.mem['name']}! 🧡"
        if key == "mood":
            self.mem["mood_day"] = time.strftime("%Y-%m-%d")
            self.save()
            if has(t, "mal", "cansado", "cansada", "triste", "estresado", "estresada", "agotado", "agotada", "fatal", "pesimo", "horrible"):
                return "Uf, ánimo 💪 Un descanso y un mate ayudan. Acá estoy para lo que quieras."
            if has(t, "bien", "genial", "joya", "contento", "contenta", "feliz", "excelente", "barbaro", "de diez", "piola", "re bien"):
                return "¡Qué bueno! Así da gusto 😄"
            return "Bueno, ahí vamos 😅"
        if key == "task":
            self.mem["task"] = raw[:60]
            self.save()
            return "¡Qué bueno! Mucha suerte con eso 💪"
        if key == "lang":
            for lang, comment in LANGS.items():
                if has(t, lang):
                    self.mem["lang"] = lang
                    self.save()
                    return comment
            self.mem["lang"] = raw[:30]
            self.save()
            return "Mmm, ese no lo conozco bien. ¡Está bueno que me cuentes!"
        if key == "food":
            if has(t, "mate"):
                self.mem["food"] = "mate"
                self.save()
                return "¡Un clásico! 🧉"
            if has(t, "cafe"):
                self.mem["food"] = "café"
                self.save()
                return "Café ☕ combustible oficial de programadores."
            if has(t, "te", "ninguno", "los dos", "ambos"):
                self.mem["food"] = raw[:20]
                self.save()
                return "Anotado 📝"
            return None
        if key == "pet":
            if has(t, "perro", "perros"):
                self.mem["pet"] = "perros"
                self.save()
                return "¡Perros! Leales y juguetones 🐶"
            if has(t, "gato", "gatos"):
                self.mem["pet"] = "gatos"
                self.save()
                return "¡Gatos! Elegantes e independientes 🐱"
            if has(t, "ambos", "los dos", "ninguno"):
                self.mem["pet"] = raw[:20]
                self.save()
                return "Anotado 📝"
            return None
        return None

    # ----- respuesta principal -----
    def respond(self, raw):
        t = norm(raw)
        if not t:
            return "¿Me dijiste algo? 👀"
        if self.pending and has(t, "hora", "fecha", "chiste", "gracias", "chau", "adios", "calcula",
                                "cuanto es", "quien sos", "que podes hacer", "ayuda", "hola"):
            self.pending = None
        if self.pending:
            if has(t, "no se", "paso", "no quiero", "no importa"):
                self.pending = None
                return "Sin problema, seguimos 😉"
            if "?" not in raw or self.pending == "name":
                ans = self.answer_pending(raw, t)
                if ans:
                    return self.with_question(ans, 0.6)
            else:
                self.pending = None

        name = self.mem.get("name")
        if has(t, "hola", "buenas", "buen dia", "buenos dias", "buenas tardes", "buenas noches", "hey", "ey", "holi"):
            return self.with_question(f"{self.time_greeting()}{', ' + name if name else ''}! 😊", 0.5)
        if has(t, "hora"):
            return time.strftime("Son las %H:%M ⏰")
        if has(t, "fecha", "dia es hoy", "que dia", "dia de hoy"):
            n = time.localtime()
            return f"Hoy es {DIAS[n.tm_wday]} {n.tm_mday} de {MESES[n.tm_mon - 1]} de {n.tm_year} 📅"
        if has(t, "chiste", "chistes", "hace reir", "haceme reir", "algo gracioso"):
            if self.jokes:
                a, b = random.choice(self.jokes)
                return f"{a}\n…{b} 😄"
            return "No me acuerdo de ninguno 🙈"
        if has(t, "como te llamas", "tu nombre", "quien sos", "quien eres", "que sos", "como te dicen"):
            return "Soy Claude Pet, un mini Claude de escritorio 🧡"
        if has(t, "como me llamo", "mi nombre") and "?" in raw or has(t, "sabes mi nombre", "sabes como me llamo"):
            return f"Te llamás {name} 😉" if name else "Todavía no me dijiste tu nombre. ¿Cómo te llamás?"
        if has(t, "que podes hacer", "que sabes hacer", "ayuda", "help", "que haces", "que sabes"):
            return ("Puedo: decirte la hora y la fecha ⏰, contar chistes 😄, resolver cuentas (ej: 12*7), "
                    "charlar y hacerte preguntas. Y caminar sobre tus ventanas 🐾")
        if has(t, "como estas", "como andas", "como va", "que tal", "todo bien"):
            return self.with_question("¡Muy bien! Paseando por tus ventanas 😎", 0.6)
        if has(t, "gracias", "gracias!", "grax", "thanks"):
            return random.choice(["¡De nada! 🧡", "¡Para eso estoy!", "Un placer 😊"])
        if has(t, "chau", "adios", "nos vemos", "hasta luego", "bye", "me voy"):
            return random.choice(["¡Chau! Acá voy a estar 👋", "¡Nos vemos! 🧡", "Hasta luego 👋"])
        if has(t, "te quiero", "te amo", "sos genial", "sos lo mas", "buen trabajo", "que groso", "groso"):
            return "¡Aww, gracias! 🥹🧡"
        if has(t, "sos real", "sos una ia", "sos claude", "sos inteligente", "sos de verdad"):
            return ("Soy una mascota con respuestas básicas hechas a mano: no soy el Claude real, "
                    "pero hago mi mejor esfuerzo 🐾")
        if has(t, "mate"):
            return "¡Un mate no se le niega a nadie! 🧉"
        for lang, comment in LANGS.items():
            if has(t, lang):
                return comment
        if has(t, "cuanto es", "calcula", "calcular", "cuanto da", "resultado de") or re.search(r"\d\s*[+\-*/x×÷^]\s*\d", raw):
            res = calculate(raw)
            if res:
                return res + " 🧮"
            return "No pude con esa cuenta 🤔 Probá algo como 12*7 o (5+3)/2."
        if has(t, "recorda", "que te dije", "que sabes de mi"):
            bits = [f"te llamás {self.mem['name']}" if "name" in self.mem else None,
                    f"te gusta {self.mem['lang']}" if "lang" in self.mem else None,
                    f"preferís {self.mem['food']}" if "food" in self.mem else None]
            bits = [b for b in bits if b]
            return ("Sé que " + ", ".join(bits) + " 😉") if bits else "Todavía no sé nada de vos. ¡Preguntame!"

        self.fallbacks += 1
        base = random.choice(["No entendí eso 🤔", "Mmm, eso me supera 😅", "Esa no me la sé 🙈"])
        q = self.next_question()
        if q and self.fallbacks % 2 == 0:
            return self.with_question(base, 1.0)
        return base + " Probá con: hora, fecha, chiste, una cuenta (12*7) o contame algo."
