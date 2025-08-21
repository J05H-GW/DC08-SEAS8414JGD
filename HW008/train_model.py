# train_model.py
import pandas as pd
import numpy as np
# JGD Libraries  #
import re
import json
from pycaret.clustering import setup as clu_setup, create_model as clu_create, assign_model, save_model as save_clu_model
##################
from pycaret.classification import *
import os
import matplotlib.pyplot as plt


def generate_synthetic_data(num_samples=500):
    """Generates a synthetic dataset of phishing and benign URL features."""
    print("Generating synthetic dataset...")

    features = [
        'having_IP_Address', 'URL_Length', 'Shortining_Service',
        'having_At_Symbol', 'double_slash_redirecting', 'Prefix_Suffix',
        'having_Sub_Domain', 'SSLfinal_State', 'URL_of_Anchor', 'Links_in_tags',
        'SFH', 'Abnormal_URL'
    ]

    num_phishing = num_samples // 2
    num_benign = num_samples - num_phishing

    phishing_data = {
        'having_IP_Address': np.random.choice([1, -1], num_phishing, p=[0.3, 0.7]),
        'URL_Length': np.random.choice([1, 0, -1], num_phishing, p=[0.5, 0.4, 0.1]),
        'Shortining_Service': np.random.choice([1, -1], num_phishing, p=[0.6, 0.4]),
        'having_At_Symbol': np.random.choice([1, -1], num_phishing, p=[0.4, 0.6]),
        'double_slash_redirecting': np.random.choice([1, -1], num_phishing, p=[0.3, 0.7]),
        'Prefix_Suffix': np.random.choice([1, -1], num_phishing, p=[0.7, 0.3]),
        'having_Sub_Domain': np.random.choice([1, 0, -1], num_phishing, p=[0.6, 0.3, 0.1]),
        'SSLfinal_State': np.random.choice([-1, 0, 1], num_phishing, p=[0.6, 0.3, 0.1]),
        'URL_of_Anchor': np.random.choice([-1, 0, 1], num_phishing, p=[0.5, 0.3, 0.2]),
        'Links_in_tags': np.random.choice([-1, 0, 1], num_phishing, p=[0.4, 0.4, 0.2]),
        'SFH': np.random.choice([-1, 0, 1], num_phishing, p=[0.7, 0.2, 0.1]),
        'Abnormal_URL': np.random.choice([1, -1], num_phishing, p=[0.5, 0.5])
    }

    benign_data = {
        'having_IP_Address': np.random.choice([1, -1], num_benign, p=[0.05, 0.95]),
        'URL_Length': np.random.choice([1, 0, -1], num_benign, p=[0.1, 0.6, 0.3]),
        'Shortining_Service': np.random.choice([1, -1], num_benign, p=[0.1, 0.9]),
        'having_At_Symbol': np.random.choice([1, -1], num_benign, p=[0.05, 0.95]),
        'double_slash_redirecting': np.random.choice([1, -1], num_benign, p=[0.05, 0.95]),
        'Prefix_Suffix': np.random.choice([1, -1], num_benign, p=[0.1, 0.9]),
        'having_Sub_Domain': np.random.choice([1, 0, -1], num_benign, p=[0.1, 0.4, 0.5]),
        'SSLfinal_State': np.random.choice([-1, 0, 1], num_benign, p=[0.05, 0.15, 0.8]),
        'URL_of_Anchor': np.random.choice([-1, 0, 1], num_benign, p=[0.1, 0.2, 0.7]),
        'Links_in_tags': np.random.choice([-1, 0, 1], num_benign, p=[0.1, 0.2, 0.7]),
        'SFH': np.random.choice([-1, 0, 1], num_benign, p=[0.1, 0.1, 0.8]),
        'Abnormal_URL': np.random.choice([1, -1], num_benign, p=[0.1, 0.9])
    }

    df_phishing = pd.DataFrame(phishing_data)
    df_benign = pd.DataFrame(benign_data)

    df_phishing['label'] = 1
    df_benign['label'] = 0

    final_df = pd.concat([df_phishing, df_benign], ignore_index=True)
    return final_df.sample(frac=1).reset_index(drop=True)


