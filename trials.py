import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt 
from scipy import stats

# Setting you can change
N_TRIALS = 10         # how many random sets of words to test
WORD_PER_TRAILS = 30  # how many words are in each set
SEED = 1              # makes the random picks repeatable

# Small function words that WordNet doesn't cover well = leave them out
FUNCTION_WORDS = set("""
a an the and or but if so as of to in on at by for with from up out off over into than then
i me my we us our you your he him his she her it its they them their this that these those
who whom whose which what when where why how
is am are was were be been being do does did have has had will would can could shall should may might must
not no yes all any some each every both either neither
""".split())

df = pd.read_csv("results_with_polysemy.csv")
df = df[~df["word"].isin(FUNCTION_WORDS)]
print("Words available", len(df))

rows = []
trials = []
for t in range(N_TRIALS): # Makes trials repeatable. Each are repeated 10 times, 
# df.sample picks 30 random words to test. random_state takes picks and lets u repeat for the 2nd graph
    sample = df.sample(WORD_PER_TRAILS, random_state=SEED + t)
    conf = stats.linregress(sample["log_freq"], sample["change"])
    innov = stats.linregress(sample["polysemy"], sample["change"])
    rows.append({
        "trial": t + 1, 
        "conformity_slope": conf.slope,
        "conformity_p": conf.pvalue,
        "innovation_slope": innov.slope,
        "innovation_p": innov.pvalue,
    })
    trials.append(sample)

    results = pd.DataFrame(rows)
    results.to_csv("trial_results.csv", index=False)

    print()
    print(results.round(4).to_string(index=False))
    print()
    print("Confromity slope: average", round(results["conformity_slope"].mean(), 4),
        "| negative in", (results["conformity_slope"] < 0).sum(), "of", N_TRIALS, "trials")
    print("Innovation slope: average", round(results["innovation_slope"].mean(), 4),
        "| positive in", (results["innovation_slope"] > 0).sum(), "of", N_TRIALS, "trials")
    
    
    def make_graph(x_col, x_label, title, filename): 
        fig, ax = plt.subplots(figsize=(6, 4.5))
        # thin gray lines: the trend line from each of the other trials
        for sample in trials[1:]:
            r = stats.linregress(sample[x_col], sample["change"])
            xs = np.array([sample[x_col].min(), sample[x_col].max()])
            ax.plot(xs, r.intercept + r.slope * xs, color="gray", alpha=0.4, linewidth=1)
        #dots and bold line: trial 1
        first = trials[0]
        ax.scatter(first[x_col], first["change"], color="tab:blue", alpha=0.7,
                    label="Trial 1 words")
        r = stats.linregress(first[x_col], first["change"])
        xs = np.array([first[x_col].min(), first[x_col].max()])
        ax.plot(xs, r.intercept + r.slope * xs, color="tab:blue", linewidth=2.5,
                label="Trial 1 trend (slope " + str(round(r.slope, 4))+ ")")
        ax.plot([], [], color="gray", label="Other trials' trends")
        ax.set_xlabel(x_label)
        ax.set_ylabel("Semantic change, 2018 to 2025")
        ax.set_title(title)
        ax.legend()
        plt.tight_layout()
        plt.savefig(filename, dpi=150)
        plt.close()
        print("saved", filename)

    
    make_graph("log_freq", "Word frequency (log10 of average count)",
                "Law of Conformity", "law_of_conformity.png")
    make_graph("polysemy", "Polysemy (number of WordNet senses)",
                "Law of Innovation", "law_of_innovation.png")
        