"""Cerebro offline de la mascota: respuestas basicas por reglas, sin API ni internet.

Contesta hora, fecha, chistes y cuentas; hace preguntas ("¿Cómo te llamás?", "¿mate o
café?"...) y se acuerda de las respuestas en memoria.json (junto a este archivo).
"""
import ast
import datetime as dt
import json
import os
import operator
import random
import re
import time
import unicodedata
import urllib.parse
import webbrowser
from pathlib import Path

from contenido import FACTS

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
APPS = {"calculadora": "calc.exe", "bloc de notas": "notepad.exe", "notepad": "notepad.exe",
        "explorador": "explorer.exe", "paint": "mspaint.exe", "youtube": "https://youtube.com",
        "gmail": "https://mail.google.com", "github": "https://github.com", "navegador": "https://google.com"}
ACTIONS = {"festeja": "party", "festejar": "party", "fiesta": "party", "fuegos": "party",
           "baila": "dance", "bailar": "dance", "dormi": "sleep", "dormite": "sleep", "saluda": "wave",
           "musica": "music", "malabares": "juggle", "programa": "code", "seguime": "follow",
           "toma cafe": "coffee"}
UNITS = {"s": 1, "m": 60, "h": 3600}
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
        self.action = None      # actividad que pidio el usuario; la ejecuta la mascota

    # ----- memoria -----
    def pick(self, key, items):
        """Elige sin repetir: hasta no usar todos, no vuelve a salir ninguno (se recuerda)."""
        seen = self.mem.setdefault("seen", {}).get(key, [])
        left = [i for i in range(len(items)) if i not in seen]
        if not left:
            seen, left = [], [i for i in range(len(items)) if not seen or i != seen[-1]]
        i = random.choice(left)
        self.mem["seen"][key] = seen + [i]
        self.save()
        return items[i]

    def tell_joke(self, items):
        """(comentario o None, planteo, remate). A veces se acuerda de que ya conto uno."""
        seen = self.mem.get("seen", {}).get("jokes", [])
        before = None
        if len(seen) >= len(items):
            before = "Uy, ya te conté todos los que sabía jaj. Arranco de nuevo 😅"
        elif seen and random.random() < 0.3:
            old = items[random.choice([i for i in seen if i < len(items)] or [0])][0]
            old = old if len(old) <= 45 else old[:45].rsplit(" ", 1)[0] + "..."
            before = random.choice([f"“{old}” Uy, este ya lo conté jaj. Vamos con otro 😄",
                                    f"Iba a contar “{old}” pero ya te lo sabés jaj. Va otro 😅"])
        setup, punch = self.pick("jokes", items)
        return before, setup, punch

    def visit(self):
        """Registra el dia de hoy y devuelve cuantos dias pasaron desde la ultima vez."""
        today, last = dt.date.today(), self.mem.get("last_day")
        self.mem["last_day"] = today.isoformat()
        self.save()
        try:
            return (today - dt.date.fromisoformat(last)).days
        except (TypeError, ValueError):
            return 0

    def due_reminders(self):
        now, items = time.time(), self.mem.get("reminders", [])
        due = [r for r in items if r["at"] <= now]
        if due:
            self.mem["reminders"] = [r for r in items if r["at"] > now]
            self.save()
        return [r["text"] for r in due]

    def remind(self, at, text):
        self.mem.setdefault("reminders", []).append({"at": at, "text": text})
        self.save()
        return f"Listo ⏰ Te aviso a las {time.strftime('%H:%M', time.localtime(at))}: {text}"

    def commands(self, raw, t):
        """Funciones (recordatorios, notas, fechas, abrir cosas...). None si no es ninguna."""
        def original(m, g):                      # recorta del texto original (conserva tildes)
            return raw[m.start(g):m.end(g)].strip(" .,:;!¡¿?")

        dur = r"(\d+)\s*(segundos?|seg|minutos?|min|horas?|hs?)\b"
        if "pomodoro" in t:
            return self.remind(time.time() + 25 * 60, "fin del pomodoro, descansá 5 minutos 🍅")
        m = re.search(r"(?:recordame|avisame|timer|temporizador|alarma)\b", t)
        if m:
            d = re.search(r"(?:en\s+|de\s+)?" + dur, t)
            h = re.search(r"a las (\d{1,2})(?:[:.h](\d{2}))?", t)
            rest = list(raw)
            for found in (m, d, h):
                if found:
                    rest[found.start():found.end()] = " " * (found.end() - found.start())
            text = re.sub(r"^(que|de|para)\s+", "", " ".join("".join(rest).split()).strip(" .,:;"), flags=re.I)
            if d:
                return self.remind(time.time() + int(d.group(1)) * UNITS[d.group(2)[0]], text or "¡se cumplió el tiempo!")
            if h and int(h.group(1)) < 24 and int(h.group(2) or 0) < 60:
                now = dt.datetime.now()
                at = now.replace(hour=int(h.group(1)), minute=int(h.group(2) or 0), second=0)
                if at <= now:
                    at += dt.timedelta(days=1)
                return self.remind(at.timestamp(), text or "es la hora que me pediste")
            return "¿Cuándo? Ej: 'recordame en 10 minutos sacar la pava' o 'recordame a las 18 llamar'."
        if re.search(r"(mis recordatorios|que recordatorios)", t):
            items = self.mem.get("reminders", [])
            return "\n".join(f"⏰ {time.strftime('%d/%m %H:%M', time.localtime(r['at']))} {r['text']}"
                             for r in items[-6:]) or "No tenés recordatorios pendientes."
        if re.search(r"(borra|borrar) (mis |las |los )?notas", t):
            self.mem["notes"] = []
            self.save()
            return "Notas borradas 🧹"
        if re.search(r"(mis notas|que anotaste|leeme las notas|ver notas)", t):
            return "\n".join("📝 " + n for n in self.mem.get("notes", [])[-6:]) or "No tenés notas todavía."
        m = re.match(r"(?:anota|anotame|nota|apunta)\b[:,]?\s*(?:que )?(.+)", t)
        if m:
            self.mem.setdefault("notes", []).append(original(m, 1))
            self.save()
            return "Anotado 📝 (decí 'mis notas' para verlas)"
        m = re.search(r"(?:mi cumple(?:anos)? es (?:el )?|naci el )(\d{1,2})\s*(?:/|de )\s*(\d{1,2}|[a-z]+)", t)
        if m:
            names = [norm(x) for x in MESES]
            mon = int(m.group(2)) if m.group(2).isdigit() else (names.index(m.group(2)) + 1 if m.group(2) in names else 0)
            try:
                dt.date(2028, mon, int(m.group(1)))
            except ValueError:
                return "Esa fecha no me cierra 🤔 Probá 'mi cumple es el 12 de marzo'."
            self.mem["birthday"] = [mon, int(m.group(1))]
            self.save()
            return f"¡Anotado! El {m.group(1)} de {MESES[mon - 1]} te festejo 🎂"
        m = re.match(r"(?:me gusta|me encanta|amo)\s+(.+)", t)
        if m and "?" not in raw:
            likes = self.mem.setdefault("likes", [])
            thing = original(m, 1)
            if thing not in likes:
                likes.append(thing)
            self.save()
            return f"¡Me lo guardo! Te gusta {thing} 🧡"
        if re.search(r"(que sabes de mi|que recordas|que te acordas|que me gusta)", t):
            mm = self.mem
            bits = [f"Te llamás {mm['name']}" if "name" in mm else "",
                    "Tu cumple es el %d de %s" % (mm["birthday"][1], MESES[mm["birthday"][0] - 1]) if "birthday" in mm else "",
                    "Te gusta: " + ", ".join(mm["likes"][-5:]) if mm.get("likes") else "",
                    f"Lenguaje favorito: {mm['lang']}" if "lang" in mm else "",
                    f"Preferís {mm['food']}" if "food" in mm else ""]
            return "\n".join(b for b in bits if b) or "Todavía no sé nada de vos. ¡Contame!"
        m = re.search(r"cuanto falta (?:para )?(.+)", t)
        if m:
            what, today = m.group(1), dt.date.today()
            table = {"navidad": (12, 25), "ano nuevo": (1, 1), "fin de ano": (12, 31),
                     "primavera": (9, 21), "cumple": tuple(self.mem.get("birthday", ()))}
            for key, md in table.items():
                if key in what:
                    if not md:
                        return "Decime tu cumple primero: 'mi cumple es el 12 de marzo'."
                    target = dt.date(today.year, *md)
                    if target < today:
                        target = dt.date(today.year + 1, *md)
                    n = (target - today).days
                    if key == "ano nuevo" and n == 1:
                        left = dt.datetime.combine(target, dt.time()) - dt.datetime.now()
                        h, mi = divmod(int(left.total_seconds()) // 60, 60)
                        return f"¡Faltan {h} h {mi} min para el año nuevo! 🎆"
                    return "¡Es hoy! 🎉" if n == 0 else f"Faltan {n} día{'s' if n > 1 else ''} 📅"
        if "moneda" in t or "cara o cruz" in t:
            return random.choice(["¡Cara! 🪙", "¡Cruz! 🪙"])
        if has(t, "dado", "dados"):
            return f"🎲 Salió un {random.randint(1, 6)}"
        m = re.search(r"numero (?:del|entre) (\d+) (?:al|y) (\d+)", t)
        if m:
            a, b = sorted((int(m.group(1)), int(m.group(2))))
            return f"🔢 {random.randint(a, b)}"
        if has(t, "dato", "curiosidad", "sabias que", "algo nuevo"):
            return "¿Sabías que...? " + self.pick("facts", FACTS)
        m = re.match(r"(?:busca|buscame|googlea)\s+(.+)", t)
        if m:
            q = original(m, 1)
            webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote(q))
            return f"Buscando '{q}' 🔎"
        m = re.match(r"(?:abri|abrir|abrime)\s+(?:el |la )?(.+)", t)
        if m:
            for key, target in APPS.items():
                if key in m.group(1):
                    try:
                        os.startfile(target)
                    except OSError:
                        return "No pude abrirlo 😕"
                    return f"Abriendo {key} 🚀"
            return "Puedo abrir: " + ", ".join(APPS)
        for word, action in ACTIONS.items():
            if re.match(re.escape(word) + r"(?!\w)", t):
                self.action = action
                return "¡Dale! 🎉" if action == "party" else "¡Voy! 😄"
        return None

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
        raw = raw.strip()
        result = self.commands(raw, t)
        if result:
            self.pending = None
            return result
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
                before, a, b = self.tell_joke(self.jokes)
                return (before + "\n" if before else "") + f"{a}\n…{b} 😄"
            return "No me acuerdo de ninguno 🙈"
        if has(t, "como te llamas", "tu nombre", "quien sos", "quien eres", "que sos", "como te dicen"):
            return "Soy Claude Pet, un mini Claude de escritorio 🧡"
        if has(t, "como me llamo", "mi nombre") and "?" in raw or has(t, "sabes mi nombre", "sabes como me llamo"):
            return f"Te llamás {name} 😉" if name else "Todavía no me dijiste tu nombre. ¿Cómo te llamás?"
        if has(t, "que podes hacer", "que sabes hacer", "ayuda", "help", "que haces", "que sabes"):
            return ("Puedo: hora, fecha, chistes, datos curiosos y cuentas\n"
                    "⏰ 'recordame en 10 min ...' · 📝 'anota ...' · 🎂 'mi cumple es el ...'\n"
                    "📅 'cuanto falta para navidad' · 🚀 'abri calculadora' · 🔎 'busca ...'\n"
                    "🎲 moneda o dado · 🎉 'festeja', 'baila', 'musica'")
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
