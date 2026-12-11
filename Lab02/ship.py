from interfaces import IShip
from heavy_container import HeavyContainer
from refrigerated_container import RefrigeratedContainer
from liquid_container import LiquidContainer

class Ship(IShip):
    def __init__(self, ID, port, totalWeightCapasity, maxNumberOfAllContainers,
                 maxNumberOfHeavyContainers, maxNumberOfRefrigeratedContainers,
                 maxNumberOfLiquidContainers, fuelConsumptionPerKM):

        self.ID = ID
        self.currentPort = port
        self.fuel = 0.0
        self.containers = []
        self.totalWeightCapasity = totalWeightCapasity
        self.maxNumberOfAllContainers = maxNumberOfAllContainers
        self.maxNumberOfHeavyContainers = maxNumberOfHeavyContainers
        self.maxNumberOfRefrigeratedContainers = maxNumberOfRefrigeratedContainers
        self.maxNumberOfLiquidContainers = maxNumberOfLiquidContainers
        self.fuelConsumptionPerKM = fuelConsumptionPerKM

        port.incomingShip(self)
    def reFuel(self, amount):                               # заправка корабля
        if amount < 0:
            return False
        self.fuel += amount
        return True
    def load(self, container):                              # завантаження контейнера
        if container not in self.currentPort.containers:
            return False

        if len(self.containers) >= self.maxNumberOfAllContainers:
            return False

        totalWeight = sum(c.weight for c in self.containers)
        if totalWeight + container.weight > self.totalWeightCapasity:
            return False

        heavyCount = sum(isinstance(c, HeavyContainer) for c in self.containers)
        refrigeratedCouunt = sum(isinstance(c, RefrigeratedContainer) for c in self.containers)
        liquidCount = sum(isinstance(c, LiquidContainer) for c in self.containers)

        if isinstance(container, HeavyContainer):
            if heavyCount >= self.maxNumberOfHeavyContainers:
                return False

        if isinstance(container, RefrigeratedContainer):
            if refrigeratedCouunt >= self.maxNumberOfRefrigeratedContainers:
                return False

        if isinstance(container, LiquidContainer):
            if liquidCount >= self.maxNumberOfLiquidContainers:
                return False

        self.currentPort.containers.remove(container)
        self.containers.append(container)
        return True

    def unLoad(self, container):                            # розвантаження контейнера
        if container not in self.containers:
            return False

        self.containers.remove(container)
        self.currentPort.containers.append(container)
        return True

    def sailTo(self, port):                                 # переміщення корабля
        if port is self.currentPort:
            return False

        distance = self.currentPort.getDistance(port)
        containerConsumption = sum(c.consumption() for c in self.containers)

        requiredFuel = distance * (self.fuelConsumptionPerKM + containerConsumption)
        if self.fuel < requiredFuel:
            return False
        self.fuel -= requiredFuel

        self.currentPort.outgoingShip(self)
        self.currentPort = port
        port.incomingShip(self)



