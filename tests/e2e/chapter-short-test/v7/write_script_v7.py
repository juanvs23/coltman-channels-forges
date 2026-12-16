#!/usr/bin/env python3
"""Generate segmented-v7.yaml + lines-v7.yaml (myth-sell-first-v7, T2).

Sell-first structure (operator verdict 2026-12-15 + invitational-turn
refinement): LA LEYENDA prologue narrates the vampiresa legend straight
(no per-line «es un cuento» hedges) -> bridge (first document crack) ->
LOS DOCUMENTOS (Thurzó order, ~300 declarations/no prior complaint, raid
29 Dec 1610, confessions 36–51 as testimony contents, Bytča 80 charged /
she absent, bath absent 1610–11 + first print 1729 settled straight) ->
LA HIPÓTESIS payoff (palatine, conspiracy attributed+disputed both ways,
650 second-hand register + later motifs named as false data) -> CLOSE
open question as invitational turn (monster of the tales / product of
her world / something in between — viewer decides) + CTA.

DOCUMENTOS/HIPÓTESIS lines adapt tests/e2e/full-chapter-bathory/
segmented.yaml (claims resolve to its source_index, copied below);
prologue lines are new straight-legend writing (no record claim).
Validates: no digits in texts, ramp Δ≤0.25 + bridge rule, caps
(angry≤0.4, sad≤0.3), estimate by segmenter formula (198 wpm).
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
OUT = ROOT / "tests/e2e/chapter-short-test"
sys.path.insert(0, str(ROOT / "tools"))

FULL = yaml.safe_load((ROOT / "tests/e2e/full-chapter-bathory/segmented.yaml").read_text(encoding="utf-8"))
IDX = FULL["source_index"]
KEEP = ["c-650", "c-registro-vacio", "c-queja", "c-investigacion", "c-declaraciones",
        "c-redada", "c-viva", "c-cuatro", "c-tortura", "c-confesiones", "c-bytca",
        "c-80", "c-ausente", "c-encierro", "c-muerte", "c-1729", "c-sin-bano1610",
        "c-conspiracion", "c-record", "c-thurzo-encargo", "c-testigo-herida"]

# shots (builder scene = consecutive identical shot)
A = "Retrato en sombra de condesa de 1610 a la luz de velas en salón de piedra, silueta seductora y terrible junto a cortina roja oscura, rostro entre penumbra, sin texto legible"
B = "Patio interior de castillo de piedra de 1610 bajo luna llena, torres y murallas altas sobre el valle, niebla baja, una sola ventana encendida, camino oscuro entre pinos"
C = "Pasillo de castillo de piedra de 1610 a la luz de velas con camas vacías junto a las puertas y hatillos en el suelo, criadas vistas desde atrás a lo lejos, sin rostros visibles"
D = "Cocina de aldea de 1610 junto a hogar encendido, mujer amasando en mesa de madera mientras dos vecinos escuchan en voz baja junto al fuego"
E = "Manuscrito antiguo abierto sobre mesa de madera junto a vela y cortina roja oscura, sello de cera roja junto al pliego, letra ilegible de tinta ferrosa, luz de luna en ventana alta de piedra"
F = "Mesa de notario de 1610 con pliegos, pluma, tintero y sello de cera roja junto a vela, letra ilegible sobre el papel, sala de piedra con luz baja"
G = "Puerta de castillo de piedra de 1610 en noche de invierno con hombres armados entrando por el patio con antorchas, sin violencia en cuadro"
H = "Sala fría de tribunal en enero de 1611 con mesa grande, acta con sello de cera roja y silla vacía, ventana alta con luz baja"
I = "Estantería de libros viejos de lomo de cuero y pluma con tintero sobre mesa de estudio a la luz de vela, grabado antiguo en la pared sin texto legible"
J = "Testigo sentada en el banco de la mesa de declaraciones de 1611, mano levantada junto a una silla vacía, luz baja de vela en sala de piedra"
K = "Castillo silencioso de piedra al anochecer sobre pueblo dormido, ventana alta sin luz, puerta cerrada, niebla baja entre colinas"

def EMO(axis, i):
    return {"emotion": axis, "intensity": i} if axis else None

def M(t, m):
    return {"type": t, "mood": m}

L = []
def add(scene, text, emo, mus, shot, banner=None, ticker=None, claims=None, gap=None, pause=800):
    L.append(dict(scene=scene, text=text, voice="narration", speaker=None,
                  pause_after_ms=pause, emotion=emo, music=mus,
                  visual={"shot": shot,
                          **({"banner": banner} if banner else {}),
                          **({"ticker": ticker} if ticker else {})},
                  claims=claims or [], gap=gap, cta=None))

# ---- LA LEYENDA: prologue sells straight (no per-line hedges) ----
M0 = M("suspense-dark", "la vampiresa de Čachtice, de noche")
B0 = {"title": "LA LEYENDA", "date": "1610", "key_point": "la vampiresa tal como la contó el valle"}
T0 = [{"date": "1610", "text": "una condesa hermosa y terrible en su castillo"},
      {"date": "1610", "text": "muchachas que llegaban y no volvían"}]
add("hook", "Sobre una colina negra se alza el castillo de Čachtice. De noche, una sola ventana arde, y el valle entero baja la voz.", None, M0, A, B0, T0, pause=1000)
add("hook", "Allí vive una condesa hermosa y terrible. Elisabeth Báthory, la señora a la que nadie mira de frente sin bajar los ojos.", None, M0, A)
add("hook", "Su belleza no se apaga con los años. Años de guerras, años de viudez, y su rostro sigue joven a la luz de las velas.", None, M0, A)
add("hook", "Teme el paso del tiempo más que a ningún ejército. Teme perder la juventud, y por esa juventud haría cualquier cosa.", None, M0, A)
add("hook", "Las muchachas de las aldeas conocen su nombre. Unas sueñan con servir en la gran casa; otras esconden a sus hijas cuando pasa el recado.", None, M0, A)
add("hook", "Porque en Čachtice la puerta se abre de noche. Y lo que entra buscando trabajo, comida y techo, a veces no vuelve a salir.", None, M0, A, pause=1000)

M1 = M("suspense-dark", "el castillo obedece a la condesa")
B1 = {"title": "El castillo de noche", "date": "1610", "key_point": "una señora joven para siempre, más temida cada invierno"}
T1 = [{"date": "1610", "text": "la condesa nunca envejece a la luz de las velas"},
      {"date": "1610", "text": "su orden mueve la casa en silencio"}]
for i, tx in enumerate([
    "El castillo la obedece antes de que hable. Una sola mirada suya mueve a toda la casa en silencio.",
    "Viste de rojo y de negro, siempre. Su silueta se recorta en la ventana alta, mirando el valle dormido.",
    "Las velas de su sala arden hasta muy tarde. Quien ve esa luz desde el camino aprieta el paso y no nombra a la señora.",
    "Sus criadas la sirven con las manos temblorosas. La temen cuando entra, y la temen más cuando no se la ve.",
    "De día manda sobre cocinas, establos y talleres. De noche manda sobre el miedo de todo el valle.",
    "Nadie cruza su puerta sin bajar la cabeza. Nadie pregunta qué pasa tras el muro cuando la casa cierra.",
    "Su risa es baja y cortante en las cocinas del valle. Y una orden suya basta para que un pasillo entero se vacíe.",
    "Así reina la condesa en su colina. Hermosa, joven para siempre, y más temida cada invierno que pasa.",
]):
    add("context", tx, EMO("happy", round(0.10 + 0.02 * i, 2)), M1, B, B1 if i == 0 else None, T1 if i == 0 else None, pause=1000 if i == 0 else 800)

M2 = M("tension", "las muchachas llegan a la gran casa")
B2 = {"title": "Las que llegaban", "date": "1610", "key_point": "algunas no volvieron jamás a su casa"}
T2 = [{"date": "1610", "text": "muchachas de aldeas lejanas cruzaban la gran puerta"},
      {"date": "1610", "text": "una que no vuelve, otra que no escribe"}]
for i, tx in enumerate([
    "Entonces empiezan a llegar las muchachas. Llegan de aldeas lejanas, con un hatillo al hombro y promesas en la boca.",
    "Unas buscan trabajo pagado y comida segura. Otras vienen a aprender los modales de una gran señora.",
    "Sus madres las entregan con un abrazo breve. Esperan noticias, visitas y, pasado un tiempo, el regreso sano.",
    "La gran puerta se cierra detrás de cada una. Adentro empieza una vida que su familia ya no ve.",
    "Algunas no vuelven jamás a su casa. Cuando una madre pregunta, recibe respuestas flojas, tardías y cortantes.",
    "Una que no vuelve, otra que no escribe, otra de la que nadie sabe nada. El valle empieza a atar cabos en voz baja.",
    "Cada ausencia suma un escalón. Y las cocinas repiten, noche tras noche, que la casa esconde algo terrible.",
    "Una madre esconde a su hija cuando llega el recado. Otra la envía igual, porque la casa da comida segura y techo.",
]):
    add("escalation", tx, EMO("angry", round(0.12 + 0.02 * i, 2)), M2, C, B2 if i == 0 else None, T2 if i == 0 else None, pause=1000 if i == 0 else 800)

M3 = M("tension", "el número que crece de boca en boca")
B3 = {"title": "El número que crece", "date": "EL RUMOR", "key_point": "cientos de muchachas, muchacha por muchacha, en la memoria del valle"}
for i, (tx, inten) in enumerate(zip([
    "La señora nunca da explicaciones, ni saliendo a la puerta. Su orden baja por la escalera sin que nadie la discuta.",
    "Y el número empieza a crecer, de boca en boca. Primero son decenas, después cientos, y nadie sabe dónde parar.",
    "Cada repetición le quita una pregunta. Ya nadie pregunta de dónde salió la cifra: la cifra brilla redonda y terrible.",
    "Le atribuyen una lista sin fin, muchacha por muchacha. Entran por la puerta grande y no salen por ninguna.",
    "La llaman la primera asesina serial de la historia. Ese título recorre Europa con su nombre pegado a la frente.",
    "La condesa se vuelve una cazadora paciente en la memoria del valle. Espera con las velas encendidas a que llegue la próxima.",
], [0.28, 0.30, 0.33, 0.36, 0.39, 0.40])):
    add("escalation", tx, EMO("angry", inten), M3, D, B3 if i == 0 else None, pause=1000 if i == 0 else 800)

M4 = M("suspense-dark", "el baño y el muro, el clímax de la leyenda")
B4 = {"title": "El baño de la leyenda", "date": "1610", "key_point": "el secreto de su juventud, tal como corrió de mano en mano"}
T4 = [{"date": "1610", "text": "se bañaba en sangre para seguir joven, decía el valle"},
      {"date": "1614", "text": "muere encerrada entre muros, sin juicio"}]
for i, (tx, inten) in enumerate(zip([
    "Y llega la imagen más terrible: la condesa se baña en sangre para seguir joven. Ese baño es el secreto de su rostro que no envejece.",
    "Temía perder la juventud más que a ningún ejército. Y en ese baño busca, noche tras noche, lo que el tiempo le quita.",
    "Por eso su belleza no se apaga nunca. Generación tras generación, la imaginan igual: joven, despierta y peligrosa.",
    "La imagen corre de libro en libro, de valle en valle. Cada copia la deja más limpia, más redonda y más creíble.",
    "Al final, los hombres del rey entran en el castillo. La prenden en su propia casa y la encierran viva entre muros, sin juicio.",
    "Muere encerrada, sola, tras años de silencio. Y su nombre queda pegado para siempre a la vampiresa de Čachtice.",
], [0.38, 0.36, 0.34, 0.31, 0.28, 0.25])):
    add("escalation", tx, EMO("angry", inten), M4, E, B4 if i == 0 else None, T4 if i == 0 else None, pause=1000 if i == 0 else 800)

# ---- BRIDGE: first document crack ----
M5 = M("suspense-dark", "pero en los papeles suena otra cosa")
B5 = {"title": "LOS DOCUMENTOS", "date": "1610", "key_point": "los papeles de la época, sobre la mesa: otra capa de la historia"}
add("turn", "Pero en los papeles de la época suena otra cosa. Abran el expediente: declaraciones, actas y silencios de mil seiscientos diez y once.", None, M5, F, B5, pause=1200)
add("turn", "Lo que sigue ya no es la noche del castillo. Es tinta, fechas y voces de testigos, una por una, sobre la mesa.", None, M5, F)
add("turn", "Escuchen lo que el palatino mandó recoger. Y escuchen, sobre todo, lo que ningún papel dice.", None, M5, F, pause=1000)

# ---- LOS DOCUMENTOS ----
M6 = M("tension", "la orden baja a los pueblos")
B6 = {"title": "La orden del palatino", "date": "1610", "key_point": "el rey ordena investigar; notarios recogen declaraciones pueblo por pueblo"}
T6 = [{"date": "1610", "text": "Thurzó ordena recoger declaraciones"},
      {"date": "1610", "text": "no consta una queja previa ante autoridad"}]
add("context", "En la primavera de mil seiscientos diez, el rey Matías ordenó investigar a Elisabeth Báthory. György Thurzó, el palatino, segunda autoridad del reino, recibió el encargo.", None, M6, F, B6, T6, claims=["c-investigacion"])
add("context", "Thurzó no recorrió los pueblos él mismo. Mandó a dos notarios, Mózes Cziráky y András Keresztúry, para que tomaran las declaraciones en su nombre.", None, M6, F, claims=["c-investigacion"])
add("context", "Para octubre de ese mismo año ya había cincuenta y dos declaraciones. Y con el tiempo, la cuenta llegó a casi trescientas.", None, M6, F, claims=["c-declaraciones"])
add("context", "La mayoría no había visto nada con sus ojos. Repetían lo que les había llegado por los caminos, en las cocinas y en los días de mercado.", None, M6, F, claims=["c-declaraciones"])
add("context", "Solo un puñado dijo haber visto algo por sí mismo. El resto contó rumores, y el notario escribió rumor y vista con la misma tinta tranquila.", None, M6, F, claims=["c-declaraciones"])
add("context", "Y delante de la primera hoja no hay ninguna denuncia anterior, ninguna. No consta una sola queja presentada ante una autoridad antes de mil seiscientos diez.", None, M6, F, claims=["c-queja"], gap="gap-queja")
add("context", "El expediente nace, entonces, de una orden de arriba hacia abajo. No nace de una madre, de un padre ni de una muchacha que hubiera podido quejarse.", None, M6, F, claims=["c-queja"], gap="gap-queja")

M7 = M("suspense-dark", "la redada y las confesiones")
B7 = {"title": "La redada de diciembre", "date": "1610", "key_point": "veintinueve de diciembre: Thurzó entra en Čachtice y ella queda bajo arresto"}
T7 = [{"date": "1610", "text": "redada en Čachtice el veintinueve de diciembre"},
      {"date": "1611", "text": "cuatro de la casa son llevados a Bytča"}]
raid = [
    ("El veintinueve de diciembre de mil seiscientos diez, Thurzó entró en el castillo de Čachtice. Venía con hombres armados y con familiares de la propia Elisabeth.", ["c-redada"], None),
    ("Un día antes, Thurzó la había enfrentado con las acusaciones en persona. Ella proclamó su inocencia, y quedó bajo arresto dentro de su propia casa.", ["c-redada"], None),
    ("Desde esa noche, ella quedó guardada en su castillo, sin poder salir ni recibir visitas libres. Sus papeles, sus llaves y sus criados pasaron a otras manos.", ["c-redada"], None),
    ("Los relatos de esa noche cuentan que aún había una muchacha viva en la casa, según esos relatos. Pudo hablar y dijo que la habían lastimado allí dentro.", ["c-viva"], None),
    ("Cuatro personas de la casa fueron llevadas a Bytča, la sede de Thurzó. Eran Ilona Jó, Dorottya Szentes, János Újváry y Katarína Benická.", ["c-cuatro"], None),
    ("Allí fueron interrogadas bajo tortura, que era la forma habitual de arrancar confesiones en aquel siglo. Los escribanos ni siquiera siempre lo anotaban.", ["c-tortura"], None),
    ("De esas confesiones salieron números que no coinciden entre sí. Dorottya habló de treinta y seis muertes; János, de treinta y siete.", ["c-confesiones"], None),
    ("Otras voces llegaron a cincuenta, y la cuenta del expediente quedó entre treinta y seis y cincuenta y una. Y una confesión arrancada bajo tortura no es una cuenta probada.", ["c-confesiones"], "gap-cifras"),
]
for i, (tx, cl, gp) in enumerate(raid):
    add("escalation", tx, EMO("angry", round(0.12 + 0.02 * i, 2) if i < 7 else 0.24), M7, G,
        B7 if i == 0 else None, T7 if i == 0 else None, claims=cl, gap=gp, pause=1000 if i == 0 else 800)

M8 = M("suspense-dark", "Bytča: ochenta cargadas, ella ausente")
B8 = {"title": "Dos días en Bytča", "date": "1611", "key_point": "ochenta muertes cargadas en el acta; ella nunca compareció"}
T8 = [{"date": "1611", "text": "dos y siete de enero: el tribunal sesiona en Bytča"},
      {"date": "1611", "text": "Elisabeth no compareció jamás"}]
add("reveal", "El juicio de los cuatro criados fue en Bytča, el dos y el siete de enero de mil seiscientos once. Dos días de frío, de tinta y de lectura en voz baja.", None, M8, H, B8, T8, claims=["c-bytca"], pause=1000)
add("reveal", "El tribunal cargó sobre el caso ochenta muertes. Ochenta: más que lo confesado, y sin que ninguna de esas ochenta declarara en la sala.", EMO("sad", 0.10), M8, H, claims=["c-80"])
add("reveal", "Tres de los cuatro fueron ejecutados. Una, Katarína, quedó en prisión de por vida, porque contra ella pesaba menos la prueba.", EMO("sad", 0.14), M8, H, claims=["c-bytca"])
add("reveal", "Elisabeth no compareció jamás ante ese tribunal. Su nombre estaba en el caso; su cuerpo no estuvo en la sala.", EMO("sad", 0.18), M8, H, claims=["c-ausente"])
add("reveal", "Ella quedó encerrada en su castillo, sin juicio propio, mientras juzgaban a su gente. El rey siguió pidiendo su juicio, año tras año, y nunca se celebró.", EMO("sad", 0.22), M8, H, claims=["c-encierro"], gap="gap-juicio-ella")

M9 = M("suspense-dark", "el baño ausente de los papeles")
B9 = {"title": "El baño ausente", "date": "1729", "key_point": "ningún papel de 1610–11 lo menciona; la letra impresa llega en 1729"}
T9 = [{"date": "1729", "text": "un libro impreso cuenta por primera vez el baño, un siglo después"},
      {"date": "1610", "text": "los papeles de 1610–11 no hablan de ningún baño"}]
add("reveal", "Y ahora escuchen el hueco más frío del expediente. En ningún papel de mil seiscientos diez ni de mil seiscientos once aparece un baño de sangre.", EMO("sad", 0.24), M9, I, B9, T9, claims=["c-sin-bano1610"], pause=1000)
add("reveal", "Ninguna declaración habla de ese baño. Ni los que acusaron ni los que confesaron bajo tortura dijeron jamás esa imagen.", EMO("sad", 0.26), M9, I, claims=["c-sin-bano1610"])
add("reveal", "Esa imagen llega en letra impresa en mil setecientos veintinueve. Más de un siglo después de su muerte entra en un libro: es un dato cerrado, y conviene decirlo así.", EMO("sad", 0.28), M9, I, claims=["c-1729"])
add("reveal", "El motivo de la vanidad llega con esa misma historia tardía. Suena a advertencia moral escrita para asustar a las lectoras, no a un dato sacado del expediente.", EMO("sad", 0.30), M9, I, claims=["c-1729"])

# ---- LA HIPÓTESIS: payoff (palatine, conspiracy both ways, false data named) ----
M10 = M("tension", "el palatino, la conjura discutida y el registro vacío")
B10 = {"title": "LA HIPÓTESIS", "date": "1611", "key_point": "el palatino, la conjura discutida y el registro que nunca apareció"}
T10 = [{"date": "1611", "text": "seiscientas cincuenta, de oídas: el registro nunca fue producido"},
       {"date": "1611", "text": "la conjura de dinero y tierras sigue discutida, sin cerrar"}]
add("turn", "Queda entonces la pregunta de los papeles: quién movía la mano del palatino. Porque el expediente también guarda al hombre que lo abrió.", EMO("sad", 0.28), M10, J, B10, T10, claims=["c-thurzo-encargo"], pause=1000)
add("turn", "Al morir su marido, Ferenc había dejado a su mujer y a sus herederos al cuidado de György Thurzó. Era el mismo hombre que años después mandaría investigarla.", EMO("sad", 0.25), M10, J, claims=["c-thurzo-encargo"])
add("turn", "Algunos investigadores han discutido si hubo intereses de dinero y de tierras detrás del caso. Otros responden, en cambio, que el procedimiento fue el normal de su tiempo.", EMO("sad", 0.22), M10, J, claims=["c-conspiracion"], gap="gap-conspiracion")
add("turn", "Esa pelea de papeles sigue abierta, y vale nombrarla sin cerrarla. Lo que no está en discusión entre los serios es lo estrecho del apoyo de cada número.", EMO("sad", 0.20), M10, J, claims=["c-conspiracion"])
add("turn", "Y queda el número más grande, apoyado en una silla vacía. Una muchacha llamada Susannah declaró que la señora llevaba un registro con seiscientas cincuenta víctimas.", EMO("sad", 0.18), M10, J, claims=["c-650"])
add("turn", "Pero Susannah no había visto ese registro. Contaba lo que Jakab Szilvásy, encargado de la casa, decía haber visto con sus propios ojos.", EMO("sad", 0.16), M10, J, claims=["c-650"])
add("turn", "Szilvásy nunca fue llamado a declarar y nunca confirmó esa historia ante nadie. El registro nunca fue producido sobre una mesa: nadie lo abrió, nadie contó sus hojas.", EMO("sad", 0.14), M10, J, claims=["c-registro-vacio"], gap="gap-registro")
add("turn", "Así quedan los tres números, con apoyos desiguales. Hasta cincuenta y una salieron de confesiones bajo tortura, y ochenta salieron del acta del tribunal.", EMO("sad", 0.12), M10, J, claims=["c-confesiones", "c-80"])
add("turn", "Y seiscientas cincuenta salió de oídas, sin libro, sin acta y sin testigo presente. De los tres, es el único sin objeto: repárenlo, porque el mundo lo repitió como un título.", EMO("sad", 0.10), M10, J, claims=["c-650"], gap="gap-registro")
add("turn", "Los libros de récords repitieron después la cifra mayor como si fuera un título. Hoy esa cifra se da por discutida, porque nadie pudo mostrar nunca su objeto.", EMO("sad", 0.10), M10, J, claims=["c-record"])
add("turn", "Y el baño de sangre, la imagen más famosa, corre la misma suerte: llegó en letra impresa en mil setecientos veintinueve, fuera del expediente. Los papeles de su tiempo no lo conocen.", EMO("sad", 0.10), M10, J, claims=["c-1729", "c-sin-bano1610"])
add("turn", "Queda entonces lo que los papeles sí sostienen sin temblar. Una casa de mando sin testigos, voces de muchachas maltratadas y cuatro criados juzgados en su lugar.", EMO("sad", 0.12), M10, J, pause=1000)
add("turn", "Y queda la condesa encerrada sin juicio, muerta en su castillo en agosto de mil seiscientos catorce. La crueldad de su casa está documentada; el baño, no.", EMO("sad", 0.14), M10, J, claims=["c-muerte", "c-encierro"])

# ---- CLOSE: invitational open question + CTA ----
M11 = M("suspense-dark", "la pregunta queda abierta, tensa y sin resolver")
B11 = {"title": "La pregunta abierta", "date": "HOY", "key_point": "¿una vampiresa o no? tres caminos quedan en pie; ustedes deciden"}
T11 = [{"date": "HOY", "text": "¿monstruo de los cuentos, producto de su mundo, o algo en medio?"},
       {"date": "HOY", "text": "el expediente queda abierto sobre la mesa"}]
add("closure", "El archivo guarda sus números, sus actas y sus silencios. No guarda una lista con los nombres de las muchachas, y esa ausencia también es parte del caso.", EMO("sad", 0.16), M11, K, B11, T11, pause=1000)
add("closure", "Entonces mírenla de nuevo, a la luz de las velas de la primera noche. Esto es lo que creían de la condesa… ¿no es cierto? O tal vez sí. ¿Seguro que era así?", EMO("sad", 0.18), M11, K)
add("closure", "Quedan tres caminos en pie: el monstruo de los cuentos, un producto de su mundo cruel, o algo en medio de los dos. Los papeles no cierran ninguno del todo.", EMO("sad", 0.16), M11, K)
add("closure", "Por eso la pregunta queda abierta, colgando sobre la mesa del expediente: ¿una vampiresa… o no? Con el cuento en una mano y los papeles en la otra, ustedes deciden.", EMO("sad", 0.14), M11, K, pause=1200)
add("closure", "La leyenda ya dio su respuesta, redonda y terrible. La suya, si se detiene a escuchar los papeles, todavía está abierta. Y eso, en este caso, es lo honesto.", EMO("sad", 0.11), M11, K)
add("cta", "Si esta pregunta les quedó abierta, suscríbanse: el próximo capítulo abre otro expediente, y empezará, otra vez, de noche.", None, M11, K, pause=1000)

# ---- validation ----
words = sum(len(re.findall(r"\S+", l["text"])) for l in L)
pauses_s = sum(l["pause_after_ms"] for l in L) / 1000.0
assert not [i for i, l in enumerate(L) if re.search(r"\d", l["text"])], "digit in text"
def eff(l):
    e = l["emotion"]
    return (e["emotion"], e["intensity"]) if e else (None, 0.0)
for i in range(1, len(L)):
    (a0, v0), (a1, v1) = eff(L[i - 1]), eff(L[i])
    assert abs(v1 - v0) <= 0.25 + 1e-9, (i + 1, a0, v0, a1, v1)
    if a0 != a1:
        assert min(v0, v1) <= 0.15 + 1e-9, (i + 1, a0, v0, a1, v1)
for l in L:
    if l["emotion"]:
        ax, v = l["emotion"]["emotion"], l["emotion"]["intensity"]
        if ax == "angry": assert v <= 0.4, l
        if ax == "sad": assert v <= 0.3, l
assert len(L) == 80, len(L)
est_speech = words / 198 * 60
est_total = est_speech + pauses_s
print(f"lines={len(L)} words={words} pauses={pauses_s:.1f}s "
      f"estimate={words}/198*60={est_speech:.1f}s + {pauses_s:.1f}s = {est_total:.1f}s = {est_total/60:.2f} min")
groups = []
for l in L:
    k = (l["music"]["type"], l["music"]["mood"])
    if not groups or groups[-1] != k: groups.append(k)
print(f"music groups={len(groups)} {groups}")
shots = []
for l in L:
    if not shots or shots[-1] != l["visual"]["shot"]: shots.append(l["visual"]["shot"])
print(f"shot groups={len(shots)}")

doc = {
    "episode": "pasado-oscuro/bathory-sell-first-v7",
    "note": ("sell-first short test (operator verdict 2026-12-15): LA LEYENDA prologue narrates the "
             "vampiresa legend straight (no per-line «es un cuento» hedges; framing by section banners "
             "LA LEYENDA -> LOS DOCUMENTOS -> LA HIPÓTESIS and payoff placement); DOCUMENTOS/HIPÓTESIS "
             "adapt full-chapter-bathory/segmented.yaml lines and claims (source_index copied); legend "
             "never asserted as documented fact inside DOCUMENTOS/HIPÓTESIS; settled facts (bath absent "
             "1610-11, first print 1729) stated straight; open ending invitational (viewer decides)."),
    "source_index": {k: IDX[k] for k in KEEP},
    "lines": L,
}
(OUT / "segmented-v7.yaml").write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
(OUT / "lines-v7.yaml").write_text("".join(l["text"] + "\n" for l in L), encoding="utf-8")
print("wrote", OUT / "segmented-v7.yaml")