def train():
    model_path = 'models/phishing_url_detector'
    plot_path = 'models/feature_importance.png'

    if os.path.exists(model_path + '.pkl'):
        print("Model and plot already exist. Skipping training.")
        return

    data = generate_synthetic_data()
    os.makedirs('data', exist_ok=True)
    data.to_csv('data/phishing_synthetic.csv', index=False)

    print("Initializing PyCaret Setup...")
    s = setup(data, target='label', session_id=42, verbose=False)

    print("Comparing models...")
    best_model = compare_models(n_select=1, include=['rf', 'et', 'lightgbm'])

    print("Finalizing model...")
    final_model = finalize_model(best_model)

    # NEW: Plot feature importance and save it to a file
    print("Saving feature importance plot...")
    os.makedirs('models', exist_ok=True)
    plot_model(final_model, plot='feature', save=True)
    # PyCaret saves it as 'Feature Importance.png', let's rename it
    os.rename('Feature Importance.png', plot_path)

    print("Saving model...")
    save_model(final_model, model_path)
    print(f"Model and plot saved successfully.")


# --- THREAT ATTRIBUTION (Clustering) ---
# --- THREAT ATTRIBUTION (Clustering) ---
def train_threat_attribution_from_csv(csv_path="data/phishing_synthetic.csv"):
    import pandas as pd, os
    os.makedirs("models", exist_ok=True)

    df = pd.read_csv(csv_path)
    if "label" not in df.columns:
        raise ValueError("El CSV no tiene columna 'label' (0/1).")

    mal = df[df["label"] == 1].copy()
    if mal.empty:
        raise ValueError("No hay filas maliciosas para entrenar clustering.")

    # Usar solo features (sin 'label' ni 'truth_profile')
    feature_cols = [c for c in mal.columns if c not in ["label", "truth_profile"]]
    X = mal[feature_cols]

    # Entrenar K-Means (k=3)
    clu_setup(data=X, session_id=42, normalize=True, verbose=False)
    kmeans = clu_create("kmeans", num_clusters=3)
    assigned = assign_model(kmeans)   # contiene columna 'Cluster'

    # Normaliza 'Cluster' a enteros (soporta valores tipo "Cluster 0")
    norm_cluster = (
        assigned["Cluster"].astype(str).str.extract(r'(\d+)').astype(int)[0]
    )
    assigned = assigned.copy()
    assigned["Cluster_id"] = norm_cluster

    # Calcula centros por Cluster_id
    centers = X.assign(Cluster_id=assigned["Cluster_id"]).groupby("Cluster_id").mean()

    # Heurística para nombrar clusters
    scores = {}
    for cid, row in centers.iterrows():
        crime = max(0, row.get("Shortining_Service", 0)) + max(0, row.get("having_IP_Address", 0)) \
                + max(0, row.get("Prefix_Suffix", 0)) + max(0, row.get("URL_Length", 0))
        state = max(0, row.get("SSLfinal_State", 0)) - max(0, row.get("Shortining_Service", 0)) \
                - max(0, row.get("having_IP_Address", 0))
        hack  = max(0, row.get("having_Sub_Domain", 0)) + max(0, row.get("URL_of_Anchor", 0))
        scores[int(cid)] = {"crime": crime, "state": state, "hack": hack}

    taken, labels = set(), {}
    for cid, d in sorted(scores.items(), key=lambda x: max(x[1].values()), reverse=True):
        for name in sorted(d, key=d.get, reverse=True):
            if name not in taken:
                taken.add(name); labels[cid] = name; break

    name_map = {"crime": "ORGANIZED_CYBERCRIME", "state": "STATE_SPONSORED", "hack": "HACKTIVIST"}
    cluster_profile_map = {str(cid): name_map.get(lbl, "UNKNOWN") for cid, lbl in labels.items()}

    save_clu_model(kmeans, "models/threat_actor_profiler")
    with open("models/cluster_profile_map.json", "w", encoding="utf-8") as f:
        json.dump(cluster_profile_map, f, indent=2)

    print("Cluster → Perfil:", cluster_profile_map)

# --- llama al clustering tras tu entrenamiento actual ---
if __name__ == "__main__":
    train()  # (tu función original)
    train_threat_attribution_from_csv("data/phishing_synthetic.csv")
##########################################################################

#if __name__ == "__main__":
#    train()