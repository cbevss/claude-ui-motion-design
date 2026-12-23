import math

import pytest

import motion_core as core


def test_min_jerk_known_values():
    assert core.min_jerk(0) == 0 and core.min_jerk(1) == 1
    assert core.min_jerk(0.5) == pytest.approx(0.5)
    assert core.min_jerk(0.25) == pytest.approx(10 / 64 - 15 / 256 + 6 / 1024)


def test_min_jerk_peak_ratio():
    h = 1e-5
    speeds = [(core.min_jerk(t + h) - core.min_jerk(t - h)) / (2 * h) for t in (i / 1000 for i in range(1, 1000))]
    assert max(speeds) == pytest.approx(core.MIN_JERK_PEAK_RATIO, rel=1e-4)
    assert core.min_jerk_velocity(0.5) == pytest.approx(1.875)


def test_fitts_published_equation():
    assert core.fitts_ms(0, 100) == 230
    assert core.fitts_ms(700, 100) == pytest.approx(230 + 166 * 3)
    with pytest.raises(ValueError):
        core.fitts_ms(10, 0)


def test_cubic_bezier():
    linear = core.cubic_bezier(1 / 3, 1 / 3, 2 / 3, 2 / 3)
    assert linear(0.37) == pytest.approx(0.37, abs=1e-6)
    ease = core.cubic_bezier(0.42, 0, 0.58, 1)
    assert ease(0.5) == pytest.approx(0.5, abs=1e-9)
    assert ease(0) == 0 and ease(1) == 1
    with pytest.raises(ValueError):
        core.cubic_bezier(1.2, 0, 0.5, 1)


def test_frames_round_half_up():
    assert core.seconds_to_frames(0.25, 30) == 8  # 7.5 frames rounds up
    assert core.seconds_to_frames(2.5 / 30, 30) == 3  # round() would give 2
    assert math.isclose(core.seconds_to_frames(1, 29.97), 30)


def test_flick_is_continuous_at_release():
    c, h = core.FLICK_CONTACT, 1e-6
    assert core.flick(0) == 0 and core.flick(1) == 1
    assert core.flick(c) == pytest.approx(1 / 3)
    before = (core.flick(c) - core.flick(c - h)) / h
    after = (core.flick(c + h) - core.flick(c)) / h
    assert before == pytest.approx(8 / 3, rel=1e-4) and after == pytest.approx(8 / 3, rel=1e-4)
