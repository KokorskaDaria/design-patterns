from sklearn.model_selection import train_test_split


def split_data(X, y, random_state):
    X_train, X_rest, y_train, y_rest = train_test_split(
        X, y, test_size=0.30, random_state=random_state,
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_rest, y_rest, test_size=0.50, random_state=random_state,
    )
    return (X_train, y_train), (X_val, y_val), (X_test, y_test)
