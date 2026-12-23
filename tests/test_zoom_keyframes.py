import json

import pytest

import zoom_keyframes as zk
from conftest import ROOT

CANVAS = {"width": 1920, "height": 1080}


def test_matches_d3_interpolate_zoom():
    data = json.loads((ROOT / "tests" / "d3_zoom_vectors.json").read_text(encoding="utf-8"))
    for case in data["cases"]:
        interpolate, length = zk.zoom_path(tuple(case["start"]), tuple(case["end"]), case["rho"])
        assert zk.recommended_ms(length, case["rho"]) == pytest.approx(case["duration_ms"], rel=1e-9)
        for sample in case["samples"]:
            assert interpolate(sample["t"]) == pytest.approx(sample["view"], rel=1e-9, abs=1e-9)


def test_view_frames_target_and_respects_limits():
    view = zk.view_for({"x": 1700, "y": 1000, "w": 100, "h": 40}, CANVAS, CANVAS, max_zoom=3)
    assert view[2] == pytest.approx(640)
    assert view[0] + view[2] / 2 <= 1920 and view[1] + view[2] * 9 / 32 <= 1080
    assert zk.view_for("full", CANVAS, CANVAS) == (960, 540, 1920)


def test_css_transform_maps_view_corner_to_origin():
    view = (600, 400, 640)
    t = zk.css_transform(view, CANVAS)
    left, top = 600 - 320, 400 - 180
    assert left * t["scale"] + t["tx"] == pytest.approx(0, abs=1e-3)
    assert top * t["scale"] + t["ty"] == pytest.approx(0, abs=1e-3)


def test_anchored_zoom_keeps_a_fixed_point_and_stays_inside():
    start, end = (960, 540, 1920), (1600, 850, 640)
    path = zk.anchored_path(start, end)
    # The canvas point that does not move on screen: left edges satisfy (p - left) / w = const.
    a, b = start[0] - start[2] / 2, end[0] - end[2] / 2
    fixed = (a * end[2] - b * start[2]) / (end[2] - start[2])
    screen = []
    for i in range(11):
        cx, cy, w = path(i / 10)
        assert cx - w / 2 >= -1e-6 and cx + w / 2 <= 1920 + 1e-6
        screen.append((fixed - (cx - w / 2)) / w)
    assert max(screen) - min(screen) < 1e-9


def test_template_plan_lands_on_each_target():
    plan = json.loads((ROOT / "templates" / "zoom-plan.json").read_text(encoding="utf-8"))
    result = zk.plan_zoom(plan)
    for move, shot in zip(result["moves"], plan["shots"]):
        goal = zk.view_for(shot["target"], plan["canvas"], plan["output"], plan["padding"], plan["max_zoom"])
        frame = result["frames"][move["start_frame"] + move["frames"] - 1]
        assert (frame["cx"], frame["cy"], frame["w"]) == pytest.approx(goal, abs=1e-3)
    assert [m["path"] for m in result["moves"]] == ["anchored", "vanwijk", "anchored"]
    for f in result["frames"]:
        assert f["cx"] - f["w"] / 2 >= -0.01 and f["cx"] + f["w"] / 2 <= 1920.01


def test_overlapping_shots_are_rejected():
    plan = {"fps": 30, "canvas": CANVAS, "output": CANVAS,
            "shots": [{"at_s": 0, "target": {"x": 0, "y": 0, "w": 200, "h": 100}, "duration_ms": 1000},
                      {"at_s": 0.5, "target": "full"}]}
    with pytest.raises(ValueError, match="overlaps"):
        zk.plan_zoom(plan)


def test_stage_warnings_find_each_problem():
    camera = zk.plan_zoom({"fps": 30, "canvas": CANVAS, "output": CANVAS, "max_zoom": 2, "tail_s": 2,
                           "shots": [{"at_s": 0, "target": {"x": 100, "y": 100, "w": 300, "h": 200}, "duration_ms": 600}]})

    def cursor(points, events=()):
        return {"fps": 30, "events": list(events), "frames": [{"x": x, "y": y, "down": False} for x, y in points]}

    assert zk.stage_warnings(camera, cursor([(200, 200)] * 60)) == []
    together = zk.stage_warnings(camera, cursor([(100 + 30 * i, 300) for i in range(20)]))
    assert any("both move fast" in w for w in together)
    jump = [(200, 200)] * 40 + [(270, 200)] * 5  # 70 px is under 6% of 1920, but 140 px at 2x is not
    assert any("jumps 140 output px at frame 40" in w for w in zk.stage_warnings(camera, cursor(jump)))
    outside = cursor([(1800, 900)] * 60, [{"type": "down", "frame": 40}])
    assert zk.stage_warnings(camera, outside) == ["press at frame 40 is outside the view"]


def test_zoom_that_cannot_zoom_is_reported(tmp_path, capsys):
    phone = {"width": 1080, "height": 1920}
    plan = tmp_path / "z.json"
    plan.write_text(json.dumps({"fps": 30, "canvas": phone, "output": phone,
                                "shots": [{"target": {"x": 60, "y": 0, "w": 960, "h": 100}}]}), encoding="utf-8")
    zk.main([str(plan), "-o", str(tmp_path / "o.json")])
    # The view may shift vertically only if the width allows it; here it cannot change at all.
    assert "does not change the view" in capsys.readouterr().err
