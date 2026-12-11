from importlib import import_module

from src.models.base import Regressor


# Factory: configuration maps public names to constructors.
def create_component(registry, name, **options):
    module_name, attribute = registry[name].rsplit(".", 1)
    constructor = getattr(import_module(module_name), attribute)
    return constructor(**options)


def create_model(config, name) -> Regressor:
    return create_component(config["models"], name, random_state=config["random_state"])
