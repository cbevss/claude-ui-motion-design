import json
import os
import shutil
import subprocess
import sys

import pytest

from conftest import ROOT

SCRIPTS = ["cursor_path.py", "zoom_keyframes.py", "typing_schedule.py", "motion_tokens.py"]
ADVANCED = ROOT / "examples" / "advanced"


@pytest.mark.parametrize("name", SCRIPTS)
def test_help_exits_zero(name):
    done = subprocess.run([sys.executable, str(ROOT / "scripts" / name), "--help"], capture_output=True)
    assert done.returncode == 0 and b"usage" in done.stdout


def test_committed_plan_matches_build_plan(capsys):
    sys.path.insert(0, str(ADVANCED))
    import build_plan

    fresh = build_plan.build()
    assert "warning" not in capsys.readouterr().err
    scroll = json.loads((ADVANCED / "src" / "scroll.json").read_text(encoding="utf-8"))
    assert scroll["events"] == build_plan.build_scroll()["events"]
    saved = json.loads((ADVANCED / "src" / "plan.json").read_text(encoding="utf-8"))
    assert saved["cues"] == fresh["cues"] and saved["keys"] == fresh["keys"]
    assert len(saved["cursor"]) == len(saved["camera"]) == saved["durationInFrames"]
    for a, b in zip(saved["cursor"], fresh["cursor"]):
        assert (a["x"], a["y"], a["down"]) == (pytest.approx(b["x"], abs=0.01), pytest.approx(b["y"], abs=0.01), b["down"])
    for a, b in zip(saved["camera"], fresh["camera"]):
        assert a["scale"] == pytest.approx(b["scale"], abs=1e-4)


def test_presses_in_the_composition_hit_their_targets():
    saved = json.loads((ADVANCED / "src" / "plan.json").read_text(encoding="utf-8"))
    downs = [e for e in saved["events"] if e["type"] == "down"]
    for event, key in zip(downs, ("newTask", "titleField", "create")):
        r = saved["layout"][key]
        assert r["x"] < event["x"] < r["x"] + r["w"] and r["y"] < event["y"] < r["y"] + r["h"]


def test_zoom_recording_never_upscales(tmp_path):
    pytest.importorskip("PIL")
    script = ROOT / "examples" / "intermediate" / "zoom_recording.py"
    done = subprocess.run([sys.executable, str(script), "--sheet", str(tmp_path / "s.jpg")], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    assert "0.52x" in done.stdout and (tmp_path / "s.jpg").stat().st_size > 10_000


@pytest.mark.skipif(shutil.which("node") is None or not (ADVANCED / "node_modules" / "gsap").is_dir(),
                    reason="needs Node.js and npm install in examples/advanced")
def test_gsap_and_motion_can_be_sampled_by_frame():
    done = subprocess.run(["node", "seek-check.mjs"], cwd=ADVANCED, capture_output=True, text=True, env=os.environ)
    assert done.returncode == 0, done.stderr
    assert "seek-check passed" in done.stdout
