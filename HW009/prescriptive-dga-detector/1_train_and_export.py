#!/usr/bin/env python3
import argparse, json, os, sys
import pandas as pd
SMALL_DATA_THRESHOLD = 200
try:
    import h2o
    from h2o.automl import H2OAutoML
except Exception as e:
    print("ERROR: h2o is required. pip install h2o", file=sys.stderr); raise
from src.features import compute_features
FEATURES=["length","entropy","digit_ratio","vowel_ratio","has_hyphen","unique_chars","consonant_run_max","char_diversity"]
def build_feature_frame(csv_path:str, target_col:str)->pd.DataFrame:
    df=pd.read_csv(csv_path)
    if target_col not in df.columns or "domain" not in df.columns:
        raise ValueError("CSV must have 'domain' and target")
    df[target_col]=df[target_col].str.lower().map({"dga":"dga","legit":"legit"}).fillna(df[target_col])
    feats=[compute_features(d).to_row() for d in df["domain"].astype(str)]
    fdf=pd.DataFrame(feats); fdf[target_col]=df[target_col].values; return fdf
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--csv", default="data/dga_demo.csv")
    ap.add_argument("--target", default="label")
    ap.add_argument("--time", type=int, default=60)
    ap.add_argument("--seed", type=int, default=42)
    args=ap.parse_args()
    os.makedirs("model", exist_ok=True)
    print(f"[i] Loading CSV: {args.csv}")
    pdf=build_feature_frame(args.csv, args.target)
    print("[i] Starting H2O..."); h2o.init()
    hf=h2o.H2OFrame(pdf); hf[args.target]=hf[args.target].asfactor()
    rows=hf.nrows; use_cv = rows >= SMALL_DATA_THRESHOLD
    if use_cv:
        print("[i] Splitting train/valid..."); train, valid = hf.split_frame(ratios=[0.8], seed=args.seed)
        print(f"[i] Running H2O AutoML with CV (rows={rows})...")
        aml=H2OAutoML(max_runtime_secs=args.time, seed=args.seed, stopping_metric="AUC", sort_metric="AUC", balance_classes=True, nfolds=5)
        aml.train(y=args.target, x=FEATURES, training_frame=train, validation_frame=valid)
    else:
        print(f"[!] Small dataset detected (rows={rows}). NO CV/validation.")
        print("[!] Tip: `make synth N=1000 OUT=data/dga_synth.csv` then train with that CSV.")
        aml=H2OAutoML(max_runtime_secs=max(args.time,30), seed=args.seed, stopping_metric="AUC", sort_metric="AUC", balance_classes=True, exclude_algos=["DeepLearning"], nfolds=0)
        aml.train(y=args.target, x=FEATURES, training_frame=hf)
    leader=aml.leader; print("[i] Leader:", leader.algo); print(aml.leaderboard.head(rows=10))
    mojo_path=None
    try:
        mojo_path=h2o.save_mojo(model=leader, path="model", force=True)
    except Exception:
        try: mojo_path=leader.download_mojo(path="model", get_genmodel_jar=False)
        except Exception as e: print(f"[!] Could not save MOJO: {e}", file=sys.stderr)
    if mojo_path:
        target = os.path.join("model","DGA_Leader.zip")
        try: os.replace(mojo_path, target); mojo_path=target
        except Exception: pass
        print(f"[✓] MOJO saved to: {mojo_path}")
    else:
        print("[x] MOJO export failed.", file=sys.stderr)
    try:
        bin_dir = h2o.save_model(model=leader, path="model", force=True)
        with open(os.path.join("model","leader_path.txt"),"w",encoding="utf-8") as f: f.write(bin_dir)
        print(f"[✓] Binary model saved to: {bin_dir}")
    except Exception as e:
        print(f"[x] Could not save binary model: {e}", file=sys.stderr)
    with open(os.path.join("model","features.json"),"w",encoding="utf-8") as f: json.dump(FEATURES,f,indent=2)
    print("[✓] Done.")
if __name__=="__main__": main()
