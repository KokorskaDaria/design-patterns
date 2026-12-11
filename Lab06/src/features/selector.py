from sklearn.feature_selection import SelectKBest, f_regression


def make_selector(k):
    return SelectKBest(score_func=f_regression, k=k)
