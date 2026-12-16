#!/usr/bin/env python3
"""Build segmented-v8.yaml + lines-v8.yaml: the narration-test script.

Base = segmented-v9.yaml (v7 + operator tone pass). This pass (scope change
2026-12-16): size by recalibrated articulation 152 wpm -> delivered ~10-12
min. Deletes 5 redundant lines (v9 numbering: 11, 22, 31, 36, 61) and
shortens ~30 lines (plain short sentences, same facts/beats/intents).
Result: 75 lines. Emotion/music/visual/claims fields carried unchanged
from the source lines (music/visual NOT rendered this pass — script only).
Validates: no digits, ramp delta<=0.25 + bridge rule, caps, estimate math.
"""
import copy
import re
from pathlib import Path

import yaml

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
OUT = ROOT / "tests/e2e/chapter-short-test"

DELETE = {11, 22, 31, 36, 61}  # v9 line numbers
REWRITE = {
    3: "Su belleza no se apaga con los años. Su rostro sigue joven a la luz de las velas, como si el tiempo no la tocara.",
    5: "Las muchachas de las aldeas conocen su nombre. Unas sueñan con servir en la gran casa; otras esconden a sus hijas.",
    9: "Las velas de su sala arden hasta muy tarde. Quien ve esa luz aprieta el paso y no nombra a la señora.",
    20: "Una que no vuelve, otra que no escribe, otra sin noticia. El valle empieza a atar cabos en voz baja.",
    24: "Y el número crece, de boca en boca. Decenas, después cientos, y la cifra crece sola, sin que nadie la pare ni la cuente.",
    27: "La llaman la primera asesina serial de la historia. Título de imprenta y de feria, para una condesa sin juicio que la oyera.",
    29: "Y llega la imagen más terrible: la condesa se baña en sangre para seguir joven. Juventud eterna, comprada a ese precio.",
    33: "Al final entran los hombres del rey. La prenden en su propia casa y la encierran viva entre muros, sin juicio.",
    38: "En la primavera de mil seiscientos diez, el rey Matías ordenó investigar a Elisabeth Báthory. György Thurzó recibió el encargo.",
    39: "Thurzó mandó a dos notarios, Mózes Cziráky y András Keresztúry, a recoger las declaraciones pueblo por pueblo.",
    41: "La mayoría no había visto nada con sus ojos. Repetía lo oído en caminos, cocinas y mercados.",
    42: "Solo un puñado dijo haber visto algo por sí mismo. El resto contó rumores, con la misma tinta.",
    44: "El expediente nace de una orden de arriba hacia abajo. No de una madre ni de una muchacha que se quejara.",
    46: "Un día antes la había enfrentado con las acusaciones. Ella proclamó su inocencia y quedó bajo arresto en su casa.",
    48: "Los relatos de esa noche cuentan que una muchacha viva aún estaba en la casa. Pudo hablar de lo que le hicieron allí.",
    52: "Otras voces llegaron a cincuenta, y la cuenta quedó entre treinta y seis y cincuenta y una. Confesión bajo tortura no es cuenta probada.",
    53: "El juicio de los cuatro fue en Bytča, el dos y el siete de enero de mil seiscientos once. Dos días de tinta y frío.",
    55: "Tres de los cuatro fueron ejecutados por sentencia del tribunal. Castigo claro, dicho sin vueltas. Katarína quedó en prisión de por vida: pesaba menos la prueba contra ella.",
    57: "Ella quedó encerrada sin juicio propio, mientras juzgaban a su gente. El rey pidió su juicio año tras año, en vano.",
    58: "Escuchen el hueco más frío del expediente: ningún papel de mil seiscientos diez ni de once menciona un baño de sangre.",
    60: "Esa imagen llega impresa en mil setecientos veintinueve, un siglo después de su muerte. Dato cerrado: conviene decirlo así.",
    63: "Al morir su marido, Ferenc dejó a su mujer y a sus herederos al cuidado de György Thurzó, el mismo que mandaría investigarla.",
    64: "Algunos han discutido intereses de dinero y tierras detrás del caso. Otros responden que fue el procedimiento normal de su tiempo, con la familia mirando: orden impecable, por fuera.",
    66: "Y queda el número más grande, apoyado en una silla vacía. Susannah declaró que la señora llevaba un registro de seiscientas cincuenta víctimas.",
    68: "Szilvásy nunca fue llamado a declarar ni confirmó esa historia. El registro nunca se produjo sobre la mesa: nadie lo abrió.",
    70: "Y seiscientas cincuenta salió de oídas, sin libro ni acta ni testigo presente. De los tres, es el único sin objeto.",
    72: "Y el baño de sangre corre la misma suerte: llegó impreso en mil setecientos veintinueve, fuera del expediente de su tiempo.",
    74: "Queda la condesa encerrada sin juicio, muerta en su castillo en agosto de mil seiscientos catorce. La crueldad está documentada; el baño, no.",
    76: "Mírenla de nuevo, a la luz de las velas. Esto es lo que creían de la condesa… ¿no es cierto? O tal vez sí. ¿Seguro que era así?",
    77: "Quedan tres caminos: el monstruo de los cuentos, un producto de su mundo, o algo en medio. Los papeles no cierran ninguno.",
    78: "La pregunta queda abierta sobre la mesa: ¿una vampiresa… o no? Con el cuento en una mano y los papeles en otra, ustedes deciden.",
    79: "La leyenda ya cerró su puerta de un portazo. La suya queda abierta, de par en par: crúcenla ustedes, con los papeles en la mano.",
}

