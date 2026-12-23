import json

import pytest

import motion_tokens as mt
import typing_schedule as ts
from conftest import ROOT

TOKENS = ROOT / "templates" / "motion-tokens.json"


def test_graphemes_keep_emoji_and_marks_together():
    family = "\U0001F468\u200d\U0001F469\u200d\U0001F467"
    text = "e\u0301" + family + "\U0001F44D\U0001F3FD" + "\U0001F1EC\U0001F1E7" + "a"
    assert ts.graphemes(text) == ["e\u0301", family, "\U0001F44D\U0001F3FD", "\U0001F1EC\U0001F1E7", "a"]
    assert "".join(ts.graphemes(text)) == text


def test_steady_typing_matches_the_published_mean():
    result = ts.schedule("a" * 101, fps=1000, profile="average", cv=0, pauses=0)
    assert result["keys"][-1]["frame"] == pytest.approx(100 * 238.66, abs=1)
    assert result["wpm"] == pytest.approx(60000 / 238.66 / 5, abs=0.1)


def test_schedule_is_monotonic_seeded_and_fits():
    one = ts.schedule("Ship it. Then rest.", 30, seed=4, start_s=1.0, fit_s=2.0)
    assert one == ts.schedule("Ship it. Then rest.", 30, seed=4, start_s=1.0, fit_s=2.0)
    frames = [k["frame"] for k in one["keys"]]
    assert frames == sorted(frames) and frames[0] == 30 and frames[-1] == 90
    assert "".join(k["char"] for k in one["keys"]) == one["text"]


def test_tokens_resolve_aliases_and_round_to_frames():
    tokens = mt.load_tokens(TOKENS)
    assert tokens["video.easing.enter"]["value"] == tokens["carbon.easing.entrance-expressive"]["value"]
    table = mt.render(tokens, "frames", 30)
    assert "carbon.duration.slow-01" in table
    assert "--carbon-duration-slow-01: 400ms;" in mt.render(tokens, "css", 30)
    assert '"carbon.duration.slow-01": 24' in mt.render(tokens, "ts", 60)


def test_token_file_follows_dtcg_shapes():
    for name, token in mt.flatten(json.loads(TOKENS.read_text(encoding="utf-8"))).items():
        assert token["type"] in ("duration", "cubicBezier"), name
        if token["type"] == "duration":
            assert set(token["value"]) == {"value", "unit"}


def test_alias_loop_is_reported():
    with pytest.raises(ValueError, match="alias loop"):
        mt.resolve({"a": {"type": "duration", "value": "{b}"}, "b": {"type": "duration", "value": "{a}"}})
