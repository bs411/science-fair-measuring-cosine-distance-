import numpy as np
import pandas as pd
from gensim.models import KeyedVectors
from scipy.linalg import orthogonal_procrustes

# Settings you can change:
MIN_COUNT_BOTH = 100 # Only keep words that have been used at least 100 times in Both years

kv18 = KeyedVectors.load("data/vectors_2018.kv")
kv25 = KeyedVectors.load("data/vectors_2025.kv")

# Words that have a vector in both years:
shared = [w for w in kv18.index_to_key if w in kv25.key_to_index]
print("Words in both years:", len(shared))

# One row per word, scaled to length 1 so only direction matters
A = np.array([kv18.get_vector(w, norm=True) for w in shared]) #2018
B = np.array([kv25.get_vector(w, norm=True) for w in shared]) #2025

# Procrustes alignment: finds the best rotation that lines uo the 2018 with the 2025 space
R, _ = orthogonal_procrustes(A, B)
A_aligned = A @ R

rows = []
for i, w in enumerate(shared):
    count18 = kv18.get_vecattr(w, "count")
    count25 = kv25.get_vecattr(w, "count")
    if count18 < MIN_COUNT_BOTH or count25 < MIN_COUNT_BOTH:
        continue
    cos_sim = float(np.dot(A_aligned[i], B[i])) # both have a length of 1
    rows.append({
        "word": w,
        "count_2018": count18,
        "count_2025": count25,
        "log_freq": np.log10((count18 + count25) / 2),
        "change": 1 - cos_sim, # cosine distance
    })

df = pd.DataFrame(rows)
df.to_csv("results.csv", index=False)

print("Words kept (used", MIN_COUNT_BOTH, "+ times in both years):", len(df))
print()
print("Biggest change:")
print(df.sort_values("change", ascending=False).head(10)[["word", "change"]].to_string(index=False))
print()
print("Smallest change:")
print(df.sort_values("change").head(10)[["word", "change"]].to_string(index=False))

