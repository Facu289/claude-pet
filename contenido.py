"""Textos de la mascota (chistes, datos, frases) y calendario de fechas especiales."""
import datetime as dt

JOKES = [
    ("¿Por qué los programadores confunden Halloween con Navidad?", "Porque OCT 31 == DEC 25."),
    ("¿Cuántos programadores hacen falta para cambiar una bombita?", "Ninguno, es un problema de hardware."),
    ("Un SQL entra a un bar, ve dos mesas y pregunta...", "¿Puedo unirme?"),
    ("¿Qué le dice un bit a otro bit?", "Nos vemos en el bus."),
    ("Hay 10 tipos de personas.", "Las que entienden binario y las que no."),
    ("¿Por qué los desarrolladores odian la naturaleza?", "Demasiados bugs."),
    ("Le dicen al programador: 'comprá pan, y si hay huevos traé 6'.", "Volvió con 6 panes: había huevos."),
    ("Me dijeron que Git es fácil.", "Después del push --force me quedé sin amigos."),
    ("¿Qué le dice un String a otro String?", "Concatenemos."),
    ("¿Cuál es el colmo de un programador argentino?", "Que se le cuelgue el mate."),
    ("Mi código no tiene bugs.", "Solo tiene features inesperadas."),
    ("Dos bytes se encuentran. Uno dice: 'te noto raro'.", "'Es que tengo un bit de más'."),
    ("¿Cómo se despiden los químicos?", "Ácido un placer."),
    ("¿Qué le dice una pared a otra?", "Nos vemos en la esquina."),
    ("¿Qué hace una abeja en el gimnasio?", "Zum-ba."),
    ("¿Por qué el libro de matemática estaba triste?", "Tenía demasiados problemas."),
    ("¿Cómo se dice pañuelo en japonés?", "Saka-moko."),
    ("¿Qué le dijo el cero al ocho?", "Lindo cinturón."),
    ("¿Cuál es el último animal que subió al arca?", "El del-fin."),
    ("¿Qué le dice un jardinero a otro?", "Disfrutemos mientras podamos."),
    ("¿Por qué las focas miran siempre para arriba?", "Porque ahí están los focos."),
    ("¿Qué le dice una iguana a su hermana gemela?", "Somos iguanitas."),
    ("¿Cómo se llama el campeón japonés de buceo?", "Tokofondo."),
    ("¿Qué le dice un semáforo a otro?", "No me mires, me estoy cambiando."),
    ("¿Cuál es el colmo de un electricista?", "Que su señora se llame Luz y los hijos le sigan la corriente."),
    ("¿Qué le dijo la cuchara a la gelatina?", "No tiembles, cobarde."),
    ("El chacarero miraba el cielo y decía: 'va a llover'.", "Lo dijo 40 días seguidos, y un día acertó."),
    ("¿Cuál es el colmo de un agricultor?", "Que lo dejen plantado."),
    ("¿Qué le dice un choclo a otro choclo?", "¡Qué grano más grande tenés!"),
    ("¿Por qué el espantapájaros ganó un premio?", "Porque sobresalía en su campo."),
    ("¿Qué hace un tractor en la biblioteca?", "Busca cultura... y agricultura."),
    ("¿Cuál es el santo de la fruta?", "San Día."),
    ("Mi contraseña es 'incorrecta'.", "Así, si la olvido, la compu me la recuerda."),
    ("¿Por qué el programador dejó su trabajo?", "Porque no conseguía arrays (a raise)."),
    ("Un programador va a dormir y pone dos vasos en la mesa de luz.", "Uno con agua, y otro vacío por si no tiene sed."),
    ("¿Qué le dice el 1 al 10?", "Para ser como yo, tenés que ser sincero."),
    ("¿Cómo organizan una fiesta en el espacio?", "Planean-do."),
    ("¿Qué le dice un año al otro el 31 de diciembre?", "Te paso la posta, no la rompas."),
    ("Mi propósito para este año es cumplir los del año pasado.", "Que eran los del anterior."),
    ("El 31 le pedí un deseo al reloj.", "Me dijo que le dé tiempo."),
]

