#!/usr/bin/env python3
"""Generate prologo-only v6 segmented/lines + validate ramp/lint/estimate."""
import json, sys
from pathlib import Path
import yaml

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
OUT = ROOT / "tests/e2e/chapter-short-test/prologo"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "tools"))
import narration_lint

# (scene, text, emotion, music, shot, banner, ticker, claims, gap, pause)
HOOK_M = {"type": "suspense-dark", "mood": "la historia que se tejió sobre ella"}
CTX1_M = {"type": "suspense-dark", "mood": "el castillo de noche y la condesa de la leyenda"}
CTX2_M = {"type": "suspense-dark", "mood": "el retrato que creció en el pueblo"}
ESC1_M = {"type": "tension", "mood": "las muchachas llegan en la versión del cuento"}
ESC2_M = {"type": "tension", "mood": "rumores que crecen y un número que se infla"}
PEAK_M = {"type": "suspense-dark", "mood": "el baño famoso, contado solo como cuento impreso"}
TURN_M = {"type": "neutral-bed", "mood": "siglos de recontado, del libro a la pantalla"}
CLO_M  = {"type": "suspense-dark", "mood": "la pregunta queda abierta ante los papeles"}

SHOT_A = "Silueta de condesa en ventana alta de castillo de piedra, luna llena tras nubes, cortina roja oscura, noche cerrada"
SHOT_B = "Castillo de Čachtice de noche bajo luna llena sobre colina, pueblo con humo de cocina abajo, camino oscuro entrepinares"
SHOT_C = "Gran salón a la luz de velas en castillo de piedra de 1610, silueta de señora al fondo junto a cortina roja, criadas con cofia sirviendo en silencio"
SHOT_D = "Muchachas de aldea vistas desde atrás cruzando patio de castillo al amanecer con hatillos al hombro, puerta grande de piedra, sin rostros visibles"
SHOT_E = "Cocina de aldea de 1610 junto a hogar encendido, mujer amasando en mesa de madera mientras dos vecinos escuchan en voz baja leyendas del castillo"
SHOT_F = "Manuscrito antiguo abierto sobre mesa de madera junto a vela, letra ilegible de tinta ferrosa, ventana alta de piedra con luz de luna"
SHOT_G = "Estantería de libros viejos de lomo de cuero y pluma con tintero sobre mesa de estudio a la luz de vela, grabado antiguo en la pared sin texto legible"
SHOT_H = "Castillo silencioso de piedra al anochecer sobre pueblo dormido, ventana alta sin luz, puerta cerrada, niebla baja entre colinas"

def E(axis, i): return {"emotion": axis, "intensity": i} if axis else None

L = []
def add(scene, text, emo, mus, shot, banner=None, ticker=None, claims=None, gap=None, pause=1000):
    L.append(dict(scene=scene, text=text, voice="narration", speaker=None,
                  pause_after_ms=pause, emotion=emo, music=mus,
                  visual={"shot": shot, **({"banner": banner} if banner else {}),
                          **({"ticker": ticker} if ticker else {})},
                  claims=claims or [], gap=gap, cta=None))

B_A = {"title": "La historia que se tejió", "date": "1610", "key_point": "la leyenda tal como se contó durante siglos"}
T_A = [{"date": "1610", "text": "el cuento sitúa la acción en Čachtice"}, {"date": "SIGLOS", "text": "la vampiresa crece en cada recontado"}]
add("hook","Esta es la historia que se tejió sobre una condesa. Se contó y creció durante siglos, de cocina en cocina.",None,HOOK_M,SHOT_A,B_A,T_A,pause=1000)
add("hook","La protagonista tiene nombre y castillo: Elisabeth Báthory y Čachtice. Pero lo que sigue es el cuento, no el expediente.",None,HOOK_M,SHOT_A)
add("hook","En el cuento, la casa se alza sola sobre una colina. De noche, una sola ventana brilla y nadie pasa cerca.",None,HOOK_M,SHOT_A)
add("hook","En el cuento, ella recibe a muchachas de lejos. Llegan con un hatillo y cruzan la gran puerta buscando trabajo.",None,HOOK_M,SHOT_A)
add("hook","En el cuento, algunas no vuelven a su casa. Y el pueblo baja la voz al nombrar el castillo.",None,HOOK_M,SHOT_A)
add("hook","Así nació la leyenda, la que hoy todos conocen. Una vampiresa con título de condesa y casa temida.",None,HOOK_M,SHOT_A)
add("hook","Escuchen, tal como se contó, la leyenda de siglos. Porque esta primera parte es solo la historia tejida.",None,HOOK_M,SHOT_A)
add("hook","Y al final quedará una pregunta abierta en el aire. Una pregunta que el cuento ya respondió, y que los papeles todavía no.",None,HOOK_M,SHOT_A,pause=1000)

