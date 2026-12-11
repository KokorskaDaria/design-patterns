from math import sqrt
from interfaces import IPort, IShip

class Port(IPort):
    def __init__(self, ID, latitude, longitude):
        self.ID = ID
        self.latitude = latitude
        self.longitude = longitude

        self.containers = []
        self.history = []
        self.current = []

    def getDistance(self, other):          # d = кор (х1 - x2)^2 + (y1 - y2)^2
        return sqrt(
            (self.latitude - other.latitude)**2 + (self.longitude - other.longitude)**2
        )

    def incomingShip(self, ship):          # додати корабель до списків
        if ship not in self.current:
            self.current.append(ship)

        if ship not in self.history:
            self.history.append(ship)

    def outgoingShip(self, ship):          # забрати корабель зі списку
        if ship in self.current:
            self.current.remove(ship)

