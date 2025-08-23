from src.explain import summarize_contributions
def test_summarize_contributions_shapes():
    contribs={"length":0.1,"entropy":0.5,"digit_ratio":0.2,"vowel_ratio":-0.3,"BiasTerm":0.0}
    out=summarize_contributions(contribs, topk=2)
    assert "risk_drivers" in out and "benign_signals" in out
    assert len(out["risk_drivers"])<=2
    assert len(out["benign_signals"])<=2
    names=[x[0] for x in out["risk_drivers"]+out["benign_signals"]]
    assert any("entropy" in n.lower() or "shannon" in n.lower() for n in names)