B_B = {"title": "Čachtice en la leyenda", "date": "LA LEYENDA", "key_point": "un castillo de noche que el pueblo temía nombrar"}
T_B = [{"date": "1610", "text": "en el cuento, la condesa nunca envejece"}, {"date": "SIGLOS", "text": "cada generación añadió un detalle al retrato"}]
happy = [0.10,0.12,0.14,0.16,0.18,0.20,0.22,0.24]
ctx1 = [
 "En la leyenda era joven para siempre. Su belleza no se apagaba, y su puerta guardaba ese secreto.",
 "Cuenta el cuento que temía el paso del tiempo. Temía perder la juventud, y buscaba lo que el espejo ya no le daba.",
 "La casa del cuento tenía salas grandes y pasillos fríos, y una señora sola mandaba sobre todos sin contradicción.",
 "En la versión más repetida, las velas ardían hasta tarde. Y quien veía luz en la torre bajaba la cabeza.",
 "La condesa del cuento vestía de rojo y negro. Su silueta se recortaba en la ventana alta, mirando el valle dormido.",
 "Nadie entraba sin anuncio en esa versión. Bastaba una orden suya, y la casa se movía en silencio.",
 "Las criadas del cuento la temían y la servían a la vez, pagando el techo con obediencia diaria.",
 "En la leyenda, el castillo parecía más grande de noche. Sus muros guardaban voces que agrandaban, noche a noche, el miedo del pueblo.",
]
for i,(tx) in enumerate(ctx1):
    add("context",tx,E("happy",happy[i]),CTX1_M,SHOT_B, B_B if i==0 else None, T_B if i==0 else None)
happy2 = [0.26,0.24,0.22,0.20,0.17,0.14]
ctx2 = [
 "Por eso el pueblo la llamaba de mil maneras. Condesa sangrienta, vampiresa, señora del castillo: cada nombre sumaba un escalón más.",
 "Cada generación añadió, sin notarlo, un detalle nuevo al retrato. Lo que empezó como rumor terminó, en voz baja, como imagen fija y terrible.",
 "Y la imagen se volvió tan fuerte que nadie la discutía. Se contaba como el clima: como algo de siempre.",
 "En esa imagen nunca envejece ni se cansa. Siempre está despierta, siempre mira, siempre espera a la próxima muchacha.",
 "La leyenda no necesitaba papeles para caminar. Le bastaba una boca, una cocina y una noche de invierno para crecer.",
 "Así se tejió, hilo a hilo, la vampiresa de Čachtice. Una historia hermosa de contar y terrible de creer.",
]
for i,tx in enumerate(ctx2):
    add("context",tx,E("happy",happy2[i]),CTX2_M,SHOT_C)
add("context","Pero el cuento también necesitaba muchachas que llegaran. Porque sin llegadas, no hay desapariciones que el pueblo pueda contar.",None,CTX2_M,SHOT_C,pause=1000)

B_D = {"title": "Las que llegaban al castillo", "date": "LA LEYENDA", "key_point": "en el cuento, algunas muchachas no volvieron a su casa"}
T_D = [{"date": "1610", "text": "en el cuento, las muchachas llegaban de aldeas lejanas"}, {"date": "SIGLOS", "text": "el rumor prefería siempre la versión más grande"}]
ang1 = [0.12,0.14,0.16,0.18,0.20,0.22,0.24,0.26,0.28,0.30]
esc1 = [
 "En el cuento, las muchachas llegaban de aldeas lejanas. Unas buscaban trabajo pagado; otras, modales de señora.",
 "Sus familias las entregaban con confianza y con miedo. Esperaban noticias y, pasado un tiempo, su regreso sano.",
 "Imaginemos la despedida del pueblo: un hatillo, un abrazo breve y la puerta grande cerrándose detrás.",
 "Adentro empezaba una vida que la familia ya no veía. Y el silencio de la casa se tragaba, noche tras noche, cada pregunta de la colina.",
 "Algunas de esas muchachas, dice la leyenda, no volvieron jamás. Y cuando una madre preguntaba, recibía respuestas flojas, tardías y cortantes.",
 "El pueblo empezó a atar cabos en voz baja. Una que no vuelve, otra que no escribe, otra de la que nadie sabe nada.",
 "Cada ausencia sumaba un escalón al rumor. Y el rumor prefería, como siempre, la versión más grande.",
 "En las cocinas se decía que la casa escondía algo terrible. Nadie decía qué, pero todos bajaban la voz.",
 "Una madre escondía a su hija cuando el castillo pedía criadas. Otra la enviaba igual, porque la casa ofrecía comida segura y techo.",
 "Así convivían el miedo y la necesidad bajo el mismo techo. El castillo daba trabajo, y el castillo quitaba el sueño.",
]
for i,tx in enumerate(esc1):
    add("escalation",tx,E("angry",ang1[i]),ESC1_M,SHOT_D, B_D if i==0 else None, T_D if i==0 else None)
