from sklearn.linear_model import Ridge


def create(random_state):
    return Ridge(alpha=10.0, random_state=random_state)
