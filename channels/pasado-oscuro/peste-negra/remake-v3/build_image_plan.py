#!/usr/bin/env python3
"""Build the complete 92-image plan for La Peste Negra remake v3.

Enforces:
- AGENTS.md §9 image budget: 80 <= len(images) <= 100
- Full coverage of lines 1..228 (each line covered by an image or an HTML plate)
- Literal style prompt loaded through `python3 tools/load.py style dark-fantasy-animated`
- Exact preservation of the 8 smoke prompts (same id & prompt)
- Deterministic seeds (7100 + line)
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
SCRIPT_PATH = ROOT / "channels" / "pasado-oscuro" / "peste-negra" / "segmented-capitulo.yaml"
SMOKE_PATH = HERE / "smoke-prompts.json"
OUT_PLAN = HERE / "image-plan.json"
OUT_BATCH = HERE / "batch-prompts.json"


def load_style_prompt() -> str:
    res = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "load.py"), "style", "dark-fantasy-animated"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    data = yaml.safe_load(res.stdout)
    return " ".join(str(data["prompt"]).split())


NEGATIVES = (
    "no text, no lettering, no numbers, no captions, no watermark, no logo, "
    "no border, no map, no chart, no diagram, no collage, no modern objects, "
    "no photorealistic 3D, no deformed hands, no beak plague mask."
)

COMP_BASE = (
    "Composition: 16:9 widescreen, main subject centered in the middle vertical third "
    "safe for 9:16 vertical cropping, calm quiet lower foreground and left side "
    "leaving breathing room for overlays and captions."
)

# 92 unique generated scenes covering the entire 228-line documentary.
# Tuple format: (primary_line, covers_lines, category, light, setting, scene, camera_motion)
# light: "leyenda" (ember/warm accents) | "registro" (slate/cool archival)
SHOT_SPECS = [
    # --- PROLOGUE (L001–L023) ---
    (1, [1, 2, 3], "puerto", "leyenda",
     "14th-century Mediterranean, Messina harbor, Sicily, October 1347",
     "SMOKE", "slow push-in 6% toward central galley (FOLLOW)"),
    # L004 covered by portadilla / prologue card or route teaser
    (5, [5, 6], "barco", "registro",
     "14th-century Mediterranean open sea, 1347, medieval lateen galleys, timber harbor gates",
     "Two weathered wooden lateen galleys sailing silently across misty open water toward a distant walled port whose heavy timber sea-gate stands barred against incoming ships",
     "gentle horizontal drift left-to-right (FOLLOW)"),
    (7, [7, 8], "interior", "leyenda",
     "14th-century Italian town house and market square, 1347, rough oak table, clay bowls, timber stalls",
     "Silent abandoned medieval dining room seen through an open doorway, a bare wooden table with untouched clay bowls and empty stools, cold pale afternoon light falling across dust motes and quiet stone floor",
     "static observational hold, micro push-in 4% (ORIENT)"),
    (10, [9, 10, 11], "multitud", "leyenda",
     "14th-century Italy, fortified medieval town gate, 1348",
     "SMOKE", "slow withdraw 5% widening onto stone arch (WITHDRAW)"),
    (12, [12, 13], "ciudad", "registro",
     "14th-century walled town ramparts, 1347, stone battlements, plain steel kettle helmets, wooden spears",
     "Medieval watchmen in dull wool tunics and simple steel helmets leaning on the stone parapet, peering anxiously down an empty fog-draped road with no army or banners in sight, gray overcast light",
     "slow push-in 5% over shoulder toward horizon (ORIENT)"),
    (14, [14, 15, 16], "interior", "registro",
     "14th-century hospice hall, 1347, stone arches, straw beds, coarse linen sheets, dim beeswax candle",
     "Long quiet vaulted medieval infirmary room with empty wooden cots and crumpled unbleached linen sheets, long pale twilight shadows stretching from tall narrow stone windows across flagstones",
     "slow lateral drift along empty beds (WITHDRAW)"),
    (17, [17, 18, 19], "puerto", "registro",
     "14th-century Mediterranean port quay, 1347, weathered oak pier, wooden cargo crates, rope coils",
     "Wide somber view of a fog-shrouded stone quay where medieval porters carry timber crates off a moored galley while distant iron port gates swing shut too late, cold gray coastal light",
     "slow push-in 6% toward gangplank (REVEAL)"),
    (20, [20, 21, 23], "barco", "leyenda",
     "14th-century Messina bay, Sicily, dusk 1347, Genoese wooden galley, stone headland",
     "Single dark medieval wooden galley silhouetted drifting away from a quiet stone harbor headland into vast twilight sea under low bruised slate clouds, one dim lantern glowing at the stern",
     "slow pull-back 7% into dark sea (WITHDRAW)"),

    # --- ACT I: CAFFA TO MESSINA & GENOA (L024–L074) ---
    # L024 full-page HTML map 1: Mediterranean highway
    (25, [25, 26, 27], "barco", "registro",
     "14th-century Mediterranean Sea, 1346, Genoese and Venetian merchant galleys, canvas sails, wooden barrels",
     "Three medieval wooden merchant galleys with billowing lateen sails cutting across choppy slate-blue Mediterranean waters under a wide cool overcast sky, cargo bundles lashed neatly on deck",
     "slow pan following fleet wake (ORIENT)"),
    (28, [28], "ciudad", "registro",
     "14th-century Bosphorus strait, Constantinople hills, 1346, Byzantine dome silhouettes, timber hulls",
     "Medieval wooden merchant ships gliding through the narrow misty strait of the Bosphorus with tiered stone hills and rounded Byzantine church domes rising in pale slate silhouette behind them",
     "slow horizontal drift across strait (ORIENT)"),
    (29, [29, 30], "ciudad", "leyenda",
     "14th-century Crimea, Genoese stone fortress port of Caffa, 1346",
     "SMOKE", "slow push-in 6% toward cliffside keep (ORIENT)"),
    (31, [31, 32], "multitud", "registro",
     "14th-century Crimean trade gate outside Caffa, 1346, camel caravan, Italian wool cloaks, leather saddles",
     "Weary merchants in coarse wool tunics inspecting woven cloth beside kneeling laden camels outside the limestone gate of a Genoese trading post, dry windswept steppe hills behind under pale sky",
     "slow drift right across caravan (RELATE)"),
    (33, [33, 34, 35], "multitud", "leyenda",
     "14th-century Crimean steppe outside Caffa walls, 1346, Mongol wool felt tents, recurve bows, steppe horses",
     "Dark ranks of mounted medieval steppe horsemen wearing leather lamellars and holding wooden recurve bows watching from a dry ridge above stone fortress walls, hundreds of felt camp tents below in dusk haze",
     "slow push-in 5% toward besieged walls (APPROACH)"),
    (36, [36, 37, 38], "interior", "leyenda",
     "14th-century steppe siege camp, 1346, inside dark felt yurt tent, woven rugs, dying oil lamp",
     "Somber interior of a shadowy felt campaign tent at dawn, two feverish medieval warriors resting on straw mats beneath thick dark wool felts, cold gray mist creeping past the tent flap against faint ember glow",
     "slow quiet hold, micro drift 4% (REVEAL)"),
    (39, [39], "close-up", "registro",
     "14th-century northern Italy, monastic stone cell, 1348, beeswax candle, oak lectern, quill, dark wool habit",
     "Close-up of a weathered medieval scribe hunched over a dark oak lectern holding a goose-feather quill beside blank parchment in faint amber candlelight, deep cold stone shadows behind",
     "slow push-in 5% toward quill (ORIENT)"),
    (40, [40, 41, 42], "asalto", "leyenda",
     "14th-century siege of Caffa, 1346, heavy timber counterweight trebuchet, limestone battlements, dusk",
     "Giant medieval wooden counterweight trebuchet framed starkly against a dark stormy dusk sky outside limestone ramparts, tense rope rigging pulled taut by small silhouetted figures, brooding mist and ash",
     "slow tilt-drift up wooden arm (APPROACH)"),
    (43, [43, 44], "puerto", "leyenda",
     "14th-century Caffa wooden pier at night, 1346, lateen galleys, hemp mooring ropes, iron lanterns",
     "Hurried medieval sailors in rough wool tunics untying thick hemp mooring ropes and hoisting triangular linen sails beside a dimly lit wooden pier under deep cold midnight clouds",
     "slow drift right toward departing bow (FOLLOW)"),
    # L045 full-page HTML map 2: Caffa -> Constantinople -> Aegean -> Messina
    (46, [46, 47], "interior", "leyenda",
     "14th-century Genoese galley lower hold at sea, 1347, dark oak ribs, wooden oars, oil lantern",
     "Cramped dim lower deck of a medieval wooden galley at night, exhausted bare-headed sailors slumped beside massive stacked oars in charcoal shadows, one swinging iron lantern casting weak warm light",
     "slow push-in 5% down deck aisle (SUBJECTIVE)"),
    (48, [48, 49, 50], "ciudad", "registro",
     "14th-century Constantinople waterfront, 1347, massive stone sea walls, domed Byzantine masonry, Golden Horn",
     "Monumental medieval stone walls and low weathered domes of Constantinople looming above dark misty harbor waters, quiet empty quayside and dim candlelit arches under somber overcast sky",
     "slow horizontal drift across sea wall (ORIENT)"),
    (51, [51, 52], "barco", "leyenda",
     "14th-century Aegean Sea, summer 1347, lone wooden medieval galley, torn linen sails, barren islands",
     "Weary medieval wooden galley drifting slowly past jagged arid limestone islands under a bleached pale haze, half its heavy oars hanging unevenly over gray-blue water, deep quiet dread",
     "slow drift following weakened oar-stroke (FOLLOW)"),
    (53, [53, 54], "barco", "leyenda",
     "14th-century galley deck at twilight, 1347, weathered plank deck, coiled hemp ropes, shrouded canvas bundle",
     "Empty rain-slick wooden deck of a drifting medieval galley at blue twilight, broken oars resting beside slack rigging and quiet dark canvas shapes against an empty slate horizon",
     "slow pull-back 6% emphasizing empty deck (WITHDRAW)"),
    (55, [55, 56], "paisaje", "registro",
     "14th-century Sicilian coast near Messina, October 1347, jagged limestone mountains, coastal fog",
     "Steep dark mountainous coast of Sicily emerging faintly through thick cold silver morning fog, calm dark sea below with a faint tiny harbor tower appearing on the distant shore",
     "slow push-in 5% toward coastline (APPROACH)"),
    (57, [57, 58, 59], "puerto", "leyenda",
     "14th-century Messina stone pier, October 1347, rough wool tunics, dock crates, docked Genoese galley",
     "Anxious cluster of medieval dockworkers and cloaked townspeople peering cautiously from a stone pier toward the silent deck of a moored wooden galley where slumped figures rest beneath dark sails",
     "slow push-in 6% toward galley rail (REVEAL)"),
    (60, [60], "close-up", "registro",
     "14th-century Sicily, medieval monastic writing room, late 1347",
     "SMOKE", "slow push-in 5% toward chronicler eyes (SUBJECTIVE)"),
    (61, [61, 62], "multitud", "leyenda",
     "14th-century Messina stone pier at night, late 1347, iron pikes, tarred torches, wooden galley",
     "City watchmen in plain steel helmets raising iron-tipped spears and flickering wooden torches along a dark stone quay, gesturing furiously outward toward a moored galley pulling back into black water",
     "slow drift right along pike line (APPROACH)"),
    (63, [63, 64], "ciudad", "leyenda",
     "14th-century Messina narrow stone alley, late 1347, planked shutters, timber doors, iron wall bracket",
     "Deserted cobbled Sicilian back-street lined with rough plaster walls and freshly nailed wooden window shutters, one dim lantern hanging above a barred doorway under deep cold shadows",
     "slow pull-back 5% down empty lane (WITHDRAW)"),
    (65, [65, 66, 67], "paisaje", "leyenda",
     "14th-century Sicilian hillside olive grove, late 1347, gnarled dry olive trees, dusty hill path",
     "Small distant line of medieval families carrying linen bundles trudging slowly uphill along a rocky path between gnarled silver-gray olive trees beneath a vast heavy slate sky",
     "slow lateral drift following ascent (FOLLOW)"),
    (68, [68, 69, 70], "paisaje", "registro",
     "14th-century Corsican rocky coastline, late 1347, stone watchtower, signal smoke, Tyrrhenian Sea",
     "Lonely medieval coastal watchtower perched on dark cliffs above choppy gray waves, a thin plume of dark warning smoke rising into overcast wind while a tiny galley passes far out at sea",
     "slow drift left-to-right past cliff (ORIENT)"),
    (71, [71, 72, 73], "puerto", "leyenda",
     "14th-century Genoa harbor stone seawall at night, December 1347, tall masonry lantern tower, dark sea",
     "Fortified stone lighthouse and seawall of medieval Genoa glowing faintly in mist as small orange streaks of defensive fire-arrows arc out over black water toward distant shadowed ship silhouettes",
     "slow push-in 5% across burning arcs (APPROACH)"),
    # L074 full-page HTML map 3: Mesina -> Cerdeña/Córcega -> Génova -> Marsella -> Ródano -> Aviñón

    # --- ACT II: 1348 EUROPE & FLAGELLANTS (L075–L153) ---
    (75, [75, 76, 77], "puerto", "registro",
     "14th-century Marseille stone harbor, early 1348, moored wooden merchant hulls, quiet cobblestone quay",
     "Bleak empty old stone port of medieval Marseille under a leaden slate sky, wooden cargo ships bobbing quietly at silent piers and narrow ochre-gray shuttered houses rising behind",
     "slow push-in 5% toward empty quay (ORIENT)"),
    (78, [78, 79], "ciudad", "registro",
     "14th-century Avignon, southern France, 1348, Rhone river bend, monumental stone fortress Palace of the Popes",
     "Towering fortress-like pale limestone Palace of the Popes dominating the winding Rhone river valley in misty dusk, tall narrow buttresses and quiet bridge arches reflected in dark slate water",
     "slow pull-up drift toward palace towers (ORIENT)"),
    (80, [80, 81], "interior", "leyenda",
     "14th-century papal stone chamber, Avignon 1348, tall Gothic hearth, iron braziers, thick wool robes",
     "Grand cavernous stone chamber lit intensely by two roaring wood fires in tall iron braziers, two solemn medieval physicians in long dark wool robes standing near the hearth while deep blue-slate night fills the arched windows",
     "static high-contrast hold, micro push-in 4% (ORIENT)"),
    (82, [82, 83], "paisaje", "leyenda",
     "14th-century outskirts of Avignon, 1348, muddy consecrated field, rough wooden carts, river mist",
     "Somber fog-blanketed muddy field outside tall medieval city walls beside a calm dark river, silhouettes of monks and peasants standing quietly beside wooden wheelbarrows and fresh pale earth mounds",
     "slow wide withdraw 5% (WITHDRAW)"),
    (84, [84], "close-up", "registro",
     "14th-century Avignon stone study, 1348, polished bronze hand mirror, beeswax candle, wool scholar cloak",
     "Close-up of a weary grave medieval physician in a dark wool robe lifting a small tarnished hand mirror near his jawline in dim candlelight, tired watchful eyes set against deep charcoal stone arches",
     "static intimate portrait, micro push-in 4% (SUBJECTIVE)"),
    # L085 HTML parchment facsimile: Guy de Chauliac notes
    (86, [86, 87], "interior", "registro",
     "14th-century medieval university hall, Paris 1348, brass armillary sphere, wooden lectern, wool gowns",
     "Two scholarly medieval doctors in sober wool robes leaning over a weathered oak table holding a simple brass astrolabe and closed leather codices beneath tall cold stone-mullioned windows",
     "slow lateral drift across desk (ORIENT)"),
    (88, [88, 89, 90], "interior", "registro",
     "14th-century apothecary table, 1348, clay jars, glass vinegar vial, dried lavender bundles, ceramic bowl",
     "Still-life close view of an aged medieval apothecary table holding dark glass vials, folded white linen cloths, smoking bundles of dried herbs in a clay dish, faint thin curl of gray smoke rising against shadowed stone",
     "slow push-in 6% toward smoking herbs (REVEAL)"),
    (91, [91, 92], "ciudad", "registro",
     "14th-century Tuscan walled hill town, 1348, pale limestone bell tower, leaning tower silhouette, empty square",
     "Empty silent stone piazza of a medieval Tuscan city beneath heavy silver clouds, tall slender Romanesque bell tower rising starkly above shuttered timber windows and deserted cobblestones",
     "slow pull-back 5% across empty piazza (WITHDRAW)"),
    (93, [93, 94], "ciudad", "leyenda",
     "14th-century Florence skyline from stone hillside, 1348, Arno bridge, tall Gothic bell tower, dusk",
     "Sweeping dusk panorama of medieval Florence crowned by its narrow stone bell tower and terracotta roofs, low pale chimney smoke drifting across muted slate-amber clouds as silence settles over the river",
     "slow horizontal pan over skyline (ORIENT)"),
    (95, [95, 96, 97], "interior", "leyenda",
     "14th-century Florentine stone courtyard and doorway, 1348, overturned wooden chair, untouched oak table",
     "Quiet shadowed medieval noble hall with a half-abandoned timber dining table, overturned stool and open doorway leading onto an empty stone alley lit by dying amber sun",
     "slow drift from table toward open door (WITHDRAW)"),
    (98, [98, 99, 100], "interior", "registro",
     "14th-century Franciscan stone cloister, Italy 1348, arched walkway, dry courtyard well, open wooden doors",
     "Deserted medieval stone monastery cloister after rain, tall rhythmic gothic arches framing a silent courtyard well and unlatched chapel doors under cold overcast diffused light",
     "slow drift down empty arcade (WITHDRAW)"),
    (101, [101, 102], "multitud", "leyenda",
     "14th-century Florentine dark alley at night, 1348, two-wheeled wooden handcart, linen shrouds, tall gate",
     "Two grim cloaked figures pushing a heavy two-wheeled wooden cart covered in plain rough cloth along a narrow rain-slick cobblestone street toward an arched city gate at midnight, distant warm torch reflection",
     "slow follow pan behind cart (FOLLOW)"),
    (103, [103, 104], "ciudad", "registro",
     "14th-century Venice waterfront piazza, 1348, arched stone arcade, moored wooden flat-bottom boats, fog",
     "Eerily empty medieval Venetian lagoon quay in thick slate-gray fog, dark wooden flat-bottom boats bobbing silently against weathered oak mooring posts before quiet pale Gothic arcades",
     "slow lateral drift along water edge (ORIENT)"),
    (105, [105, 106, 107], "barco", "registro",
     "14th-century Venetian lagoon island, 1348, distant low brick islet, anchored merchant galley, sandbar reeds",
     "Isolated medieval merchant galley anchored far off a flat reed-fringed lagoon island in cold misty twilight, calm dark slate water separating ship from city while a quiet yellow cloth pennant droops from the mast",
     "static wide establishing, micro push-in 4% (ORIENT)"),
    (108, [108, 109], "ciudad", "leyenda",
     "14th-century Venetian narrow stone canal bridge, 1348, arched brick bridge, closed wooden shutters, mist",
     "Quiet fog-choked secondary canal beneath a humpbacked medieval stone bridge in Venice, shuttered timber windows reflecting dimly in still dark green-gray water",
     "slow push-in 5% under bridge arch (WITHDRAW)"),
    (110, [110, 111, 112], "multitud", "leyenda",
     "14th-century mountain road outside Pistoia, 1348, sharpened timber barricade, stone gate, crossbows",
     "Armed medieval sentries standing behind a rough sharpened log barricade and stone archway aiming wooden crossbows down a misty mountain path where weary travelers kneel humbly in the dust",
     "slow push-in 5% along sightline (APPROACH)"),
    (113, [113, 114, 115], "ciudad", "leyenda",
     "14th-century Milan narrow street, 1348, fresh brick and pale mortar masonry sealing an oak doorway",
     "Two somber medieval masons carefully laying fresh rough brick and wet lime mortar across the arched oak entrance of a stone house under muted overcast light while two silent guards stand watch nearby",
     "static austere hold, micro push-in 5% (REVEAL)"),
    (116, [116, 117], "paisaje", "registro",
     "14th-century Western European open wheat field, summer 1348, unharvested golden-brown grain, iron sickle",
     "Wide silent ripe medieval wheat field bending flat in cold wind without a single harvester, a lone rusted wooden-handled iron sickle resting abandoned on a dirt furrow under pale overcast sky",
     "slow horizontal drift across empty wheat (WITHDRAW)"),
    (118, [118, 119, 120], "interior", "registro",
     "14th-century rural stone abbey choir and belfry, 1348, wooden choir stalls, hemp bell rope",
     "Silent medieval abbey interior with dark oak stalls deserted beneath tall stone lancet windows, thick woven hemp rope hanging motionless down the center of the dusty nave in dim silver light",
     "slow tilt-drift up motionless bell rope (WITHDRAW)"),
    (121, [121, 122], "paisaje", "registro",
     "14th-century European dirt crossroads, 1348, weathered stone wayside cross, empty timber stalls",
     "Desolate medieval countryside road branching outward past a moss-stained stone wayside cross into mist-filled rolling hills, cold pale dawn light stretching over empty rutted wheel-tracks",
     "slow pull-back 6% widening horizon (WITHDRAW)"),
    (124, [124, 125], "ciudad", "registro",
     "14th-century northern Europe river valley, 1348, stone Rhine hilltop keep, foggy river docks",
     "Brooding medieval stone castle perched high on misty forested cliffs above a winding cold northern river under heavy pale winter clouds, silent docks waiting below",
     "slow horizontal pan along river valley (ORIENT)"),
    (126, [126], "barco", "registro",
     "14th-century English Channel, summer 1348",
     "SMOKE", "slow push-in 6% toward cog prow (FOLLOW)"),
    (127, [127, 128], "puerto", "registro",
     "14th-century English coastal hamlet Melcombe, Dorset, 1348, thatch cottages, wooden skiffs, muddy quay",
     "Humble medieval English fishing harbor with low thatched timber cottages lining a wet shingle cove, small clinker wooden boats pulled ashore and gray Atlantic mist clinging to low green hills",
     "slow lateral drift along cove (ORIENT)"),
    (129, [129, 130], "ciudad", "leyenda",
     "14th-century medieval London street and Tower silhouette, autumn 1348, mud lane, timber overhanging eaves",
     "Narrow rain-drenched medieval London lane framed by crooked dark half-timbered upper floors and thick mud below, distant square stone keep of the Tower emerging dimly in charcoal rain mist",
     "slow push-in 6% down muddy street (APPROACH)"),
    (131, [131, 132], "paisaje", "registro",
     "14th-century outskirts of London, Smithfield field, 1348, dark trenches, damp grass, gray overcast",
     "Wide somber view of freshly dug earth trenches across a bleak rain-soaked meadow outside medieval London stone walls, wooden shovels planted upright in wet clay, no graphic bodies visible, pure heavy sorrow",
     "static wide solemn hold (WITHDRAW)"),
    (133, [133, 134], "multitud", "leyenda",
     "14th-century wet English forest lane, 1348, cloaked mounted noble riders, wool banners, cold rain",
     "Hurried royal medieval riding party cloaked in dark damp wool galloping fast along a muddy forest track under slanted slate rain, trees arching overhead in deep shadow",
     "slow pan right following riders (FOLLOW)"),
    (135, [135, 136, 137], "ciudad", "leyenda",
     "14th-century medieval Paris river bridge, 1348, tightly stacked half-timbered houses, tall stone cathedral",
     "Crowded medieval wooden bridge over the misty Seine lined with dark soot-stained gable houses and drifting hearth smoke, austere twin Gothic cathedral towers rising somberly against a lead-gray sky",
     "slow push-in 5% toward cathedral silhouette (ORIENT)"),
    (138, [138], "close-up", "leyenda",
     "14th-century cathedral stone carving relief, 1348, shadowed alcove, worn limestone, candle glow",
     "Atmospheric close view of weathered medieval carved stone cloister relief silhouetted by low flickering amber candlelight in a dark chapel niche, suggesting mortality and dread without legible letters",
     "slow push-in 5% into carved shadow (REVEAL)"),
    (140, [139, 140], "cortejo", "leyenda",
     "14th-century Rhineland, medieval German walled town street, 1349",
     "SMOKE", "slow push-in 6% toward leading torch (APPROACH)"),
    (141, [141, 142, 143], "multitud", "leyenda",
     "14th-century German cobblestone market square, 1349, half-timbered eaves, plain torches, kneeling crowd",
     "Circular dusk gathering of solemn hooded penitents standing inside a crowded medieval town square lit by flickering low torches, townspeople kneeling anxiously along dark wet cobblestones at the edge, restrained non-graphic framing",
     "slow wide push-in 5% toward circle center (SUBJECTIVE)"),
    (144, [144, 145], "multitud", "leyenda",
     "14th-century medieval stone village well at night, 1349, timber bucket winch, flickering orange torches",
     "A tense suspicious cluster of townspeople illuminated by harsh flaring orange torchlight crowding closely around a stone public well in a shadowed midnight square, dark fearful faces turned toward the water",
     "slow push-in 6% toward stone well rim (APPROACH)"),
    (148, [146, 147, 148, 149], "paisaje", "leyenda",
     "14th-century Rhine river town wall, February 1349, winter twilight, dark embers rising into snow haze",
     "Wide somber view outside medieval stone ramparts at winter dusk where tall dark plumes of ash smoke and distant muted orange glow rise starkly behind silhouetted battlements under cold falling ash",
     "static solemn wide, micro pull-back 4% (WITHDRAW)"),
    (150, [150, 152], "interior", "registro",
     "14th-century Avignon papal throne chamber, 1349, carved oak seat, heavy red wax seal, stone arch",
     "Elderly medieval pope seated gravely on a carved wooden throne pressing a heavy round lead seal onto a folded plain parchment beside a single candle while a hooded courier stands ready in deep shadow",
     "slow push-in 5% toward seal (ORIENT)"),
    # L151 HTML facsimile: papal bull seal card
    (153, [153], "paisaje", "registro",
     "14th-century Rhineland winter valley, 1349, snow-dusted charred timber beams, frozen river bank",
     "Bleak quiet winter morning over a snow-dusted European valley beside a dark icy river, silent ruined stone chimneys standing blackened beneath soft pale falling snow",
     "slow pull-back 6% over snow (WITHDRAW)"),

    # --- ACT III: MICROSCOPIC REVEAL & NORTHWARD WAVE (L154–L177) ---
    # L154 covered by Act III portadilla (HTML_PLATES)
    (155, [155, 156], "interior", "registro",
     "14th-century Paris stone observatory room, 1348, tall arched window, night stars, glass flask",
     "Somber medieval scholar silhouetted at a high narrow stone window peering upward into a deep cold indigo starry sky while unexamined glass flasks sit quietly on a shadowed oak desk behind him",
     "slow tilt up toward cold stars (ORIENT)"),
    (157, [157], "macro-cientifica", "registro",
     "Stylized 2D ink-wash illustrated natural-history plate aesthetic, deep slate dark backdrop, zero labels",
     "Minimalist artistic ink-wash close-up illustration of delicate pale rod-shaped microscopic silhouettes suspended inside a translucent slate-gray sphere lit faintly from the side like an antique naturalist study, pure atmospheric texture",
     "slow micro push-in 6% (REVEAL)"),
    (158, [158], "macro-cientifica", "registro",
     "14th-century merchant ship cargo hold, 1347",
     "SMOKE", "slow push-in 6% toward black rat (REVEAL)"),
    (159, [159, 160], "macro-cientifica", "registro",
     "Illustrated ink-wash natural-history plate aesthetic, coarse dark rat fur and dusty straw floor, 1347",
     "Intimate macro illustration of a tiny dark medieval flea crouched sharply among bristled charcoal-brown fur strands and dry golden-gray straw fibers, crisp ink outlines and cool diffused side lighting",
     "slow micro push-in 6% onto flea silhouette (REVEAL)"),
    (161, [161, 162], "puerto", "registro",
     "14th-century medieval warehouse dock, 1347, stacked wool bales, coarse linen grain sacks, rope",
     "Dim bustling dockside storehouse corner stacked high with rough burlap grain sacks and wool bales beside coiled hemp rope, faint shafts of gray daylight showing dust and shadow where workers lean resting",
     "slow horizontal drift across cargo stacks (RELATE)"),
    (163, [163, 164], "interior", "leyenda",
     "14th-century stone bedchamber, 1348, crumpled linen bedsheet, coarse dark wool cloak, dim dusk window",
     "Tense muted scene inside a gloomy medieval bedroom where a hooded physician draws back cautiously a step from a pale coughing patient shrouded beneath dark gray wool blankets, faint cold window beam cutting across dust",
     "slow withdraw 5% away from sickbed (WITHDRAW)"),
    (165, [165], "interior", "leyenda",
     "14th-century Western Europe, humble medieval stone-and-timber house interior, 1348",
     "SMOKE", "static somber hold, micro push-in 4% (ORIENT)"),
    (166, [166], "puerto", "registro",
     "14th-century wet stone harbor bollard at night, 1347, thick wet braided hemp mooring rope, dark water",
     "Low-angle nocturnal close-up of a thick wet braided hemp mooring hawser stretching from a dark stone quay bollard out into harbor darkness, the crisp silhouette of a single black rat carefully balancing along the rope",
     "slow follow drift along rope toward shore (REVEAL)"),
    (167, [167, 168, 169], "paisaje", "leyenda",
     "14th-century bleak European hilltop crossroads at dusk, 1348, ancient stone marker, rolling gray fog",
     "Moody wide vista of an empty crossroads beneath brooding twilight fog where a lone tall dark cloaked figure stands faintly silhouetted atop a misty hill beside a weathered stone marker, timeless medieval atmosphere",
     "slow pull-back 6% into dusk mist (WITHDRAW)"),
    # L170 full-page HTML map 4: Noruega/Báltico 1349 -> Moscú 1351
    (171, [171, 172, 173], "barco", "registro",
     "14th-century Norwegian rocky fjord coast, late 1349, jagged granite reefs, torn square linen sail, ice haze",
     "A weathered medieval wooden ship tilted helplessly stranded on jagged dark Norwegian coastal rocks inside a cold slate fjord, ragged sails snapping faintly in wind as two wary fishermen hesitate far off in a small wooden rowboat",
     "slow push-in 6% toward stranded hull (APPROACH)"),
    (174, [174, 175], "ciudad", "registro",
     "14th-century Moscow wooden Kremlin ramparts, 1351, timber palisade towers, dense spruce forest, snowstorm",
     "Early medieval dark oak timber fortress walls and steep wooden watchtowers rising dimly above snow-laden pine forests through drifting pale slate blizzard haze at dusk",
     "slow horizontal drift across timber walls (ORIENT)"),
    (176, [176, 177], "paisaje", "leyenda",
     "14th-century Central European plains at dawn, 1352, empty fields, weathered stone cross, soft spring light",
     "Quiet expansive dawn breaking across hushed medieval meadows with tiny pale green spring shoots beside an old mossy stone cross, gentle muted amber sunrise clearing lingering slate mist",
     "slow pull-back 6% opening wide sky (WITHDRAW)"),

    # --- EPILOGUE: TOLL, FEUDAL BREAK & MEMORY (L178–L228) ---
    (178, [178], "paisaje", "registro",
     "14th-century rural European cemetery, 1352, simple leaning wooden crosses, wet green grass, gray clouds",
     "Somber silent medieval churchyard strewn with rows of simple weathered wooden crosses slick with cold rain, misty barren hillsides receding quietly behind under an overcast silver sky",
     "static solemn hold (WITHDRAW)"),
    # L179 full-page HTML timeline 1: 1346–1352
    (180, [180, 181, 182, 184], "paisaje", "leyenda",
     "14th-century abandoned Tuscan stone village, 1352, collapsed timber roofs, dry wheat weeds, stone arches",
     "Haunting daylight view of a deserted medieval hillside hamlet where ruined stone houses stand open to the wind with sagging oak rafters, ivy creeping across empty arched doorways and overgrown terraces",
     "slow drift past silent doorways (WITHDRAW)"),
    # L183 HTML parchment facsimile: parish register with crossed-out lines
    (185, [185, 186, 187], "paisaje", "registro",
     "14th-century medieval rural estate, 1352, overgrown grain field, lone mounted noble silhouette",
     "Solitary medieval lord on horseback wearing a dark fur-trimmed wool cloak halting silently at the edge of an immense unharvested golden-brown grain field stretching empty toward misty hills",
     "slow wide withdraw 5% (WITHDRAW)"),
    (188, [188, 189, 190], "paisaje", "leyenda",
     "14th-century English country road, 1352, peasant with iron hoe, walking family, soft morning light",
     "Dignified medieval peasant standing firmly in a sunlit dirt lane resting a wooden-handled iron hoe over his shoulder while a free family walks calmly past him toward distant green hills",
     "slow push-in 5% toward peasant silhouette (RELATE)"),
    # L191–L192 HTML evidence card: Statute of Labourers / royal decree
    (193, [193], "multitud", "registro",
     "14th-century medieval market square, 1353, burlap grain sacks, wooden scales, wool tunics",
     "Two determined grain merchants in weathered wool hats negotiating intently beside open sacks of pale wheat and a hanging iron balance scale beneath stone market arcades in crisp afternoon light",
     "slow lateral drift across scale (ORIENT)"),
    (194, [194, 195, 196], "multitud", "leyenda",
     "14th-century English and French peasant uprising, late 14th century, wooden pitchforks, stone bridge, keep",
     "Restless mass of medieval peasants carrying iron scythes and wooden pitchforks marching firmly toward a misty stone river bridge and tall feudal keep under dramatic brooding storm clouds",
     "slow push-in 6% toward advancing crowd (APPROACH)"),
    (197, [197, 198], "interior", "leyenda",
     "14th-century medieval urban blacksmith workshop, late 14th century, glowing hearth forge, leather apron, anvil",
     "Warm glowing blacksmith workshop where a seasoned artisan and young apprentice hammer shaped iron beside leather bellows, muted amber forge fire contrasting softly against dusty cool slate shadows",
     "slow drift past anvil glow (RELATE)"),
    (199, [199, 200, 201], "interior", "registro",
     "14th-century towering Gothic stone cathedral interior, late 14th century, empty oak pews, tall candles",
     "Immense echoing medieval cathedral nave shrouded in cool blue-gray shadow, endless rows of empty wooden benches leading toward a tiny distant altar flickering softly with lone tall beeswax candles",
     "slow pull-back 6% emphasizing vast emptiness (WITHDRAW)"),
    (202, [202, 203, 204], "interior", "registro",
     "14th-century humble rural stone chapel, late 14th century, kneeling peasants, plain wooden altar, sunlight",
     "Quiet plain village stone chapel where a handful of ordinary medieval men and women kneel heads bowed together beside a simple wooden altar bathed in a pale slant of diffused window light",
     "static humble hold, micro push-in 4% (RELATE)"),
    (205, [205, 206, 207, 208], "interior", "leyenda",
     "14th-century cathedral stone wall tomb and ossuary niche, late 14th century, pale carved marble, spent candle",
     "Atmospheric low-angle study of a serene medieval carved marble effigy tomb in quiet slate twilight, a melted stub of wax candle casting a tiny pale warm glow beside a stone skull sculpture in deep shadow",
     "slow lateral drift across carved stone (ORIENT)"),
    (209, [209, 210, 211], "interior", "registro",
     "14th-century late-medieval herbarium and apothecary room, late 14th century, iron tools, hanging dried herbs",
     "Orderly timber-beamed medieval apothecary workspace hung with neat bunches of drying medicinal plants above clean wooden tables holding brass instruments and clay mortar bowls in clear pale window light",
     "slow drift right toward daylight window (REVEAL)"),
    # L212–L213 full-page HTML timeline 2: The recurring waves (1347–1351 -> 1361 -> 3+ centuries)
    (214, [214], "ciudad", "leyenda",
     "14th-century European market square in mild spring, late 14th century, stone fountain, wooden cart, sunlit walls",
     "Hopeful understated medieval town square in soft overcast spring light, small silhouettes of villagers gathering water quietly at a carved stone fountain beside wooden supply carts and fresh green vines",
     "slow gentle pull-back 5% (ORIENT)"),
    (215, [215, 216, 217], "close-up", "leyenda",
     "14th-century humble cottage window, late 14th century, weathered peasant woman, fired clay bowl, linen coif",
     "Quiet dignified close-up portrait of a calm middle-aged medieval peasant woman with weathered caring hands cradling a plain dark ceramic bowl beside soft window daylight, restrained timeless humanity",
     "static respectful portrait, micro push-in 4% (RELATE)"),
    (218, [218, 219], "paisaje", "leyenda",
     "14th-century quiet green hillside meadow at sunset, late 14th century, small stone cross, wild pale flowers",
     "Gentle twilight meadow scattered with pale wild blossoms surrounding a simple mossy stone cross while distant hills fade peacefully into cool blue-slate dusk beneath soft amber horizon light",
     "slow pull-back 6% into dusk (WITHDRAW)"),
    (220, [220, 221, 222], "interior", "registro",
     "14th-century quiet timber archive desk at dusk, brass clasps, bound leather chronicle, warm window glow",
     "Calm contemplative view of a dark oak historian's table holding a thick closed leather-bound chronicle secured with weathered brass clasps beside rolled blank parchment and gentle evening amber light",
     "slow push-in 5% toward closed ledger (ORIENT)"),
    (223, [223, 224], "paisaje", "leyenda",
     "14th-century ruined stone rampart overlook at twilight, wildflower path opening into vast hazy horizon",
     "Lone cloaked traveler silhouette standing silently atop a low ruined medieval stone wall overgrown with soft grass, gazing outward across a wide misty valley opening beneath deep slate and pale amber twilight",
     "slow wide pull-back 6% (WITHDRAW)"),
    (225, [225, 226, 227, 228], "interior", "registro",
     "14th-century dimly lit stone archive chamber at closing hour, sealed leather case, dying tallow candle",
     "Quiet closing wide shot of a shadowed stone archive table where a single tied leather document case rests centered beneath the final low flicker of a dying tallow candle fading into deep slate stillness",
     "slow pull-back 8% fading into calm darkness (WITHDRAW)"),
]

# Lines covered strictly by full-page HTML/SVG plates (no generated image required)
HTML_PLATES = {
    4: {"kind": "portadilla", "title": "Prólogo · El barco sin soldados", "light": "leyenda"},
    22: {"kind": "route_clip", "title": "Ruta desde Mesina", "light": "registro"},
    24: {"kind": "map_full", "id": "map-01-mediterraneo", "title": "El mar, una autopista (1346–1347)", "light": "registro"},
    45: {"kind": "map_full", "id": "map-02-caffa-mesina", "title": "La derrota del regreso (12 galeras)", "light": "registro"},
    74: {"kind": "map_full", "id": "map-03-desvio", "title": "El desvío: Génova → Marsella → Aviñón", "light": "registro"},
    85: {"kind": "parchment_html", "id": "facsimile-chauliac", "title": "Notas de Guy de Chauliac (Aviñón, 1348)", "light": "leyenda"},
    123: {"kind": "route_clip", "title": "1348 · La mitad del camino", "light": "registro"},
    151: {"kind": "evidence_card", "id": "card-bula-clemente", "title": "Bulas de Clemente VI (1348–1349)", "light": "registro"},
    154: {"kind": "portadilla", "id": "portadilla-acto3", "title": "Acto III · El enemigo invisible", "light": "registro"},
    170: {"kind": "map_full", "id": "map-04-norte", "title": "Tierras heladas (1349–1351)", "light": "registro"},
    179: {"kind": "timeline_full", "id": "timeline-01-cuatro-anos", "title": "Cuatro años (1346–1352)", "light": "registro"},
    183: {"kind": "parchment_html", "id": "facsimile-parroquia", "title": "Registro parroquial · Nombres tachados", "light": "registro"},
    191: {"kind": "evidence_card", "id": "card-estatuto-1", "title": "Estatuto de los Trabajadores (1351)", "light": "registro"},
    192: {"kind": "evidence_card", "id": "card-estatuto-2", "title": "Salarios fijados por decreto real", "light": "registro"},
    212: {"kind": "timeline_full", "id": "timeline-02-oleadas", "title": "Las olas (1347–1351 → 1361 → tres siglos)", "light": "registro"},
    213: {"kind": "timeline_full", "id": "timeline-02-oleadas", "title": "Las olas (cont.)", "light": "registro"},
}


def main() -> int:
    style_prompt = load_style_prompt()
    smoke_items = json.loads(SMOKE_PATH.read_text(encoding="utf-8"))
    smoke_by_line = {it["line"]: it for it in smoke_items}

    images = []
    covered = set(HTML_PLATES.keys())

    for primary, covers, category, light, setting, scene, motion in SHOT_SPECS:
        img_id = f"line-{primary:03d}"
        if scene == "SMOKE":
            it = smoke_by_line[primary]
            prompt = it["prompt"]
            seed = it["seed"]
        else:
            light_cue = (
                "subtle warm amber candle or hearth accent balanced against cold slate shadows"
                if light == "leyenda"
                else "cool archival overcast slate-gray light with restrained neutral ink washes"
            )
            prompt = (
                f"{style_prompt}. "
                f"Setting: {setting}, strict period accuracy, period-correct materials and clothing, zero anachronisms. "
                f"Scene: {scene}, {light_cue}. "
                f"{COMP_BASE} {NEGATIVES}"
            )
            seed = 7100 + primary

        images.append({
            "id": img_id,
            "line": primary,
            "covers_lines": covers,
            "category": category,
            "light": light,
            "camera_motion": motion,
            "seed": seed,
            "model": "nano2-lite",
            "aspect": "16:9",
            "source": "smoke" if scene == "SMOKE" else "batch",
            "prompt": prompt,
        })
        for ln in covers:
            covered.add(ln)

    # Validate AGENTS.md §9 budget
    count = len(images)
    if not (80 <= count <= 100):
        print(f"ERROR: image count {count} outside AGENTS.md §9 [80..100]", file=sys.stderr)
        return 1

    # Validate full coverage of lines 1..228
    missing = sorted(set(range(1, 229)) - covered)
    if missing:
        print(f"ERROR: uncovered lines: {missing}", file=sys.stderr)
        return 1

    # Save master plan
    plan = {
        "episode": "pasado-oscuro/peste-negra/remake-v3",
        "format": "hybrid",
        "budget_rule": "80..100 (AGENTS.md §9)",
        "total_images": count,
        "smoke_images": sum(1 for i in images if i["source"] == "smoke"),
        "batch_images": sum(1 for i in images if i["source"] == "batch"),
        "total_script_lines": 228,
        "html_plates": {str(k): v for k, v in sorted(HTML_PLATES.items())},
        "images": images,
    }
    OUT_PLAN.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Save flat runnable batch (includes all 92; run_prompts.py skips already-generated smoke PNGs)
    OUT_BATCH.write_text(json.dumps(images, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK total_images={count} (smoke={plan['smoke_images']}, batch={plan['batch_images']}) html_plates={len(HTML_PLATES)} missing=0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
