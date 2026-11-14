from gensim.models import Word2Vec
from gensim.models.word2vec import LineSentence

# Settings you can change:
VECTOR_SIZE = 100 # how many numbers describe 1 word
WINDOW = 5 # how many words count on each side to be close together in cosine distance
MIN_COUNT = 20 # ignore words that appear fewer than 20 times (20 'cause that's the value we put as "MIN_COUNT")
EPOCHS = 10 # how many passes over the text
SEED = 42 # makes results repeatable

for year in ["2018", "2025"]: 
    print("Training", year, "...")
    sentences = LineSentence("data/" + year + "_clean.txt") # one line of text = one sentence
    model = Word2Vec(
        sentences,
        vector_size=VECTOR_SIZE,
        window=WINDOW,
        min_count=MIN_COUNT,
        sg=1, # skip-gram method
        epochs=EPOCHS, 
        workers=1, # 1 worker keeps code repeatable
        seed=SEED,
    )
    model.wv.save("data/vectors_" + year + ".kv")
    print(" word with vectors:", len(model.wv))
    if "water" in model.wv:
        print(" closest to 'water':", [w for w, s in model.wv.most_similar("water", topn=5)])
    
print("Done.")