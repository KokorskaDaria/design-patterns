from sklearn.dummy import DummyRegressor


def create(random_state):
    return DummyRegressor(strategy="median")
