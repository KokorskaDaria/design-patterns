# охолодження контейнерів коеф = 5

from heavy_container import HeavyContainer

class RefrigeratedContainer(HeavyContainer):
    def consumption(self):
        return 5.00 * self.weight
