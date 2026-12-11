# контейнер для рідин коеф = 4

from heavy_container import HeavyContainer

class LiquidContainer(HeavyContainer):
    def consumption(self):
        return 4.00 * self.weight