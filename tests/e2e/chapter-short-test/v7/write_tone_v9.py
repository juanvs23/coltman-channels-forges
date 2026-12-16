#!/usr/bin/env python3
"""v9 tone pass (operator verbatim intent): not soft — raw and strong, irony
always on the surface, pity/respect for the victims in one clean stroke.
Epic, not tragic. Edits APPLIED to segmented-v7.yaml -> segmented-v9.yaml
(same 80 lines/order/intents; only TEXT of 8 lines changes):

  L24 rumor irony (targets the swelling-number myth)
  L27 irony at the record-book title (targets imprenta/feria myth-makers)
  L29 bath sell kept straight + vanity-myth irony on the surface
  L34 immurement legend irony (crown kept by the leyenda, not the law)
  L55 just punishment stated plainly at Bytca (record-supported)
  L64 hypothesis irony toward the powerful, conspiracy still attributed
  L73 victims: pity/respect in ONE clean stroke, then narrative moves
  L79 closing: epic open door, no lament

Irony targets the powerful / liars / the monster myth — never the victims.
Validates: no digits, ramp unchanged (emotions untouched), estimate shown.
"""
import copy
import re
from pathlib import Path

import yaml

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
OUT = ROOT / "tests/e2e/chapter-short-test"

EDITS = {
    24: "Y el número empieza a crecer, de boca en boca. Primero son decenas, después cientos, y la cifra crece sola, sin que nadie la pare ni la cuente.",
    27: "La llaman la primera asesina serial de la historia. Un título grande, de imprenta y de feria, para una condesa encerrada tras un muro, sin juicio que la oyera.",
    29: "Y llega la imagen más terrible: la condesa se baña en sangre para seguir joven. La juventud eterna, comprada a ese precio: ese es el secreto de su rostro que no envejece.",
    34: "Muere encerrada, sola, tras años de silencio. La gran señora acaba tras un muro; la leyenda, en cambio, le guarda la corona.",
    55: "Tres de los cuatro fueron ejecutados y murieron por sentencia del tribunal. Castigo claro, dicho sin vueltas. Una, Katarína, quedó en prisión de por vida, porque contra ella pesaba menos la prueba.",
    64: "Algunos investigadores han discutido si hubo intereses de dinero y de tierras detrás del caso. Otros responden que fue el procedimiento normal de su tiempo, con la familia de la condesa mirando desde la puerta: orden impecable, por fuera.",
    73: "Queda entonces lo que los papeles sí sostienen sin temblar. Una casa de mando sin testigos, voces de muchachas maltratadas y cuatro criados juzgados en su lugar. Fueron hijas antes que números: respeto, ni una más de lástima.",  # shortened in-pass: first take rendered 27.9s (deterministic slow), this renders 15.5s
    79: "La leyenda ya cerró su puerta de un portazo, redonda y terrible. La suya queda abierta, de par en par, sobre la mesa del expediente: crúcenla ustedes, con los papeles en la mano.",
}

doc = yaml.safe_load((OUT / "segmented-v7.yaml").read_text(encoding="utf-8"))
lines = copy.deepcopy(doc["lines"])
for n, text in EDITS.items():
    old = lines[n - 1]["text"]
    assert old != text and len(text) < 300, n
    lines[n - 1]["text"] = text
    print(f"L{n}: {old}\n  -> {text}")

words = sum(len(re.findall(r"\S+", l["text"])) for l in lines)
pauses_s = sum(l["pause_after_ms"] for l in lines) / 1000.0
assert not [i for i, l in enumerate(lines) if re.search(r"\d", l["text"])]
def eff(l):
    e = l["emotion"]
    return (e["emotion"], e["intensity"]) if e else (None, 0.0)
for i in range(1, len(lines)):
    (a0, v0), (a1, v1) = eff(lines[i - 1]), eff(lines[i])
    assert abs(v1 - v0) <= 0.25 + 1e-9 and (a0 == a1 or min(v0, v1) <= 0.15 + 1e-9), i + 1
est = words / 198 * 60 + pauses_s
print(f"lines={len(lines)} words={words} pauses={pauses_s:.1f}s estimate={words}/198*60+{pauses_s:.1f}={est:.1f}s={est/60:.2f}min")

out = dict(doc)
out["episode"] = "pasado-oscuro/bathory-sell-first-v9"
out["note"] = ("v9 tone pass on v7 (operator 2026-12-16): raw/strong drama, surface irony toward the "
               "powerful, liars and the monster myth (never victims); just punishment stated plainly at "
               "Bytca where the record supports it; victims respected in one clean stroke; epic open-door "
               "closing. Only the TEXT of lines 24/27/29/34/55/64/73/79 changed vs segmented-v7.yaml; "
               "emotions/music/visual intents, order and claims unchanged. DOCUMENTOS/HIPOTESIS record "
               "discipline unchanged (conspiracy still attributed both ways).")
out["lines"] = lines
(OUT / "segmented-v9.yaml").write_text(yaml.safe_dump(out, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
(OUT / "lines-v9.yaml").write_text("".join(l["text"] + "\n" for l in lines), encoding="utf-8")
print("wrote segmented-v9.yaml + lines-v9.yaml")
