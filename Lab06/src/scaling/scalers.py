from sklearn.preprocessing import FunctionTransformer, MinMaxScaler, StandardScaler


# Strategy: each scaler implements the scikit-learn transformer interface.
def standard():
    return StandardScaler()


def minmax():
    return MinMaxScaler()


def identity():
    return FunctionTransformer()
