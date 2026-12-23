import json
import math

import pytest

import cursor_path as cp
from conftest import ROOT

PLAN = {"fps": 120, "seed": 2, "start": [100, 800],
        "steps": [{"action": "click", "target": {"x": 1400, "y": 100, "w": 200, "h": 60}, "duration_ms": 1000}]}


def inside(point, rect):
    return rect["x"] <= point[0] <= rect["x"] + rect["w"] and rect["y"] <= point[1] <= rect["y"] + rect["h"]


def test_endpoints_are_exact_and_inside_target():
    result = cp.plan_cursor(PLAN)
    move = result["moves"][0]
    last = result["frames"][move["start_frame"] + move["frames"] - 1]
    assert (last["x"], last["y"]) == tuple(move["to"])
    assert (result["frames"][0]["x"], result["frames"][0]["y"]) == (100, 800)
    assert inside(move["to"], PLAN["steps"][0]["target"])
    down = next(e for e in result["events"] if e["type"] == "down")
    assert [down["x"], down["y"]] == move["to"]


def test_peak_speed_is_at_the_middle_and_matches_minimum_jerk():
    result = cp.plan_cursor(PLAN)
    move = result["moves"][0]
    points = [(f["x"], f["y"]) for f in result["frames"][: move["start_frame"] + move["frames"]]]
    speeds = [math.dist(a, b) * result["fps"] for a, b in zip(points, points[1:])]
    assert max(speeds) == pytest.approx(move["peak_speed_px_s"], rel=0.002)
    assert max(speeds) == pytest.approx(1.875 * move["length_px"] / (move["duration_ms"] / 1000), rel=0.002)
    assert speeds.index(max(speeds)) == pytest.approx(len(speeds) / 2, abs=1)
    assert speeds[0] < 0.01 * max(speeds) and speeds[-1] < 0.01 * max(speeds)


def test_seed_is_repeatable_and_matters():
    assert cp.plan_cursor(PLAN) == cp.plan_cursor(PLAN)
    assert cp.plan_cursor({**PLAN, "seed": 3})["moves"] != cp.plan_cursor(PLAN)["moves"]


def test_template_plan_runs_every_action():
    plan = json.loads((ROOT / "templates" / "cursor-plan.json").read_text(encoding="utf-8"))
    result = cp.plan_cursor(plan)
    assert result["duration_frames"] == len(result["frames"]) == len(result["scroll"])
    assert result["scroll"][-1] == pytest.approx(480)
    kinds = [e["type"] for e in result["events"]]
    assert kinds == ["down", "up"] * 4  # click, drag, double-click
    for event in result["events"]:
        assert result["frames"][event["frame"]]["down"] == (event["type"] == "down")


def test_not_before_delays_the_step():
    plan = {**PLAN, "steps": [{**PLAN["steps"][0], "not_before_s": 1.0}]}
    assert cp.plan_cursor(plan)["moves"][0]["start_frame"] == 120


def test_bad_plan_is_rejected(tmp_path, capsys):
    path = tmp_path / "bad.json"
    path.write_text('{"fps": 30, "start": [0, 0], "steps": [{"action": "tap"}]}', encoding="utf-8")
    assert cp.main([str(path)]) == 2
    assert "action must be one of" in capsys.readouterr().err


def test_strobe_warning():
    moves = {"moves": [{"peak_step_px": 200}]}
    assert cp.speed_warnings(moves, 1920) and not cp.speed_warnings(moves, 4000)


def test_drag_without_destination_is_explained():
    plan = {**PLAN, "steps": [{**PLAN["steps"][0], "action": "drag"}]}
    with pytest.raises(ValueError, match="to needs x, y"):
        cp.plan_cursor(plan)


def test_scrolled_target_follows_the_page():
    row = {"x": 100, "y": 900, "w": 400, "h": 80}
    steps = [{"action": "scroll", "delta": 500}, {"action": "click", "target": row, "scrolled": True}]
    down = cp.plan_cursor({**PLAN, "steps": steps})["events"][0]
    assert inside((down["x"], down["y"]), {**row, "y": 400})


def test_touch_plan_taps_without_travel_and_flicks():
    tap = {"action": "click", "target": {"x": 100, "y": 200, "w": 300, "h": 100}}
    flick = {"action": "flick", "at": [500, 1000], "delta": 600, "duration_ms": 1000, "after_ms": 0}
    result = cp.plan_cursor({"fps": 60, "pointer": "touch", "steps": [tap, flick]})
    assert result["moves"] == [] and result["scroll"][-1] == pytest.approx(600)
    tapped, _, down, up = result["events"]
    assert inside((tapped["x"], tapped["y"]), tap["target"])
    assert up["frame"] - down["frame"] == 15  # a quarter of 60 frames
    assert down["y"] - up["y"] == pytest.approx(200, abs=0.01)  # a third of the distance
    assert result["scroll"] == sorted(result["scroll"])
    for event in result["events"]:
        assert result["frames"][event["frame"]]["down"] == (event["type"] == "down")
    with pytest.raises(ValueError, match="flick needs"):
        cp.plan_cursor({**PLAN, "steps": [flick]})
