import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt


def save_plots(actual, predicted, directory):
    figure, axis = plt.subplots()
    axis.scatter(actual, predicted, alpha=0.5)
    low = min(min(actual), min(predicted))
    high = max(max(actual), max(predicted))
    axis.plot([low, high], [low, high], color="black")
    axis.set(xlabel="Actual price (USD)", ylabel="Predicted price (USD)")
    figure.savefig(directory / "actual_vs_predicted.png", bbox_inches="tight")
    plt.close(figure)

    figure, axis = plt.subplots()
    axis.hist(actual - predicted, bins=25)
    axis.set(xlabel="Actual minus predicted (USD)", ylabel="Count")
    figure.savefig(directory / "residuals.png", bbox_inches="tight")
    plt.close(figure)
