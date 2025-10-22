from flask import Flask, jsonify
from flask_cors import CORS
import numpy as np
import os
import random
from sklearn.metrics.pairwise import cosine_similarity

# === Flask setup ===
app = Flask(__name__, static_folder="static")
CORS(app)

BASE_DIR = os.path.dirname(__file__)
EMBED_FILE = os.path.join(BASE_DIR, "category_embeddings.npy")

# === Load embeddings ===
if not os.path.exists(EMBED_FILE):
    raise RuntimeError("Run compute_embeddings.py first to create category_embeddings.npy")

emb = np.load(EMBED_FILE, allow_pickle=True).item()

# === AI Outfit Selection Logic ===
def pick_best_full_outfit():
    shirts = emb.get("shirts", {"names": [], "embeddings": np.array([])})
    pants = emb.get("pants", {"names": [], "embeddings": np.array([])})
    stoles = emb.get("stoles", {"names": [], "embeddings": np.array([])})
    shoes = emb.get("shoes", {"names": [], "embeddings": np.array([])})

    if len(shirts["names"]) == 0 or len(pants["names"]) == 0 or len(stoles["names"]) == 0 or len(shoes["names"]) == 0:
        return None

    i = random.randint(0, len(shirts["names"]) - 1)
    s_emb = shirts["embeddings"][i].reshape(1, -1)

    pant_sims = cosine_similarity(s_emb, pants["embeddings"])[0]
    stole_sims = cosine_similarity(s_emb, stoles["embeddings"])[0]
    shoe_sims = cosine_similarity(s_emb, shoes["embeddings"])[0]

    top_pants_idx = np.argsort(pant_sims)[-3:]
    top_stoles_idx = np.argsort(stole_sims)[-3:]
    top_shoes_idx = np.argsort(shoe_sims)[-3:]

    p_idx = int(random.choice(top_pants_idx))
    t_idx = int(random.choice(top_stoles_idx))
    sh_idx = int(random.choice(top_shoes_idx))

    total = float(pant_sims[p_idx]) + float(stole_sims[t_idx]) + float(shoe_sims[sh_idx])

    return {
        "shirt": shirts["names"][i],
        "pant": pants["names"][p_idx],
        "stole": stoles["names"][t_idx],
        "shoe": shoes["names"][sh_idx],
        "score": total
    }

# === Flask routes ===
@app.route("/generate")
def generate():
    choice = pick_best_full_outfit()
    if choice is None:
        return jsonify({"error": "Not enough items in wardrobe categories"}), 400

    return jsonify({
        "shirt_url": f"/static/wardrobe/shirts/{choice['shirt']}",
        "pant_url": f"/static/wardrobe/pants/{choice['pant']}",
        "stole_url": f"/static/wardrobe/stoles/{choice['stole']}",
        "shoe_url": f"/static/wardrobe/shoes/{choice['shoe']}",
        "score": choice["score"]
    })

@app.route("/")
def home():
    return "AI Outfit Recommender backend is running! Use /generate to get an outfit."

# === Run server ===
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
