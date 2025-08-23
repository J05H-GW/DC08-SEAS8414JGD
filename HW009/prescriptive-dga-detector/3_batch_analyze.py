#!/usr/bin/env python3
import argparse, json, os, pandas as pd
from typing import Dict
from src.features import compute_features
from src.explain import summarize_contributions
from src.genai_bridge import generate_playbook
try:
    import h2o
except Exception:
    raise SystemExit("ERROR: h2o is required. pip install h2o")
MODEL_DIR="model"; MOJO_FILE=os.path.join(MODEL_DIR,"DGA_Leader.zip"); BIN_PATH_TXT=os.path.join(MODEL_DIR,"leader_path.txt")
def _load_model():
    if os.path.exists(MOJO_FILE):
        try: return h2o.import_mojo(MOJO_FILE)
        except Exception: pass
    if os.path.exists(BIN_PATH_TXT):
        with open(BIN_PATH_TXT,"r",encoding="utf-8") as f: p=f.read().strip()
        try: return h2o.load_model(p)
        except Exception: pass
    raise FileNotFoundError("No model found. Train first.")
def _predict_score(model, hf_row)->float:
    preds=model.predict(hf_row).as_data_frame()
    for col in ("p1","yes","DGA","dga","1"):
        if col in preds.columns: return float(preds[col].iloc[0])
    try: return float(preds.iloc[0,-1])
    except Exception: return 0.5
def _predict_contribs(model, hf_row)->Dict[str,float]:
    try:
        return model.predict_contributions(hf_row).as_data_frame().iloc[0].to_dict()
    except Exception:
        if os.path.exists(BIN_PATH_TXT):
            with open(BIN_PATH_TXT,"r",encoding="utf-8") as f: p=f.read().strip()
            try:
                b=h2o.load_model(p)
                return b.predict_contributions(hf_row).as_data_frame().iloc[0].to_dict()
            except Exception: return {}
        return {}
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--csv_in", required=True)
    ap.add_argument("--out_csv", default="results/batch_results.csv")
    ap.add_argument("--jsonl", default="")
    ap.add_argument("--gen_playbooks", action="store_true")
    args=ap.parse_args()
    df=pd.read_csv(args.csv_in)
    if "domain" not in df.columns: raise ValueError("Input CSV must contain a 'domain' column.")
    os.makedirs("results", exist_ok=True); 
    if args.gen_playbooks: os.makedirs("results/playbooks", exist_ok=True)
    h2o.init(); model=_load_model()
    rows=[]; jfp=open(args.jsonl,"w",encoding="utf-8") if args.jsonl else None
    try:
        for domain in df["domain"].astype(str):
            feats=compute_features(domain).to_row()
            hdf=h2o.H2OFrame(pd.DataFrame([feats]))
            score=_predict_score(model,hdf); cls="DGA" if score>=0.5 else "Legit"
            contribs=_predict_contribs(model,hdf)
            parts=summarize_contributions(contribs, topk=3) if contribs else {"risk_drivers":[], "benign_signals":[]}
            summary={"domain":domain,"classification":cls,"score":score, **parts}
            playbook_path=""
            if args.gen_playbooks:
                md=generate_playbook(summary)
                safe=domain.replace("/","_").replace("\\","_").replace(".","_")
                playbook_path=os.path.join("results","playbooks",f"{safe}.md")
                with open(playbook_path,"w",encoding="utf-8") as f: f.write(md)
            rows.append({"domain":domain,"classification":cls,"score":score,
                         "risk_drivers_json":json.dumps(parts["risk_drivers"]),
                         "benign_signals_json":json.dumps(parts["benign_signals"]),
                         "playbook_path":playbook_path})
            if jfp: jfp.write(json.dumps({"summary":summary,"playbook_path":playbook_path})+"\n")
        pd.DataFrame(rows).to_csv(args.out_csv, index=False)
        print(f"[✓] Wrote {len(rows)} rows to {args.out_csv}")
        if jfp: print(f"[✓] Wrote JSONL to {args.jsonl}")
    finally:
        if jfp: jfp.close()
if __name__=="__main__": main()
