# compute_embeddings.py
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import torch
import os
import numpy as np

BASE_DIR = os.path.join(os.path.dirname(__file__), "static/wardrobe")
CATEGORIES = ["shirts", "pants", "stoles", "shoes"]

print("Loading CLIP model... this downloads weights the first time. (may take a few minutes)")
model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
model.eval()

@torch.no_grad()
def get_image_embedding(path):
    img = Image.open(path).convert("RGB")
    inputs = processor(images=img, return_tensors="pt")
    emb = model.get_image_features(**inputs)
    return emb.squeeze().cpu().numpy()

embeddings = {}
for cat in CATEGORIES:
    folder = os.path.join(BASE_DIR, cat)
    names = []
    embs = []
    if not os.path.isdir(folder):
        print(f"Warning: folder not found: {folder}")
        continue
    for f in sorted(os.listdir(folder)):
        if f.lower().endswith(('.jpg', '.jpeg', '.png')):
            path = os.path.join(folder, f)
            print(f"Processing {cat}/{f}")
            emb = get_image_embedding(path)
            names.append(f)
            embs.append(emb)
    embeddings[cat] = {"names": np.array(names), "embeddings": np.array(embs)}

np.save(os.path.join(os.path.dirname(__file__), "category_embeddings.npy"), embeddings)
print("Saved category_embeddings.npy")