ang2 = [0.31,0.33,0.34,0.36,0.37,0.38,0.39,0.40,0.40,0.38,0.36,0.34]
esc2 = [
 "En el cuento, la señora nunca salía a dar explicaciones. Su orden bajaba por la escalera sin que nadie la discutiera.",
 "Por eso la leyenda le atribuye, sin dudarlo, una lista sin fin. Dice que llevaba cuenta, muchacha por muchacha, de las que entraban y no salían.",
 "Los libros de récords la llamarían después la primera asesina serial. Ese título nació del cuento, no de un papel sobre una mesa.",
 "Y el número creció con cada boca que lo repetía. Primero fueron decenas, después cientos, y al final nadie sabía dónde parar.",
 "En la versión más famosa, se habla de cientos de muchachas. El cuento repite, con orgullo terrible, la cifra mayor como si fuera un título.",
 "Nadie preguntaba entonces de dónde salía el número grande. La cifra brillaba redonda, y cada repetición le quitaba una pregunta más.",
 "La leyenda convertía a la condesa en una cazadora paciente. Esperaba, con las velas encendidas, a que llegara la próxima.",
 "Y las muchachas del cuento llegaban solas, de noche o de día. Cruzaban el patio con su hatillo, y el pueblo ya las contaba entre las perdidas.",
 "Así se armó el retrato completo de la vampiresa. Castillo, noche, muchachas que no vuelven y un número que no deja de crecer.",
 "Cada detalle nuevo hacía la historia más redonda y más creíble. Por eso nadie la revisaba: ya parecía verdad de tanto repetirse.",
 "El pueblo guardó la historia como advertencia para las hijas. Señalaba la colina y decía: de ese castillo no se vuelve igual.",
 "Y la advertencia viajó de cocina en cocina, de valle en valle. No necesitaba tinta ni sello: bastaba una voz baja junto al fuego.",
]
for i,tx in enumerate(esc2):
    cl = ["c-record"] if i==2 else []
    add("escalation",tx,E("angry",ang2[i]),ESC2_M,SHOT_E,None,None,cl)
ang3 = [0.36,0.34,0.32,0.30,0.27,0.24,0.21]
peak = [
 "En la cúspide del cuento aparece la imagen más famosa. La condesa, dicen los relatos tardíos, se bañaba en sangre para seguir joven.",
 "Esa imagen no nació en la casa: nació en los libros. Mucho después, la letra impresa le dio al cuento su forma más terrible.",
 "El cuento explica el baño como un secreto de vanidad. Ella temía perder la juventud, y buscaba en ese baño lo que el tiempo le quitaba.",
 "Por eso la vampiresa del relato nunca envejece en la memoria. Cada generación la imagina igual: joven, despierta y peligrosa, mirando desde la ventana.",
 "La imagen corrió, de libro en libro, más rápido que cualquier desmentido. Cada reimpresión quitaba una cautela, una duda, y dejaba intacta la escena.",
 "Así quedó fijada la condesa de la leyenda para siempre. Un castillo, un número enorme y un baño que todos creían conocer.",
 "Esa es la vampiresa heredada del cuento. Guárdenla en la imagen, porque ahora viene la otra capa.",
]
B_F = {"title": "El baño del cuento", "date": "1729", "key_point": "el relato tardío entra en letra impresa, más de un siglo después"}
T_F = [{"date": "1729", "text": "un libro impreso cuenta por primera vez el baño de sangre"}, {"date": "SIGLOS", "text": "la imagen del baño corre más que cualquier cautela"}]
for i,tx in enumerate(peak):
    cl = ["c-1729"] if i==1 else (["c-sin-bano1610"] if i==0 else [])
    add("escalation",tx,E("angry",ang3[i]),PEAK_M,SHOT_F, B_F if i==0 else None, T_F if i==0 else None, cl, pause=1000 if i==0 else 900)

