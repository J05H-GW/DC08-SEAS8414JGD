#!/usr/bin/env python3
import argparse, json, os, sys, pandas as pd
from typing import Dict, Any
from src.features import compute_features
from src.explain import summarize_contributions
from src.genai_bridge import generate_playbook
try:
    import h2o
except Exception:
    print("ERROR: h2o is required. pip install h2o", file=sys.stderr); raise
MODEL_DIR="model"; MOJO_FILE=os.path.join(MODEL_DIR,"DGA_Leader.zip"); BIN_PATH_TXT=os.path.join(MODEL_DIR,"leader_path.txt")
def _load_model():
    if os.path.exists(MOJO_FILE):
        try: return h2o.import_mojo(MOJO_FILE)
        except Exception: pass
    if os.path.exists(BIN_PATH_TXT):
        with open(BIN_PATH_TXT,"r",encoding="utf-8") as f: p=f.read().strip()
        try: return h2o.load_model(p)
        except Exception: pass
    raise FileNotFoundError("No model artifact found. Run training first.")
def _predict_contribs(model, hf_row)->Dict[str,float]:
    try:
        df=model.predict_contributions(hf_row).as_data_frame(); return df.iloc[0].to_dict()
    except Exception:
        if os.path.exists(BIN_PATH_TXT):
            with open(BIN_PATH_TXT,"r",encoding="utf-8") as f: p=f.read().strip()
            try:
                b=h2o.load_model(p); df=b.predict_contributions(hf_row).as_data_frame(); return df.iloc[0].to_dict()
            except Exception: return {}
        return {}
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--domain", required=True)
    ap.add_argument("--save_json", action="store_true")
    args=ap.parse_args()
    feats=compute_features(args.domain).to_row(); pdf=pd.DataFrame([feats])
    h2o.init(); model=_load_model()
    hf=h2o.H2OFrame(pdf); preds=model.predict(hf).as_data_frame()
    score=None
    for col in ("p1","yes","DGA","dga","1"):
        if col in preds.columns: score=float(preds[col].iloc[0]); break
    if score is None:
        try: score=float(preds.iloc[0,-1])
        except Exception: score=0.5
    classification="DGA" if score>=0.5 else "Legit"
    contribs=_predict_contribs(model, hf)
    parts=summarize_contributions(contribs, topk=3) if contribs else {"risk_drivers":[], "benign_signals":[]}
    summary={"domain":args.domain,"classification":classification,"score":score, **parts}
    print(json.dumps(summary, indent=2))
    playbook=generate_playbook(summary); print("\n"+playbook)
    if args.save_json:
        os.makedirs("results", exist_ok=True)
        out=os.path.join("results", f"{args.domain.replace('.','_')}.json")
        with open(out,"w",encoding="utf-8") as f: json.dump({"summary":summary,"playbook":playbook}, f, indent=2)
        print(f"\n[✓] Saved results to {out}")
if __name__=="__main__": main()
