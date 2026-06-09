from matplotlib import pyplot as plt

from src.params import RetrievalParams


def plot_retrieval_metrics(p: RetrievalParams, metrics: dict) -> plt.Figure:
    strategies = {"fixed": f"Fixed ({p.params.size})", "sliding": f"Sliding ({p.params.size}/{p.params.step})"}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    for key, label in strategies.items():
        results = metrics[key]
        ks = [int(k[1:]) for k in results]
        recalls = [v["recall"] for v in results.values()]
        mrrs = [v["mrr"] for v in results.values()]

        ax1.plot(ks, recalls, marker="o", label=label)
        ax2.plot(ks, mrrs, marker="o", label=label)

    ax1.set(title="Recall@k", xlabel="k", ylabel="Recall", ylim=(0, 1))
    ax2.set(title="MRR", xlabel="k", ylabel="MRR", ylim=(0, 1))

    for ax in (ax1, ax2):
        ax.legend()
        ax.grid(alpha=0.3)

    fig.suptitle(f"Retrieval metrics — model={p.model}, chunk_size={p.params.size}, step={p.params.step}", y=1.02)
    plt.tight_layout()

    return fig
