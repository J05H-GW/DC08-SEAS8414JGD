# tests/smoke_test.py
"""
Smoke tests for the Cognitive SOAR pipeline:
- Loads the saved classifier and clustering artifacts
- Runs 4 scenarios (1 benign, 3 malicious) and checks:
  - Prediction label (0=BENIGN, 1=MALICIOUS)
  - Profile attribution (only for malicious): Organized Cybercrime / State-Sponsored / Hacktivist
Exit code is non-zero if any test fails.
"""

import json
import re
import sys
import pandas as pd

from pycaret.classification import load_model as load_cls, predict_model as cls_predict
from pycaret.clustering import load_model as load_clu, predict_model as clu_predict


def load_assets():
    cls_path = "models/phishing_url_detector"
    clu_path = "models/threat_actor_profiler"
    map_path = "models/cluster_profile_map.json"

    try:
        cls_model = load_cls(cls_path)
    except Exception as e:
        print(f"[ERROR] Cannot load classifier at {cls_path}.pkl: {e}")
        sys.exit(2)

    clu_model = None
    clu_map = {}
    try:
        clu_model = load_clu(clu_path)
    except Exception as e:
        print(f"[WARN] Cannot load clustering model at {clu_path}.pkl (skipping attribution checks): {e}")

    try:
        with open(map_path, "r", encoding="utf-8") as f:
            clu_map = json.load(f)
    except Exception as e:
        print(f"[WARN] Cannot load cluster→persona map at {map_path} (skipping attribution checks): {e}")

    return cls_model, clu_model, clu_map


def predict_and_attribute(cls_model, clu_model, clu_map, features: dict):
    df = pd.DataFrame([features])
    pred = cls_predict(cls_model, data=df)
    label = int(pred["prediction_label"].iloc[0])          # 1=malicious, 0=benign
    score = float(pred["prediction_score"].iloc[0])        # probability of predicted class
    mal_conf = score if label == 1 else (1.0 - score)

    cluster_id = None
    persona = None

    if label == 1 and clu_model is not None and len(clu_map) > 0:
        clu_pred = clu_predict(clu_model, data=df)
        raw = str(clu_pred.get("Cluster", clu_pred.get("Label")).iloc[0])  # supports "Cluster 0" or 0
        m = re.search(r"(\d+)", raw)
        cluster_id = m.group(1) if m else str(raw)
        persona = clu_map.get(cluster_id, "UNKNOWN")

    return label, mal_conf, cluster_id, persona


def run_case(name, features, expected_label, expected_persona=None):
    global_fail = False
    label, mal_conf, cluster_id, persona = predict_and_attribute(CLS, CLU, MAP, features)

    ok_label = (label == expected_label)
    ok_persona = True
    persona_msg = ""
    if expected_label == 1 and expected_persona is not None and CLU is not None and len(MAP) > 0:
        ok_persona = (persona == expected_persona)
        persona_msg = f" | profile={persona} (expected {expected_persona})"
    elif expected_label == 1:
        persona_msg = " | profile check skipped (missing clustering artifacts)"

    status = "PASS" if (ok_label and ok_persona) else "FAIL"
    print(
        f"[{status}] {name}: label={label} (expected {expected_label}) | "
        f"mal_conf={mal_conf:.2f}{persona_msg}"
    )
    return (not ok_label) or (not ok_persona)


# --------------------------
# MAIN
# --------------------------
if __name__ == "__main__":
    CLS, CLU, MAP = load_assets()

    # Shared mapping of tri-valued UI-like choices to {-1,0,1}
    tri = {"Good": 1, "Neutral": 0, "Suspicious": -1}

    # Scenario 0 — BENIGN
    benign = {
        "having_IP_Address": -1,
        "URL_Length": 0,                    # Normal
        "Shortining_Service": -1,
        "having_At_Symbol": -1,
        "double_slash_redirecting": -1,
        "Prefix_Suffix": -1,
        "having_Sub_Domain": 0,             # One
        "SSLfinal_State": 1,                 # Valid
        "URL_of_Anchor": tri["Good"],
        "Links_in_tags": tri["Good"],
        "SFH": tri["Good"],
        "Abnormal_URL": -1,
    }

    # Scenario 1 — MALICIOUS (Organized Cybercrime)
    org_crime = {
        "having_IP_Address": 1,
        "URL_Length": 1,                    # Long
        "Shortining_Service": 1,
        "having_At_Symbol": 1,
        "double_slash_redirecting": 1,
        "Prefix_Suffix": 1,
        "having_Sub_Domain": 0,             # One
        "SSLfinal_State": -1,               # Invalid/None
        "URL_of_Anchor": tri["Suspicious"],
        "Links_in_tags": tri["Suspicious"],
        "SFH": tri["Suspicious"],
        "Abnormal_URL": 1,
    }

    # Scenario 2 — MALICIOUS (State-Sponsored)
    state = {
        "having_IP_Address": -1,
        "URL_Length": 0,                    # Normal (or 1)
        "Shortining_Service": -1,
        "having_At_Symbol": -1,
        "double_slash_redirecting": -1,
        "Prefix_Suffix": 1,                 # mild deception
        "having_Sub_Domain": 0,             # One
        "SSLfinal_State": 1,                # Valid
        "URL_of_Anchor": tri["Neutral"],
        "Links_in_tags": tri["Neutral"],
        "SFH": tri["Neutral"],
        "Abnormal_URL": 1,                  # optional
    }

    # Scenario 3 — MALICIOUS (Hacktivist)
    hacktivist = {
        "having_IP_Address": -1,
        "URL_Length": 0,                    # Normal
        "Shortining_Service": -1,
        "having_At_Symbol": -1,
        "double_slash_redirecting": -1,
        "Prefix_Suffix": -1,                # less critical
        "having_Sub_Domain": 1,             # Many
        "SSLfinal_State": 0,                # Suspicious (or 1)
        "URL_of_Anchor": tri["Suspicious"],
        "Links_in_tags": tri["Suspicious"],
        "SFH": tri["Neutral"],
        "Abnormal_URL": 1,
    }

    failures = 0
    failures += run_case("Scenario 0 (BENIGN)", benign, expected_label=0)
    failures += run_case("Scenario 1 (ORG_CRIME)", org_crime, expected_label=1, expected_persona="ORGANIZED_CYBERCRIME")
    failures += run_case("Scenario 2 (STATE)", state, expected_label=1, expected_persona="STATE_SPONSORED")
    failures += run_case("Scenario 3 (HACKTIVIST)", hacktivist, expected_label=1, expected_persona="HACKTIVIST")

    if failures:
        print(f"\n[RESULT] FAILURES: {failures} scenario(s) failed.")
        sys.exit(1)
    else:
        print("\n[RESULT] ALL SCENARIOS PASSED.")
        sys.exit(0)
