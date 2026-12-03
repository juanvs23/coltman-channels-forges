"""flows resolve — a regime's graph, resolved and validated, or a refusal.

Usage:
    python3 tools/flows.py <regime> [--json|--text]

Reads flows/contract.yaml (the closed vocabulary), the regime's flow under
flows/regimes/, its `include` (today: tail), and the regime's declared
dramatisation from catalogs/research/. It prints the resolved graph, or it
refuses — a refusal names the offending value and the exit.

This tool reads no model, calls no tool, opens no network and writes no
file: it reads YAML and prints, the same idiom as validate.py and load.py.
It never executes a stage — AGENTS.md §7 holds.

Laws (odd/tasks/flows.md):

    V1  every actor resolves: operator, oficio:<name> in agents/,
        or tool:<path> in tools/
    V2  every stage declares a transition for every outcome it can produce
    V3  every transition targets a stage that exists (or `end`)
    V4  every loop declares its budget (max_attempts or revision_budget)
    V5  the writer's dramatisation gate vs the regime's declared
        dramatisation. A gate the writer refuses is FLAGGED in the output
        and still exits 0: the flow document is valid, the refusal belongs
        to the write stage, and naming it here moves that refusal from
        after the research is paid to the moment the flow is read

Exit codes: 0 the graph holds · 1 a refused law · 2 usage or unknown regime.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
FLOWS = ROOT / "flows"
REGIMES = FLOWS / "regimes"


def refuse(reason: str, code: int) -> int:
    """One refusal line: the offending value and the exit, never a guess."""
    print(f"refused: {reason}; exit {code}", file=sys.stderr)
    return code


def load_yaml(path: Path):
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return None


def _transitions(stage) -> dict:
    if isinstance(stage, dict) and isinstance(stage.get("transitions"), dict):
        return stage["transitions"]
    return {}


def _reaches(stages: dict, src, dst) -> bool:
    """Is dst reachable from src? A stage reaches itself."""
    seen: set = set()
    stack = [src]
    while stack:
        node = stack.pop()
        if node == dst:
            return True
        if node in seen:
            continue
        seen.add(node)
        for target in _transitions(stages.get(node)).values():
            if isinstance(target, str) and target in stages:
                stack.append(target)
    return False


# ---------------------------------------------------------------- the laws


def check_v1(stages: dict, contract: dict) -> list[str]:
    kinds = list(contract.get("actor_kinds", {}).get("wired", [])) + \
        list(contract.get("actor_kinds", {}).get("planned", []))
    bad: list[str] = []
    for sid, stage in stages.items():
        actor = stage.get("actor") if isinstance(stage, dict) else None
        if actor is None:
            bad.append(f"V1 — stage {sid!r} declares no actor")
            continue
        if not isinstance(actor, str):
            bad.append(f"V1 — stage {sid!r} actor {actor!r} is not a name")
            continue
        if actor == "operator":
            continue
        kind, sep, name = actor.partition(":")
        if kind not in kinds:
            bad.append(f"V1 — actor {actor!r} has no kind in the closed set "
                       f"(operator, oficio:<name>, tool:<path>)")
            continue
        if not sep or not name:
            bad.append(f"V1 — actor {actor!r} carries no {kind} value")
            continue
        if name != Path(name).name or name in (".", ".."):
            where = "agents/" if kind == "oficio" else "tools/"
            bad.append(f"V1 — actor {actor!r} is not one name under {where}")
            continue
        if kind == "oficio" and not (ROOT / "agents" / name / "SKILL.md").is_file():
            bad.append(f"V1 — actor {actor!r} does not resolve — no agents/{name}/SKILL.md")
        elif kind == "tool" and not (ROOT / "tools" / name).is_file():
            bad.append(f"V1 — actor {actor!r} does not resolve — no tools/{name}")
    return bad


def check_v2(stages: dict, contract: dict) -> list[str]:
    flat = list(contract.get("outcomes", {}).get("wired", [])) + \
        list(contract.get("outcomes", {}).get("planned", []))
    produces = contract.get("produces", {})
    bad: list[str] = []
    for sid, stage in stages.items():
        transitions = _transitions(stage)
        expected = produces.get(sid, [])
        for outcome in expected:
            if outcome not in transitions:
                bad.append(f"V2 — stage {sid!r} declares no transition for "
                           f"outcome {outcome!r}")
        for outcome in transitions:
            if outcome not in flat:
                bad.append(f"V2 — stage {sid!r} routes on outcome {outcome!r}, "
                           f"which is not a transition key in flows/contract.yaml")
            elif outcome not in expected:
                bad.append(f"V2 — stage {sid!r} declares outcome {outcome!r} it "
                           f"cannot produce (flows/contract.yaml produces)")
    return bad


def check_v3(stages: dict, contract: dict) -> list[str]:
    terminal = contract.get("terminal", ["end"])
    bad: list[str] = []
    for sid, stage in stages.items():
        for target in _transitions(stage).values():
            if isinstance(target, str) and target in terminal:
                continue
            if not isinstance(target, str) or target not in stages:
                bad.append(f"V3 — stage {sid!r} targets unknown stage {target!r}")
    return bad


def check_v4(stages: dict, contract: dict) -> list[str]:
    order = {sid: i for i, sid in enumerate(contract.get("stage_ids", []))}
    budgets = contract.get("loop_budgets", {})
    budget_keys = list(budgets.get("wired", [])) + list(budgets.get("planned", []))
    values = budgets.get("values", {})
    bad: list[str] = []
    for sid, stage in stages.items():
        if not isinstance(stage, dict):
            continue  # V1 already refused the stage with no actor
        for target in _transitions(stage).values():
            if not isinstance(target, str) or target not in stages:
                continue  # V3 owns the unknown target
            # A loop is closed by a transition back to a stage the run has
            # already passed (or to itself) that the graph then reaches again:
            # that transition's SOURCE declares the bound (V4).
            if order[target] > order[sid]:
                continue
            if not _reaches(stages, target, sid):
                continue
            declared = [key for key in budget_keys if key in stage]
            if not declared:
                bad.append(f"V4 — stage {sid!r} closes a loop back to {target!r} "
                           f"with no budget ({' or '.join(budget_keys)})")
                continue
            for key in declared:
                value = stage[key]
                expected = values.get(key)
                if expected == "channel":
                    ok = value == "channel"
                elif expected == "positive-integer":
                    ok = isinstance(value, int) and not isinstance(value, bool) and value > 0
                else:
                    ok = False  # no declared vocabulary: refuse, never round
                if not ok:
                    bad.append(f"V4 — stage {sid!r} budget {key!r} value {value!r} "
                               f"is outside the vocabulary ({expected})")
    return bad


def check_v5(regime: str, stages: dict, contract: dict) -> tuple[list[str], dict | None]:
    write = stages.get("write")
    actor = write.get("actor") if isinstance(write, dict) else None
    if actor is None:
        return [f"V5 — flow for regime {regime!r} declares no 'write' stage to gate"], None
    if not isinstance(actor, str) or not actor.startswith("oficio:"):
        return [f"V5 — regime {regime!r} writer actor {actor!r} is not "
                f"oficio:<name>, so it has no dramatisation gate"], None
    writer = actor[len("oficio:"):]
    gate = contract.get("dramatisation_gate", {})
    if writer not in gate:
        return [f"V5 — regime {regime!r} writer {writer!r} has no declared gate "
                f"in flows/contract.yaml"], None
    regime_path = ROOT / "catalogs" / "research" / f"{regime}.yaml"
    if not regime_path.is_file():
        return [f"V5 — regime {regime!r} has no catalogs/research/{regime}.yaml "
                f"to read dramatisation from"], None
    profile = load_yaml(regime_path)
    if profile is None:
        return [f"V5 — regime {regime!r} catalogs/research/{regime}.yaml is not "
                f"readable YAML"], None
    value = profile["dramatisation"] if "dramatisation" in profile else "absent"
    known = list(gate[writer])
    if value not in known:
        return [f"V5 — regime {regime!r} declares dramatisation {value!r} — the "
                f"gate for writer {writer!r} knows only {known}"], None
    verdict = gate[writer][value]
    if verdict == "write":
        return [], {"regime": regime, "value": value, "writer": writer,
                    "verdict": "accepted", "message": None}
    if verdict == "refuse":
        message = (f"dramatisation {value!r} — writer {writer!r} REFUSED "
                   f"(flagged): the write stage of regime {regime!r} would exit 1 "
                   f"until a dramatisation is declared in catalogs/research/{regime}.yaml "
                   f"— the regime debt owns the decision; this flow resolves, exit 0")
        return [], {"regime": regime, "value": value, "writer": writer,
                    "verdict": "refused", "message": message}
    return [f"V5 — gate verdict {verdict!r} for writer {writer!r} and value "
            f"{value!r} is outside the vocabulary (write, refuse)"], None


# ---------------------------------------------------------------- resolve


def resolve(regime: str) -> tuple[dict | None, int]:
    contract_doc = load_yaml(FLOWS / "contract.yaml")
    if contract_doc is None:
        return None, refuse("flows/contract.yaml is not readable YAML", 1)
    contract = contract_doc.get("contract")
    if not isinstance(contract, dict):
        return None, refuse("flows/contract.yaml declares no contract", 1)

    flow_path = REGIMES / f"{regime}.yaml"
    flow = load_yaml(flow_path)
    if flow is None:
        return None, refuse(f"flow {regime!r} is not readable YAML", 1)

    # -- data integrity, before any law: a broken shape cannot be law-checked.
    regime_stages = flow.get("stages") or {}
    if not isinstance(regime_stages, dict):
        return None, refuse(f"flow {regime!r} stages is not a mapping", 1)
    stages = dict(regime_stages)
    includes: list[str] = []
    include = flow.get("include")
    if include is not None:
        declared = list(contract.get("includes", {}).get("wired", [])) + \
            list(contract.get("includes", {}).get("planned", []))
        if not isinstance(include, str) or include != Path(include).name \
                or include in (".", ".."):
            return None, refuse(f"flow {regime!r} include {include!r} is not one name", 1)
        if include not in declared:
            return None, refuse(f"flow {regime!r} includes {include!r} — not a declared "
                                f"include (closed: {', '.join(declared)})", 1)
        include_path = FLOWS / f"{include}.yaml"
        if not include_path.is_file():
            return None, refuse(f"flow {regime!r} includes {include!r} — no "
                                f"flows/{include}.yaml", 1)
        included = load_yaml(include_path)
        if included is None:
            return None, refuse(f"flows/{include}.yaml is not readable YAML", 1)
        if included.get("include") is not None:
            return None, refuse(f"include {include!r} declares its own include — "
                                f"one level only", 1)
        include_stages = included.get("stages") or {}
        if not isinstance(include_stages, dict):
            return None, refuse(f"include {include!r} stages is not a mapping", 1)
        for sid, stage in include_stages.items():
            if sid in stages:
                return None, refuse(f"stage {sid!r} is declared in both the regime "
                                    f"file and include {include!r}", 1)
            stages[sid] = stage
        includes.append(include)

    stage_ids = contract.get("stage_ids", [])
    for sid in stages:
        if not isinstance(sid, str) or sid not in stage_ids:
            return None, refuse(f"stage {sid!r} is not a stage id in "
                                f"flows/contract.yaml (closed: {', '.join(stage_ids)})", 1)

    # -- V1..V5, one law at a time: the first refused law names itself.
    for check in (check_v1, check_v2, check_v3, check_v4):
        violations = check(stages, contract)
        if violations:
            for message in violations:
                print(f"refused: {message}; exit 1", file=sys.stderr)
            return None, 1

    gate_violations, gate = check_v5(regime, stages, contract)
    if gate_violations:
        for message in gate_violations:
            print(f"refused: {message}; exit 1", file=sys.stderr)
        return None, 1

    plan_stages = []
    budget_keys = list(contract.get("loop_budgets", {}).get("wired", [])) + \
        list(contract.get("loop_budgets", {}).get("planned", []))
    for sid, stage in stages.items():
        stage = stage if isinstance(stage, dict) else {}
        entry = {
            "id": sid,
            "actor": stage.get("actor"),
            "budgets": {key: stage[key] for key in budget_keys if key in stage},
            "on": dict(_transitions(stage)),
        }
        plan_stages.append(entry)

    plan = {
        "regime": regime,
        "includes": includes,
        "stages": plan_stages,
        "gate": gate,
        "exit": 0,
    }
    return plan, 0


def render_text(plan: dict) -> str:
    transitions = sum(len(stage["on"]) for stage in plan["stages"])
    lines = [f"flow {plan['regime']} — {len(plan['stages'])} stages, "
             f"{transitions} transitions"]
    for stage in plan["stages"]:
        budget = ""
        if stage["budgets"]:
            pairs = ", ".join(f"{key}: {value}"
                              for key, value in stage["budgets"].items())
            budget = f"  [{pairs}]"
        lines.append(f"  {stage['id']:<11} {stage['actor']}{budget}")
        for outcome, target in stage["on"].items():
            lines.append(f"    {outcome} → {target}")
    gate = plan["gate"]
    if gate["verdict"] == "accepted":
        lines.append(f"gate: dramatisation {gate['value']!r} — writer "
                     f"{gate['writer']!r} accepted")
    else:
        lines.append(f"gate: {gate['message']}")
    lines.append(f"OK {plan['regime']} — V1-V5 hold")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2

    regime = argv[1]
    flags = argv[2:]
    if "--json" in flags and "--text" in flags:
        return refuse("--json and --text are mutually exclusive", 2)
    for flag in flags:
        if flag not in ("--json", "--text"):
            return refuse(f"unknown argument {flag!r}", 2)
    as_json = "--json" in flags

    if not regime or regime != Path(regime).name or regime in (".", ".."):
        return refuse(f"{regime!r} is not one name", 2)
    if not (REGIMES / f"{regime}.yaml").is_file():
        known = ", ".join(sorted(path.stem for path in REGIMES.glob("*.yaml")))
        code = refuse(f"no flow named {regime!r} under flows/regimes/", 2)
        print(f"regimes: {known}", file=sys.stderr)
        return code

    plan, code = resolve(regime)
    if plan is None:
        return code
    if as_json:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
    else:
        print(render_text(plan))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