add("turn","Pero la leyenda no se detuvo en los valles de su casa. Salió en libros, en grabados y en bocas de otros países.",None,TURN_M,SHOT_G,pause=1000)
B_G = {"title": "Siglos de recontado", "date": "HOY", "key_point": "del libro impreso a la pantalla: la vampiresa se vuelve icono"}
T_G = [{"date": "1729", "text": "Turóczi imprime la historia trágica de la condesa"}, {"date": "HOY", "text": "la vampiresa de Báthory es un icono de la cultura popular"}]
h3 = [0.10,0.13,0.16,0.19,0.22,0.25,0.27,0.25,0.22,0.19,0.16,0.13,0.10]
turn = [
 "En mil setecientos veintinueve, un libro impreso fijó el cuento. Por primera vez, la letra de imprenta contó el baño de sangre.",
 "Ese libro no guardaba, en sus páginas, un papel de la época de ella. Era una historia escrita mucho después, más de un siglo tras su muerte.",
 "Otros escritores repitieron el relato con dudas visibles. Pero al repetirlo ayudaron, igual, a que corriera por Europa.",
 "Cada siglo le cambió el vestido. Unos la pintaron en grabados; otros la llevaron al teatro.",
 "Los nombres de las muchachas se fueron perdiendo con cada copia. Lo que quedaba era una condesa, un castillo y un número que crecía.",
 "Los libros de récords coronaron, año tras año, la cifra mayor como título. La presentaron como si un registro la sostuviera sobre la mesa.",
 "Y el cine heredó a la condesa tal como el cuento la dejó. Silueta en la ventana, castillo en la colina y una sombra que nunca envejece.",
 "La vampiresa de pantalla ya no necesitaba, para asustar, explicación alguna. Bastaba el nombre de Báthory, dicho en voz baja, para que el público sintiera el frío.",
 "Así, de boca en boca y de página en página, el cuento se volvió icono. y hoy se la reconoce sin saber de dónde salió.",
 "Hoy cualquiera dibuja a la condesa del cuento: señora de noche, castillo oscuro, miedo de siglos.",
 "Pero esa imagen, tan nítida hoy, tardó siglos en formarse: se tejió despacio, no cayó en mil seiscientos diez.",
 "Cada generación creyó contar la historia tal como era. Y cada generación, sin notarlo, añadió un hilo nuevo a la trama.",
 "Por eso la leyenda se siente verdadera al escucharla. Lleva siglos de voces, y esas voces pesan como hechos.",
]
for i,tx in enumerate(turn):
    cl = ["c-1729"] if i in (0,1) else (["c-record"] if i==5 else [])
    add("turn",tx,E("happy",h3[i]),TURN_M,SHOT_G, B_G if i==0 else None, T_G if i==0 else None, cl)
add("turn","Deténganse un momento en esa imagen completa. Castillo, noche, llegadas sin regreso y un baño del que todos hablan.",None,TURN_M,SHOT_G,pause=1000)

B_H = {"title": "La pregunta queda abierta", "date": "PARTE 2", "key_point": "los papeles de la época cuentan otra capa, distinta del cuento"}
T_H = [{"date": "1610", "text": "los documentos de la época no cuentan este cuento"}, {"date": "PARTE 2", "text": "¿se bañaba en sangre o no?"}]
sad = [0.08,0.11,0.14,0.17,0.20,0.23,0.24,0.22,0.19,0.16,0.13,0.10]
clo = [
 "Esta primera parte fue solo el cuento, contado como cuento. La historia tejida sobre Elisabeth Báthory, tal como viajó.",
 "Faltan todavía los papeles de la época: declaraciones, actas y silencios. Cuentan otra capa, distinta de esta leyenda.",
 "En esa otra capa hay números que chocan, unos con otros, sin cerrar. Y hay un número grande que nadie pudo mostrar, en ninguna mesa.",
 "Hay también confesiones bajo tortura, con cuentas que no coinciden. Y una señora que nunca entró en la sala de su juicio.",
 "Esos papeles no niegan, con todo, el miedo que la casa dejaba en el pueblo. Solo piden separar, con cuidado, lo contado durante siglos de lo escrito entonces.",
 "Y piden una cosa más, sencilla y honesta: no mezclar las capas. Una cosa es el expediente; otra, distinta, es el libro de mil setecientos veintinueve.",
 "La siguiente parte pondrá el cuento frente a esos papeles, fragmento por fragmento, sin prisa.",
 "Allí se verá qué parte del retrato resiste la tinta. Y qué parte creció en cocinas, libros y pantalla.",
 "Porque la pregunta de fondo sigue abierta, y es grande: no se cierra con un título.",
 "La pregunta es si ella fue, en verdad, o no una villana. Y si el baño de sangre fue un hecho, documentado, o solo un cuento tardío.",
 "Por eso la dejamos abierta, colgando de esta primera parte. ¿Era o no una villana? ¿Se bañaba en sangre o no?",
 "Ustedes ya conocen la vampiresa del cuento, hilo a hilo. La próxima parte les mostrará los papeles para que juzguen ustedes.",
]
for i,tx in enumerate(clo):
    cl = []
    gp = None
    if i==2: cl=["c-650"]; gp="gap-registro"
    if i==3: cl=["c-confesiones","c-ausente"]; gp="gap-cifras"
    if i==5: cl=["c-1729","c-sin-bano1610"]
    add("closure",tx,E("sad",sad[i]),CLO_M,SHOT_H, B_H if i==0 else None, T_H if i==0 else None, cl, gp, pause=1000 if i==10 else 900)