FACTS = [
    "El primer 'bug' con un insecto anotado fue una polilla en la computadora Mark II, en 1947.",
    "Python se llama así por el grupo de comedia Monty Python, no por la serpiente.",
    "Ada Lovelace publicó en 1843 lo que se considera el primer programa.",
    "El primer mouse, de Douglas Engelbart, tenía la carcasa de madera.",
    "Los pulpos tienen tres corazones.",
    "En Venus un día dura más que un año.",
    "La luz del Sol tarda unos 8 minutos en llegar a la Tierra.",
    "La miel bien guardada prácticamente no se echa a perder.",
    "Botánicamente, la banana es una baya y la frutilla no.",
    "La soja toma nitrógeno del aire gracias a bacterias que viven en sus nódulos.",
    "La mazorca de maíz casi siempre tiene un número par de hileras.",
    "El girasol joven sigue al sol; cuando florece queda mirando al este.",
    "Los flamencos son rosados por los pigmentos de lo que comen.",
    "Las nutrias marinas duermen tomadas de las patas para no separarse.",
    "El corazón de un colibrí puede latir más de mil veces por minuto.",
    "Git lo creó Linus Torvalds en 2005, para desarrollar Linux.",
    "Un año tiene unos 365,24 días: por eso existen los bisiestos. 2028 será uno.",
]

QUIPS = {
    "morning": ["¿ya desayunaste?", "hoy puede ser un gran día ✨", "estiro las patitas", "arranquemos tranqui"],
    "afternoon": ["¿tomaste agua? 💧", "parpadeá un poco, descansá la vista 👀", "enderezá la espalda 😉",
                  "¿seguimos?", "*mira alrededor*"],
    "night": ["¿falta mucho para cortar?", "guardá lo que estás haciendo 💾", "qué noche linda 🌙",
              "me está dando sueño"],
}

# (mes, dia): (mensaje, con_fiesta)
SPECIAL = {
    (1, 1): ("¡FELIZ AÑO NUEVO! 🎆 Que sea un gran año", True),
    (1, 6): ("¡Día de Reyes! 👑 ¿Dejaste el pastito?", False),
    (2, 14): ("Feliz San Valentín 💘", False),
    (3, 8): ("8 de marzo: Día de la Mujer 💜", False),
    (3, 14): ("¡Día de π! 3,14159... 🥧", False),
    (3, 24): ("24 de marzo: Día de la Memoria", False),
    (4, 2): ("2 de abril: recordamos a los héroes de Malvinas", False),
    (5, 1): ("¡Feliz Día del Trabajador! Hoy aflojá un poco", False),
    (5, 25): ("¡Viva la Patria! 🇦🇷 25 de Mayo", True),
    (6, 20): ("Día de la Bandera 🇦🇷", False),
    (7, 9): ("¡9 de Julio, Día de la Independencia! 🇦🇷", True),
    (7, 20): ("¡Feliz Día del Amigo! 🤗", True),
    (8, 6): ("¡Feliz Día del Ingeniero Agrónomo! 🌱", True),
    (9, 13): ("¡Feliz Día del Programador! 💻", True),
    (9, 21): ("¡Llegó la primavera! 🌸", True),
    (10, 31): ("¡Feliz Halloween! 🎃", False),
    (12, 8): ("8 de diciembre: ¿armaste el arbolito? 🎄", False),
    (12, 24): ("¡Nochebuena! 🎄✨", True),
    (12, 25): ("¡Feliz Navidad! 🎅🎁", True),
    (12, 31): ("¡Último día del año! 🥂 Esta noche festejamos", True),
}


def today_event(birthday=None, name=None, today=None):
    """(mensaje, con_fiesta) del dia, o None. birthday = [mes, dia]."""
    d = today or dt.date.today()
    if birthday and (d.month, d.day) == tuple(birthday):
        return (f"¡¡FELIZ CUMPLE{', ' + name if name else ''}!! 🎂🎉", True)
    return SPECIAL.get((d.month, d.day))
