from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error


def evaluate(actual, predicted):
    return {
        "mae": float(mean_absolute_error(actual, predicted)),
        "rmse": float(root_mean_squared_error(actual, predicted)),
        "r2": float(r2_score(actual, predicted)),
    }
