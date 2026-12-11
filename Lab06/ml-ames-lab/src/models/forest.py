from sklearn.ensemble import RandomForestRegressor


def create(random_state):
    return RandomForestRegressor(n_estimators=200, random_state=random_state)
