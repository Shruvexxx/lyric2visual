from core.interpreter.rule_based import interpret_lyric

def test_interpreter_basic():
    d = interpret_lyric("I always wanna die (sometimes)")
    assert d.mood in {"dreamy", "melancholic", "energetic", "minimal"}
    assert isinstance(d.palette_hint, list) and len(d.palette_hint) >= 3
    assert d.style_preset in {"pink_haze", "neon_nights", "minimal_bw"}
