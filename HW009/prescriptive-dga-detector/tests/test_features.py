from src.features import compute_features
def test_compute_features_basic():
    d=compute_features("google.com")
    assert d.length>0
    assert 0.0 <= d.char_diversity <= 1.0
    assert d.entropy>0.0
    assert d.digit_ratio==0.0
