#!/usr/bin/env python3
"""S4 step 2 — one fresh ACE cue per music group, in the APPROVED direction G.

Direction G (operator-approved, prueba-prologo example G, seed 7707): epic
strident striking emotional cinematic underscore — piercing high strings,
crying solo cello/violin lead, whisper-to-fortissimo dynamic swings, brass
fanfare stabs, cinematic percussion, rising dissonant tension — NON-medieval
(explicit negatives: no medieval instruments, no hurdy-gurdy, no folk).

Per-group emphasis (task rule, 2026-12-16):
  - suspense-dark / tension  -> driving accelerating pressure (INTENSE);
  - neutral-bed              -> restrained epic underscore (still epic G);
  - calm-resolve, EPILOGUE   -> softer epic resolution but still present
                                (groups 78, 83, 85, 87 — the only soft groups,
                                operator rule: soft moments only in the epilogue);
  - calm-resolve, acts 1-3   -> reflective colour but still strong and present,
                                NO soft resolution (groups 22, 38, 47, 65, 67, 75 —
                                the task's "calm-resolve (epilogue only)" note does
                                not match the merged YAML, which carries six
                                calm-resolve groups before the epilogue; the
                                operator rule wins, they stay intense-present).

Caption = the approved G caption verbatim with two clauses inserted before its
tail: the group's emphasis and an English scene colour rendered from the
group's writer moods (colour only — never a level or a tempo the writer did
not write). bpm 96 / D minor for every group: direction G's own identity, so
the 88 cues read as ONE chapter score and the 1 s seams stay coherent.

Duration = ceil(group span) + 2 s, clamped to ACE's 10-600 s range (the
minimum binds on 10 groups whose span + 2 falls under 10 s). Seeds stable per
group: 7901 + group id (recorded in evidence/s4/cues.json). Instrumental
(" lyrics=[Instrumental] "), no vocals.

One process, one cue on the GPU at a time (serial, never kill anything else).
Resume-safe: a group whose raw wav exists AND is recorded in cues.json is
skipped. ACE-Step is a read-only runtime: nothing under /mnt/1TB/IA/ACE-Step-1.5
is written; outputs land in this run's evidence dir only.

Run:
  ACESTEP_CHECKPOINTS_DIR=/mnt/1TB/IA/ACE-Step-1.5/checkpoints \
  /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python s4_gen_cues.py
"""

import argparse
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
    os.environ.pop(k, None)

HERE = Path(__file__).resolve().parent
S4 = HERE / "evidence" / "s4"
CUES_DIR = HERE / "evidence" / "cues"          # raw cues (gitignored)
CUES_JSON = S4 / "cues.json"
GROUPS_JSON = S4 / "groups.json"
ACE_ROOT = Path("/mnt/1TB/IA/ACE-Step-1.5")
CHECKPOINT_DIR = os.environ.get(
    "ACESTEP_CHECKPOINTS_DIR", "/mnt/1TB/IA/ACE-Step-1.5/checkpoints")

BPM = 96            # direction G's own tempo, kept for every group
KEYSCALE = "D minor"  # direction G's own key, kept for every group
SEED_BASE = 7901

# The approved G caption (prueba-prologo cues.json, seed 7707) with {emphasis}
# and {colour} slots inserted before the tail.
G_CAPTION = (
    "epic strident striking emotional cinematic underscore, piercing high "
    "string accents and staccato swells, a crying solo cello and violin "
    "melodic motif that leads and soars with raw emotion, dramatic dynamic "
    "swings from whisper quiet to huge fortissimo peaks, bold brass "
    "fanfare stabs, cinematic percussion hits, rising dissonant emotional "
    "tension, {emphasis}, {colour}, strong from the first second, "
    "instrumental background music, no lyrics, no vocals, no medieval "
    "instruments, no hurdy-gurdy, no folk instruments")

E_DRIVING = "driving accelerating pressure, a relentless forward pulse"
E_RESTRAINED = "restrained epic underscore, controlled and watchful, still strong and present"
E_SOFT_RESOLVE = ("softer epic resolution, warm settling strings with quiet "
                  "dignity, still present and never silent")
E_ACT_REFLECTIVE = ("reflective and mournful in colour but still strong, "
                    "driving and present, no soft resolution")

# calm-resolve groups in the EPILOGUE (lines >= 176) get the soft treatment.
EPILOGUE_CALM_RESOLVE = {78, 83, 85, 87}
ACTS_CALM_RESOLVE = {22, 38, 47, 65, 67, 75}  # acts 1-3: intense-present, never soft