src = yaml.safe_load((OUT / "segmented-v9.yaml").read_text(encoding="utf-8"))
lines = []
for i, l in enumerate(copy.deepcopy(src["lines"]), 1):
    if i in DELETE:
        continue
    if i in REWRITE:
        l["text"] = REWRITE[i]
    lines.append(l)

words = sum(len(re.findall(r"\S+", l["text"])) for l in lines)
pauses_s = sum(l["pause_after_ms"] for l in lines) / 1000.0
assert 75 <= len(lines) <= 85, len(lines)
assert not [i for i, l in enumerate(lines) if re.search(r"\d", l["text"])]
def eff(l):
    e = l["emotion"]
    return (e["emotion"], e["intensity"]) if e else (None, 0.0)
for i in range(1, len(lines)):
    (a0, v0), (a1, v1) = eff(lines[i - 1]), eff(lines[i])
    assert abs(v1 - v0) <= 0.25 + 1e-9, (i + 1, a0, v0, a1, v1)
    if a0 != a1:
        assert min(v0, v1) <= 0.15 + 1e-9, (i + 1, a0, v0, a1, v1)
for l in lines:
    if l["emotion"]:
        if l["emotion"]["emotion"] == "angry": assert l["emotion"]["intensity"] <= 0.4
        if l["emotion"]["emotion"] == "sad": assert l["emotion"]["intensity"] <= 0.3
est152 = words / 152 * 60 + pauses_s
print(f"lines={len(lines)} words={words} pauses={pauses_s:.1f}s")
print(f"estimate@152: {words}/152*60={words/152*60:.1f}s + {pauses_s:.1f}s = {est152:.1f}s = {est152/60:.2f} min")

out = dict(src)
out["episode"] = "pasado-oscuro/bathory-narration-test-v8"
out["note"] = ("narration-test script (scope change 2026-12-16: script+narration only; music/visual "
               "intent fields kept for continuity, NOT rendered this pass). Base segmented-v9.yaml "
               "trimmed for recalibrated articulation 152 wpm: 5 redundant lines deleted (v9 11/22/31/36/61), "
               "~31 lines shortened, plain platform prose. Tone: raw/strong, surface irony aimed at the "
               "powerful/liars/monster myth (never victims), victims respected in one clean stroke, just "
               "punishment stated plainly at Bytca, epic-not-tragic open-question close. Structure: "
               "PROLOGUE sells legend straight (captures in first 15s) -> bridge -> DOCUMENTOS fragment "
               "by fragment, monster framing held -> HIPOTESIS payoff (palatine/conspiracy both ways/false "
               "data named) -> open question, viewer decides.")
out["lines"] = lines
(OUT / "segmented-v8.yaml").write_text(yaml.safe_dump(out, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
(OUT / "lines-v8.yaml").write_text("".join(l["text"] + "\n" for l in lines), encoding="utf-8")
print("wrote segmented-v8.yaml + lines-v8.yaml")
