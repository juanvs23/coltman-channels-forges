#!/usr/bin/env python3
"""Unified verification suite for all channel-studio factory gates.

Re-runs every structural contract check in one fast command (< 3s):
  1. py_compile on all factory tools
  2. channel_status.py (6/6 active channels 19/19 READY)
  3. shorts_script_lint.py on master example (PASS) + negative case (FAIL)
  4. compile_visual_prompts.py anti-leak guard + require_faction + host_traits lock
  5. publish_episode.py manifest_integrity guard (refuses lone-long without shorts)
  6. new_episode.py scaffold smoke test into a temporary directory
  7. short-endcard-1080x1920.png exists for all 6 active channels

Usage:
  python3 tests/test_factory_gates.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ACTIVE_CHANNELS = [
    "dato-a-dato",
    "desde-el-inmaterium",
    "el-umbral",
    "en-contexto",
    "pasado-oscuro",
    "tecnologia-sin-humo",
]
TOOLS = [
    "tools/compile_visual_prompts.py",
    "tools/canvas_lint.py",
    "tools/channel_status.py",
    "tools/gflow_batch.py",
    "tools/gflow_cast_sheets.py",
    "tools/new_episode.py",
    "tools/shorts_script_lint.py",
    "tools/build_short_endcard.py",
    "tools/apply_short_endcard.py",
    "tools/export_social_bundle.py",
    "tools/publish_episode.py",
    "tools/publish_meta.py",
    "tools/dispatch_episode.py",
]


def _run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)


def main() -> int:
    # 1. Syntax check all factory tools
    r = _run([sys.executable, "-m", "py_compile", *TOOLS])
    assert r.returncode == 0, f"py_compile failed:\n{r.stderr}"
    print(f"PASS [1/9] py_compile ({len(TOOLS)} factory tools)")

    # 2. All active channels 19/19 READY
    r = _run([sys.executable, "tools/channel_status.py"])
    assert r.returncode == 0, r.stderr
    for ch in ACTIVE_CHANNELS:
        assert ch in r.stdout and "19/19" in r.stdout, (ch, r.stdout)
    print("PASS [2/9] channel_status (6/6 active channels 19/19 READY)")

    # 3. shorts_script_lint master example + negative case
    r = _run([sys.executable, "tools/shorts_script_lint.py", "templates/episode/shorts-scripts.example.yaml"])
    assert r.returncode == 0, r.stdout + r.stderr
    with tempfile.TemporaryDirectory() as td:
        bad = Path(td) / "bad.yaml"
        bad.write_text(yaml.safe_dump({
            "target_platforms": ["facebook_reels", "tiktok", "unknown_net"],
            "shorts": [{"id": "s1", "source_act": "a1", "title": "T", "duration_target_s": 55,
                        "hook_0_2s": "h", "body_2_80s": "b", "payoff_80_84s": "p", "pointer_84_88s": "ptr",
                        "visual_profile": {"aspect": "16:9", "endcard_last_s": 0}}],
        }), encoding="utf-8")
        r2 = _run([sys.executable, "tools/shorts_script_lint.py", str(bad)])
        assert r2.returncode != 0 and "unknown platform" in r2.stdout, r2.stdout
    print("PASS [3/9] shorts_script_lint (master example + negative guard)")

    # 4. compile_visual_prompts anti-leak + require_faction + host_traits override
    with tempfile.TemporaryDirectory() as td:
        # 4a: host leak refused
        leak = Path(td) / "leak.yaml"
        leak.write_text(yaml.safe_dump({
            "cast": {"c1": {"kind": "character", "faction": None,
                            "ref": "channels/desde-el-inmaterium/branding/inquisidor-biblioteca-v1.jpg"}},
            "shots": [{"id": "s1", "scene": "r1", "on_stage": ["c1"], "shot": "test"}],
        }), encoding="utf-8")
        rl = _run([sys.executable, "tools/compile_visual_prompts.py", "desde-el-inmaterium", td, str(leak), "--experiment", "t"])
        assert rl.returncode != 0 and "REFUSE:" in rl.stderr, rl.stderr

        # 4b: missing faction refused on require_faction=true
        nf = Path(td) / "nf.yaml"
        nf.write_text(yaml.safe_dump({
            "cast": {"c1": {"kind": "character", "traits": "scribe"}},
            "shots": [{"id": "s1", "scene": "r1", "on_stage": ["c1"], "shot": "test"}],
        }), encoding="utf-8")
        rn = _run([sys.executable, "tools/compile_visual_prompts.py", "desde-el-inmaterium", td, str(nf), "--experiment", "t"])
        assert rn.returncode != 0 and "faction" in rn.stderr, rn.stderr

        # 4c: host_traits locked + explicit faction: null allowed + t2i default
        ok = Path(td) / "ok.yaml"
        ok.write_text(yaml.safe_dump({
            "cast": {
                "h": {"kind": "host", "traits": "WRONG WARDROBE"},
                "c1": {"kind": "character", "faction": None, "traits": "nomad"},
            },
            "shots": [
                {"id": "s0", "scene": "r0", "on_stage": ["h"], "shot": "opens book"},
                {"id": "s1", "scene": "r1", "on_stage": ["c1"], "shot": "walks"},
            ],
        }), encoding="utf-8")
        ro = _run([sys.executable, "tools/compile_visual_prompts.py", "desde-el-inmaterium", td, str(ok), "--experiment", "t"])
        assert ro.returncode == 0, ro.stderr
        compiled = json.loads((Path(td) / "assets/generated/compiled-prompts.json").read_text(encoding="utf-8"))
        by_id = {p["id"]: p for p in compiled["prompts"]}
        assert "gold skull-and-cog badges" in by_id["s0"]["prompt"]
        assert "WRONG WARDROBE" not in by_id["s0"]["prompt"]
        assert by_id["s1"]["reference_image"] is None and by_id["s1"]["generation_mode"] == "t2i"

        # 4d: fidelity partial without era_context refused; invalid fidelity refused
        bad_fid = Path(td) / "bad_fid.yaml"
        bad_fid.write_text(yaml.safe_dump({
            "cast": {"c1": {"kind": "character", "faction": None, "fidelity": "partial", "traits": "king"}},
            "shots": [{"id": "s1", "scene": "r1", "on_stage": ["c1"], "shot": "test"}],
        }), encoding="utf-8")
        rf = _run([sys.executable, "tools/compile_visual_prompts.py", "desde-el-inmaterium", td, str(bad_fid), "--experiment", "t"])
        assert rf.returncode != 0 and "era_context" in rf.stderr, rf.stderr

        # 4e: require_all_hosts enforced pre-render on dato-a-dato
        miss_mito = Path(td) / "miss_mito.yaml"
        miss_mito.write_text(yaml.safe_dump({
            "presenters": {
                "dato": {"kind": "presenter", "ref": "channels/dato-a-dato/assets/branding/host-dato-ref.png"},
                "mito": {"kind": "presenter", "ref": "channels/dato-a-dato/assets/branding/host-mito-ref.png"},
            },
            "beats": [{"id": "b1", "presenter_on_screen": "dato", "visual_action": "explains chart"}],
        }), encoding="utf-8")
        rm = _run([sys.executable, "tools/compile_visual_prompts.py", "dato-a-dato", td, str(miss_mito)])
        assert rm.returncode != 0 and "host-mito-ref.png" in rm.stdout, rm.stdout + rm.stderr
    print("PASS [4/9] compile_visual_prompts (anti-leak + require_faction + host_traits + fidelity + require_all_hosts)")

    # 5. publish_episode manifest_integrity refuses lone-long without shorts
    with tempfile.TemporaryDirectory() as td:
        bad_pub = Path(td) / "channels/tecnologia-sin-humo/fake/publication.json"
        bad_pub.parent.mkdir(parents=True)
        bad_pub.write_text(json.dumps({
            "channel": "tecnologia-sin-humo",
            "long": {"file": "a.mp4", "title": "T", "description": "deuda > $1T"},
            "shorts": [],
        }), encoding="utf-8")
        rp = _run([
            "uv", "run",
            "--with", "google-api-python-client",
            "--with", "google-auth-httplib2",
            "--with", "google-auth-oauthlib",
            "python3", "tools/publish_episode.py", str(bad_pub),
        ])
        assert rp.returncode != 0 and "shorts count 0 < required 3" in rp.stdout, rp.stdout + rp.stderr
        assert "forbidden '<' or '>'" in rp.stdout, rp.stdout + rp.stderr
    print("PASS [5/9] publish_episode manifest_integrity (refuses lone-long + '<'/'>')")

    # 6. new_episode scaffold smoke test + generated shorts-scripts passes lint
    with tempfile.TemporaryDirectory() as td:
        rn = _run([
            sys.executable, "tools/new_episode.py", "pasado-oscuro", "ep-smoke",
            "2027-02-01T00:00:00Z", "--dest-root", td,
        ])
        assert rn.returncode == 0, rn.stdout + rn.stderr
        ep = Path(td) / "ep-smoke"
        assert (ep / "script/shorts-scripts.yaml").exists()
        assert (ep / "assets/breakdown.yaml").exists()
        assert not (ep / "assets/canvas-timeline.yaml").exists()
        pub = json.loads((ep / "publication.json").read_text(encoding="utf-8"))
        assert pub["long"]["publish_at"] == "2027-02-01T00:00:00Z"
        assert len(pub["shorts"]) == 3 and pub["shorts"][0]["publish_at"] == "2027-02-03T00:00:00Z"
        rl2 = _run([sys.executable, "tools/shorts_script_lint.py", str(ep / "script/shorts-scripts.yaml")])
        assert rl2.returncode == 0, rl2.stdout + rl2.stderr

        # persistent-canvas channel also scaffolds assets/canvas-timeline.yaml & layout_lint enforces it
        rcn = _run([
            sys.executable, "tools/new_episode.py", "tecnologia-sin-humo", "ep-canvas",
            "2027-02-05T00:00:00Z", "--dest-root", td,
        ])
        assert rcn.returncode == 0, rcn.stdout + rcn.stderr
        ep_c = Path(td) / "ep-canvas"
        assert (ep_c / "assets/canvas-timeline.yaml").exists()
        # layout_lint pre-render catches demo 3-beat canvas-timeline via wired canvas_lint.py
        rlc = _run([sys.executable, "tools/layout_lint.py", "tecnologia-sin-humo", str(ep_c), "--stage", "pre-render"])
        assert rlc.returncode != 0 and "canvas_lint failed" in rlc.stdout, rlc.stdout + rlc.stderr
    print("PASS [6/9] new_episode scaffold (scene + canvas) & layout_lint->canvas_lint wiring")

    # 7. All 6 active channels have their 9:16 Short end-card PNG
    for ch in ACTIVE_CHANNELS:
        card = ROOT / "channels" / ch / "templates/components/short-endcard-1080x1920.png"
        assert card.exists() and card.stat().st_size > 10_000, card
    print("PASS [7/9] short-endcard-1080x1920.png (6/6 active channels)")

    # 8. canvas_lint: positive 12-beat timeline + anti-calco + SFX compatibility/sync + line_id
    with tempfile.TemporaryDirectory() as td:
        seg = Path(td) / "seg.yaml"
        seg.write_text(yaml.safe_dump({
            "lines": [
                {"id": f"l{i:03d}", "text": f"Explicamos el concepto tecnico numero {i} con ejemplos simples."}
                for i in range(1, 13)
            ]
        }), encoding="utf-8")
        good = Path(td) / "good.yaml"
        good_beats = [
            {
                "id": f"b{i:02d}",
                "line_id": f"l{i:03d}",
                "at_s": float((i - 1) * 20),
                "on_screen_text": f"KPI-{i} · 940 Mbps · UDP:{51800 + i}",
                "animations": [{"motion": "spawn", "at_s": float((i - 1) * 20 + 0.5)}],
            }
            for i in range(1, 13)
        ]
        good_cues = [{"name": "pop", "at_s": float((i - 1) * 20 + 0.5), "volume": 0.22} for i in range(1, 13)]
        good.write_text(yaml.safe_dump({"duration_s": 240.0, "beats": good_beats, "sfx_cues": good_cues}), encoding="utf-8")
        rc_ok = _run([sys.executable, "tools/canvas_lint.py", "tecnologia-sin-humo", str(good), "--segmented", str(seg)])
        assert rc_ok.returncode == 0 and "12 synced SFX" in rc_ok.stdout, rc_ok.stdout + rc_ok.stderr

        # Negative: anti-calco + wrong SFX + missing SFX + bad line_id
        bad = Path(td) / "bad.yaml"
        bad.write_text(yaml.safe_dump({
            "duration_s": 120.0,
            "beats": [
                {
                    "id": "b01",
                    "line_id": "l999",
                    "at_s": 0.0,
                    "narration_text": "WireGuard reduce la latencia global usando cifrado moderno ligero",
                    "on_screen_text": "WireGuard reduce latencia global usando cifrado moderno ligero",
                    "animations": [{"motion": "shake", "at_s": 1.0}],
                },
                {
                    "id": "b02",
                    "line_id": "l002",
                    "at_s": 60.0,
                    "on_screen_text": "AES-GCM vs ChaCha20",
                    "animations": [{"motion": "verify", "at_s": 62.0}],
                },
            ],
            "sfx_cues": [{"name": "chime", "at_s": 1.0, "volume": 0.2}],
        }), encoding="utf-8")
        rc_bad = _run([sys.executable, "tools/canvas_lint.py", "tecnologia-sin-humo", str(bad), "--segmented", str(seg)])
        assert rc_bad.returncode != 0, rc_bad.stdout
        for needle in ("not found in segmented", "parrots narration", "incompatible", "missing synced SFX", "max_seconds_per_beat"):
            assert needle in rc_bad.stdout, (needle, rc_bad.stdout)
    print("PASS [8/9] canvas_lint (density + narration sync + anti-calco + SFX match)")

    # 9. export_social_bundle reads workers/platforms.yaml dynamically + enforces policy guards
    sys.path.insert(0, str(ROOT / "tools"))
    import export_social_bundle as esb
    platforms, max_s = esb.load_short_platforms()
    assert max_s == 90.0, max_s
    assert {"facebook_reels", "instagram_reels", "tiktok", "threads", "x"} <= set(platforms)
    sample_short = {"title": "Mito vs dato #shorts", "description": "Explicacion breve y directa.", "tags": ["ciencia", "datos"]}
    copy = esb.build_platform_copy("Dato A Dato", sample_short, "https://youtu.be/abc123", True, platforms=platforms)
    assert "youtube" not in copy["facebook_reels"]["caption"].lower()
    assert "https://" not in copy["x"]["post_text"]
    assert "https://youtu.be/abc123" in copy["facebook_reels"]["first_comment"]
    assert "https://youtu.be/abc123" in copy["x"]["reply_text"]
    # Dynamic platform injection (e.g. rumble) works with zero code changes
    ext = dict(platforms)
    ext["rumble"] = {"label": "Rumble", "formats": ["long", "short"], "link_policy": "description",
                     "requires_ai_flag": True, "ai_flag_field": "disclosure_text",
                     "forbid_url_in_caption": False, "forbid_words_in_caption": []}
    copy_ext = esb.build_platform_copy("Dato A Dato", sample_short, "https://youtu.be/abc123", True, platforms=ext)
    assert "https://youtu.be/abc123" in copy_ext["rumble"]["caption"]
    # Policy violations caught
    assert esb.validate_platform_copy("facebook_reels", platforms["facebook_reels"], "Mira en YouTube")
    assert esb.validate_platform_copy("x", platforms["x"], "Link https://youtu.be/abc123")
    assert esb.validate_platform_copy("threads", platforms["threads"], "x" * 501)
    print("PASS [9/9] export_social_bundle (dynamic workers/platforms.yaml + policy guards)")

    print("\nALL 9/9 FACTORY GATES GREEN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