def emphasis_for(group: dict) -> str:
    gid, ctype = group["id"], group["type"]
    if ctype in ("suspense-dark", "tension"):
        return E_DRIVING
    if ctype == "neutral-bed":
        return E_RESTRAINED
    if ctype == "calm-resolve":
        if gid in EPILOGUE_CALM_RESOLVE:
            return E_SOFT_RESOLVE
        if gid in ACTS_CALM_RESOLVE:
            return E_ACT_REFLECTIVE
        raise SystemExit(f"calm-resolve group {gid} not classified — fix the "
                         "epilogue/act classification before generating")
    raise SystemExit(f"unknown cue type {ctype!r}")


# English scene colour per group, rendered from the group's writer moods +
# scene content (colour only). Keyed by group id; must cover every group.
COLOUR = {
    0: "a sealed castle at night above its village, a young girl entering with her head low, one unanswered question, a town whispering",
    1: "a war frontier at dusk, roads full of soldiers and food carts, a long war paying with men and food",
    2: "an empty table in a village house, no letter ever written, no help ever asked",
    3: "a great house as its own court, servants flinching in a corridor, the lord judging in his own home",
    4: "a young bride married to a frontier soldier, then a young widow alone at the great door, in command",
    5: "accounts and command in a widow's hands, a long table of papers, a child kept far in the yard",
    6: "a sealed charge passed hand to hand, a wax seal, the king's man taking custody of the widow",
    7: "servants parting in silence down a corridor, girls arriving with small bundles at the service door",
    8: "noble daughters sent to learn, families hiding girls behind a curtain, a name whispered on the roads, a night corridor with doors closing",
    9: "fear in a kitchen, servants working with lowered eyes, a royal order arriving in spring with papers travelling",
    10: "cold ink on an open sheet, notaries writing in a village house, her own hand's voice preserved in letters",
    11: "a closed letter on a table under low candlelight, an unopened question",
    12: "before the name, a noble child in a castle courtyard, servants working, a world that never asked her anything",
    13: "a great castle door opening slowly in cold morning light, going back before the doors close",
    14: "a noble house of maps and banners, a child learning to see command, voices that order and voices that obey",
    15: "two classes of voice, a lord gesturing above bowed servants in a courtyard",
    16: "a young noblewoman married in 1575 to a frontier soldier, a simple altar, witnesses below",
    17: "stone fortresses on hills facing south, soldiers on the walls, a war that eats the men of the road",
    18: "a young woman at a table with papers, a soldier leaving through the door, the house in her hands",
    19: "an old balance with a weight on one side only on a stone table, the law of one scale",
    20: "serfs bound to the land under hard sun, a manor court, a rope with two turns, one word worth more than a life, the custom of a whole time",
    21: "a servant climbing a dark stone stair toward a closed door, a shout that never reaches the king",
    22: "plain faces of servants looking straight ahead, hands writing a name in an old book with care, the weight people carried",
    23: "villagers handing grain carts to soldiers in the market square, the price of the war",
    24: "a peasant and a soldier walking under the same rain on different roads, a bill neither chose",
    25: "a fortress tower at sunset, a sentinel on the merlon, the southern plain, fortresses always ready",
    26: "a borderland house of war and name, a lady signing with a notary standing, her voice surviving in translated letters",
    27: "a quill on paper with clear handwriting, a firm hand that writes, she who commands on paper",
    28: "a vast self-sufficient estate, hills, villages, mills, people who see her pass, a world inside walls with its labor and fear",
    29: "a servant looking through a window at the road, the door closed behind, a secret rule no one says no to",
    30: "a castle kitchen at night, a broken plate on stone, the lord judging the one who must be judged, obedience given or paid",
    31: "a lady standing in a hall while everyone keeps their eyes down, a night window, a figure watching the dark town",
    32: "gears of an old mill turning alone, keys passed from one noble hand to another, command without a taught limit",
    33: "an ancient mirror in an empty hall, the castle's reflection, a house without brake and without mirror",
    34: "a soldier riding south at dawn, fortresses on the horizon, a war still alive calling him",
    35: "an empty hall at dusk, one candle on a long table, a silent question inside a house that obeys one voice",
    36: "a map of Hungary with the south burning, remembering the world before the doors closed",
    37: "a dirt road with an absent soldier, the house in the background, a letter unopened, the war taking someone",
    38: "news arriving on horseback, a woman reading a letter standing still, the command that remains on her shoulders",
    39: "a woman in the middle of papers and people waiting, keys and documents received with no preparation, a tutor with the boy, the only capable hand",
    40: "the castle interior and far away the king's court, two worlds, two powers",
    41: "a widow received with the gravity of her name, lawsuits over lands, an apart castle between hills, the palatine signing before the king",
    42: "a wax-sealed charge, a watchful figure among shadows outside a window, the guardian's eye that does not blink",
    43: "a fortress at rest at dawn, soldiers returning to their villages, nobles looking toward a walled city, the war finally stopped",
    44: "a castle inner courtyard, the same life as always, another lady in command, the rule that does not change",
    45: "kitchens and fields in motion, girls with bundles at the service door, families hiding daughters, a witness looking at the ground, bandaged hands, a name everyone knew",
    46: "a voice crying behind a closed door, the empty road outside, mill gears turning again, the machine running alone",
    47: "portraits of village girls with their names stitched in simple cloth, hands writing a full name with respect, persons not numbers",
    48: "a hand writing a letter in clear handwriting, a seal beside it, the lady who decided",
    49: "a sheet of paper with her signature at the end, power still in the ink",
    50: "a letter on a table, the moving world beyond the window, the court in the background",
    51: "a castle seen from far away, the machine inside invisible, the world watching from a distance",
    52: "the palatine with his men and papers, the patience of one who can wait, a sealed letter riding to the hill castle",
    53: "the guardian's charge for now, a castle that gives no accounts, a hand about to push the great door at dusk",
    54: "a table of government with seals and papers, a messenger standing, remember, and the papers enter",
    55: "two notaries with blank sheets in a village house, ink warming by a brazier, stacks of declarations, neighbors repeating word for word",
    56: "an open empty dossier, no complaint written on any sheet, the gap of the complaint",
    57: "armed men entering the great door on the twenty-ninth of December, daylight, witnesses, a scribe recording every step, a young woman still alive who can speak",
    58: "a castle window closed from inside, the lady looking at the courtyard, arrest in her own house",
    59: "papers of the house reviewed by the palatine's men, papers and messengers on the road, the case that does not stop",
    60: "four people under custody walking with eyes down, guards beside them, the people of the castle, faces known from daily labor",
    61: "a stone corridor toward a cell, the door shown not the method, numbers written in an act, thirty-six, fifty-one",
    62: "hands writing in an act, the word confession underlined with care, a confession is not proof",
    63: "an act closed with a strap, the numbers staying inside, unresolved, living with the numbers",
    64: "a market town with its court hall, the palatine's seal on the door, the case travelling to Bytca",
    65: "a tribunal hall in January, two doors, a sealed act on the table, eighty deaths charged, the punishment said plainly",
    66: "the accused's bench empty in the trial hall, an act without her name, the word spoken without her",
    67: "the trial act with the names of the accused, the girls who do not even fit in the act",
    68: "the palatine from behind before the case map, his motivation unwritten, the question the papers do not close",
    69: "deeds of land and money, documents of normal procedure, some speak of interests, others answer",
    70: "two stacks of papers facing each other, neither closing the argument, no one can prove it fully",
    71: "three papers with numbers one apart, a very young girl at the declaration bench, a hand rising before a figure, an empty chair, a book never produced, a false datum travelling",
    72: "an old copper bathtub in a dark chamber, steam, an image of legend not of fact",
    73: "papers of sixteen ten and sixteen eleven reviewed sheet by sheet, no declaration of the era speaking of blood baths, an eighteenth-century printing press",
    74: "a printed page of moralizing history by a high window, the motive arriving late, already printed, already without witnesses",
    75: "an open book with the bath page, the printing date in view, the fact without ornament",
    76: "an empty tribunal hall, the sealed act on the table, light entering slowly, the castle at sunset above its village",
    77: "a castle corridor after the trial, doors closing, the echo remaining, the last thing happened after",
    78: "an empty accused's bench, a royal letter asking for trial archived, a high window watching the town, calendar pages, a hearth tale, a closed door, the sentence never read",
    79: "stones of the castle without a lady, ivy and time at work, deeds of land changing hands, a seal withdrawn and another arriving",
    80: "a map of properties with the question of who obtained them, a line of the heir left blank, two stacks of papers without verdict",
    81: "a number leaving a paper and living in mouths, kitchen by kitchen, a mother pointing at the castle to her girl, record books doubting, an eighteenth-century printing press, a legend growing with fear",
    82: "the lady of papers fading, the vampiresa of the roads remaining",
    83: "noise of voices dying, faces of village girls each with her name, a village house with the door open waiting, hands writing names one by one with respect",
    84: "two firm papers on a table and a third left open, sealed acts, hands putting papers in their place",
    85: "a dark portrait of the lady read openly, an open window to the valley, a door left deliberately unlocked",
    86: "a table with the pieces placed, paper, legend, and an empty place facing them, three cards before the camera",
    87: "a dossier closing softly on its last page, the decision left to whoever looks, the papers have spoken",
}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", type=int, default=None,
                    help="generate a single group id (debug); default: all missing")
    args = ap.parse_args()

    sys.path.insert(0, str(ACE_ROOT))
    from loguru import logger

    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music
    from acestep.llm_inference import LLMHandler

    doc = json.loads(GROUPS_JSON.read_text(encoding="utf-8"))
    groups = doc["groups"]
    assert len(groups) == doc["group_count"]
    missing_colour = [g["id"] for g in groups if g["id"] not in COLOUR]
    if missing_colour:
        raise SystemExit(f"no colour for groups {missing_colour}")

    # Resume state: keep entries whose raw wav exists.
    meta: list[dict] = []
    if CUES_JSON.is_file():
        for e in json.loads(CUES_JSON.read_text(encoding="utf-8")):
            if (CUES_DIR / e["file"]).is_file():
                meta.append(e)
    done = {e["group"] for e in meta}

    todo = [g for g in groups if g["id"] not in done
            and (args.only is None or g["id"] == args.only)]
    if not todo:
        print(f"nothing to do: {len(meta)}/{len(groups)} cues present")
        return 0
    print(f"{len(todo)} cue(s) to generate ({len(meta)} resumed)")
    for g in todo:
        span = g["end"] - g["start"]
        dur = max(10, min(600, math.ceil(span) + 2))
        print(f"  group{g['id']} {g['type']} lines {g['first_line']}-{g['last_line']} "
              f"span {span:.1f}s -> duration {dur}s seed {SEED_BASE + g['id']}")

    CUES_DIR.mkdir(parents=True, exist_ok=True)
    S4.mkdir(parents=True, exist_ok=True)

    dit = AceStepHandler()
    msg, ok = dit.initialize_service(project_root=str(ACE_ROOT),
                                     config_path="acestep-v15-turbo",
                                     device="auto", offload_to_cpu=True)
    if not ok:
        logger.error(f"DiT init failed: {msg}")
        return 1
    logger.info(f"DiT ready: {msg}")

    llm = LLMHandler()
    msg, ok = llm.initialize(checkpoint_dir=CHECKPOINT_DIR,
                             lm_model_path="acestep-5Hz-lm-0.6B",
                             backend="pt", device="auto", offload_to_cpu=True,
                             dtype=None)
    if not ok:
        logger.error(f"LLM init failed: {msg}")
        return 1
    logger.info(f"LLM ready: {msg}")

    for g in todo:
        span = g["end"] - g["start"]
        dur = max(10, min(600, math.ceil(span) + 2))
        seed = SEED_BASE + g["id"]
        emphasis = emphasis_for(g)
        caption = G_CAPTION.format(emphasis=emphasis, colour=COLOUR[g["id"]])
        save_dir = S4 / "cues-raw" / f"cue{g['id']}-{g['type']}"
        save_dir.mkdir(parents=True, exist_ok=True)
        params = GenerationParams(
            task_type="text2music", thinking=False, caption=caption,
            lyrics="[Instrumental]", bpm=BPM, keyscale=KEYSCALE,
            timesignature="4", vocal_language="en", duration=dur,
            inference_steps=8, guidance_scale=1.0, seed=seed)
        t0 = time.time()
        result = generate_music(dit, llm, params=params,
                                config=GenerationConfig(batch_size=1,
                                                        audio_format="wav"),
                                save_dir=str(save_dir))
        if not result.success:
            logger.error(f"cue{g['id']} FAILED ({time.time() - t0:.1f}s): "
                         f"{result.status_message}")
            return 1
        src = result.audios[0].get("path") if result.audios else None
        if not src or not Path(src).exists():
            logger.error(f"cue{g['id']}: no audio at {src!r}")
            return 1
        dst = CUES_DIR / f"cue{g['id']}-{g['type']}.wav"
        shutil.copy2(src, dst)
        wall = round(time.time() - t0, 1)
        logger.info(f"cue{g['id']} {g['type']} OK ({wall}s) -> {dst}")
        meta.append({
            "group": g["id"], "type": g["type"],
            "lines": [g["first_line"], g["last_line"]],
            "moods": g["moods"],
            "span_s": [round(g["start"], 3), round(g["end"], 3)],
            "span_duration_s": round(span, 3),
            "caption": caption, "emphasis": emphasis,
            "bpm": BPM, "keyscale": KEYSCALE, "seed": seed,
            "duration_param_s": dur,
            "duration_ceil_plus_2_s": math.ceil(span) + 2,
            "clamped_min_10s": (math.ceil(span) + 2) < 10,
            "file": dst.name, "generated_from": str(src), "gen_wall_s": wall,
        })
        meta.sort(key=lambda e: e["group"])
        CUES_JSON.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                             encoding="utf-8")

    print(f"wrote {CUES_JSON} ({len(meta)} cues)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())