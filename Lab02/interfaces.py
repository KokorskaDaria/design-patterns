from abc import ABC, abstractmethod

class IPort(ABC):                       # обов'язкові операції для портів
    @abstractmethod
    def incomingShip(self, ship):       # приймання кораблів
        pass

    @abstractmethod
    def outgoingShip(self, ship):       # відправлення кораблів
        pass

class IShip(ABC):                       # обов'язкові операції для кораблів
    @abstractmethod
    def sailTo(self, port):             # переміщувати корабель до іншого порту
        pass

    @abstractmethod
    def reFuel(self, amount):           # додавати паливо
        pass

    @abstractmethod
    def load(self, container):          # завантажувати контейнер
        pass

    @abstractmethod
    def unLoad(self, container):        # розвантажувати контейнер
        pass

