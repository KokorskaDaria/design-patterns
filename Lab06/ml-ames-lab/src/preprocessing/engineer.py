DERIVED = ["TotalSF", "HouseAge"]


def add_features(frame):
    result = frame.copy()
    result["TotalSF"] = result["TotalBsmtSF"].fillna(0) + result["FirstFlrSF"]
    result["HouseAge"] = result["YrSold"] - result["YearBuilt"]
    return result
