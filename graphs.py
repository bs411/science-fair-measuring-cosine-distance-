import numpy as np
import matplotlib
matplotlib.use ("Agg")
import matplotlib.pyplot as plt
from scipy import stats
# Fake data: Just to test
# Replace period arrays with real values.
rng = np.random.default_rng(0)
n = 100
periods = {
    "2018": { 
        "frequency": rng.uniform(1, 10, n),
        "polysemy": rng.uniform(0, 1, n),
        "change": rng.uniform(0, 1, n),
        "color": "tab:blue",
    },
    "2025": {
        "frequency": rng.uniform(1, 10, n),
        "polysemy": rng.uniform(1, 20, n),
        "change": rng.uniform(0, 1, n),
        "color": "tab:orange",
    },
}

    # rng.uniform(1, 10, n): Give me 100 random numbers from 1-10
    # rng: random number generator 

    # uniform: means every number, high or low cosine, has an 
    # equal chance of coming up

    # numbers in parentheses signify (min., max., how many numbers 
    # code can make)

    # n = 100, which was stated before, so that's how many values
    # you can have

    # frequency: 100 rn 1-10
    # polysemy: 100 rn 1-20
    # change: 100 rn 0-1
    

def make_graph(x_key, x_label, title, filename):
    fig, ax = plt.subplots(figsize=(6, 4.5))
    for label, d in periods.items():
        x, y = d[x_key], d ["change"]
        ax.scatter(x, y, alpha=0.5, color=d["color"], label=label)
        r = stats.linregress(x, y)
        line_x = np.array([x.min(), x.max()])
        ax.plot(line_x, r.intercept + r.slope * line_x, color=d["color"],
                linewidth=2, label=f"{label} trend (slope {r.slope:.3f})")
    ax.set_xlabel(x_label)
    ax.set_ylabel("Semantic Change")
    ax.set_title(title)
    ax.legend()
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close()
    print("saved", filename)

make_graph("frequency", "Word frequency (log scale)",
           "Law of Conformity", "law_of_conformity.png")
make_graph("polysemy", "Polysemy (number of meanings)",
           "Law of Innovation", "law_of_innovation.png")

        
