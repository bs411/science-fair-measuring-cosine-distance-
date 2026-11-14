import pandas as pd
from nltk.corpus import wordnet as wn 

df = pd.read_csv("results.csv")

# Polysemy is how many meanings WordNet lists for each word
df["polysemy"] = [len(wn.synsets(w)) for w in df["word"]]

# Wordnet is going to leave out words it doesn't know like slang
missing = (df["polysemy"] == 0).sum()
df = df[df["polysemy"] > 0]

df.to_csv("results_with_polysemy.csv", index=False)

print("Words dropped (not in WordNet):", missing)
print("Words kept:", len(df))
print()
print("Most meanings:")
print(df.sort_values("polysemy", ascending=False).head(8)[["word", "polysemy"]].to_string(index=False))
print()
print("Fewest meanings:")
print(df.sort_values("polysemy").head(8)[["word", "polysemy"]].to_string(index=False))