t73 = L[-2]["text"]  # line 79 originally? closure index10 is question line (i==10 handled)
add("cta","Si la leyenda les dejó la pregunta abierta, suscríbanse: la próxima parte abre los papeles, fragmento por fragmento.",None,CLO_M,SHOT_H)

assert len(L) in range(75,86), len(L)
# ramp validation
def inten(l):
    e=l.get("emotion"); return (e["emotion"], float(e["intensity"])) if e else (None,0.0)
prev=None; problems=[]
caps={"angry":0.4,"happy":0.5,"sad":0.3}
for i,l in enumerate(L,1):
    ax,it=inten(l)
    if ax and it>caps.get(ax,0.6): problems.append(f"line {i} cap {ax} {it}")
    if prev:
        pax,pit=prev
        if abs(it-pit)>0.25+1e-9: problems.append(f"line {i} step {pit}->{it}")
        if ax!=pax and min(it,pit)>0.15: problems.append(f"line {i} switch {pax}{pit}->{ax}{it} no bridge")
    prev=(ax,it)
words=sum(narration_lint.spoken_words(l["text"]) for l in L)
pauses=sum(l["pause_after_ms"] for l in L)/1000
est,basis=narration_lint.estimate_duration_s(L,198)
print(f"lines={len(L)} words={words} pauses_s={pauses:.1f} estimate_s={est:.1f} min={est/60:.2f} basis={basis}")
for p in problems: print("RAMP:",p)
# digits check
import re
bad=[(i+1,l["text"]) for i,l in enumerate(L) if re.search(r"\d",l["text"])]
print("digit lines:",bad)
seg={"episode":"pasado-oscuro/bathory-prologo-v6","note":"prologue-only short test (operator scope 2026-12-15): original legend-prologue writing, every myth item framed AS legend/cuento, never asserted as record; dismantle/closure parts NOT included (part 2). Claims (where present) resolve to full-chapter source_index locators copied below; legend narrative lines carry no record claim.",
"source_index":{
 "c-1729":"DOCUMENTADO (print fact; content legend) - blood-bath story first in print 1729, Laszlo Turoczi Tragica Historia (Bartosiewicz 2018 citing Farin 1989; NatGeo ES podcast 2026).",
 "c-sin-bano1610":"DOCUMENTADO absence in record - no blood bath in any 1610-11 document/testimony (NatGeo ES podcast 2026; Bartosiewicz 2018 legend-vs-record).",
 "c-650":"ATRIBUIDO - a servant girl, Susannah, declared that Elisabeth kept a register of 650 victims, repeating what the household overseer Jakab Szilvasy said he had seen (Bartosiewicz 2018, DOI 10.18778/1644-857X.17.03.04, citing Craft; Craft, Infamous Lady, 2009).",
 "c-registro-vacio":"DESCONOCIDO - Szilvasy was never summoned/confirmed and the register was never produced (Bartosiewicz 2018; Craft 2009).",
 "c-confesiones":"DOCUMENTADO as confession contents (not proven deaths) - Szentes 36, Ujvary 37, others 50+; cap2 range 36-51 kept (Bartosiewicz 2018; Craft 2009).",
 "c-ausente":"DOCUMENTADO - Elizabeth never appeared before the tribunal (Britannica; Bartosiewicz 2018).",
 "c-record":"ATRIBUIDO - record books repeated the largest figure; count now treated as debated (truecrimeart Varkonyi recount; GWR caution)."},
"lines":L}
(OUT/"segmented-prologo-v6.yaml").write_text(yaml.safe_dump(seg,allow_unicode=True,sort_keys=False,width=1000),encoding="utf-8")
lines_txt=[l["text"] for l in L]
(OUT/"lines-prologo-v6.yaml").write_text(yaml.safe_dump({"episode":seg["episode"],"lines":lines_txt},allow_unicode=True,sort_keys=False,width=1000),encoding="utf-8")
print("wrote",OUT/"segmented-prologo-v6.yaml")
