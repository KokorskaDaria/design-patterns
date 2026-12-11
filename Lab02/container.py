from abc import ABC, abstractmethod
from interfaces import IShip

class Container(ABC):
    def __init__(self, ID, weight):           # забезпечує обов'язкові х-ки контейнерам
        self.ID = ID
        self.weight = weight

    @abstractmethod
    def consumption(self):                    # споживання палива
        pass

    def __eq__(self, other):                  # порівняння контейнерів за type, ID, weight
        if not isinstance(other, Container):
            return NotImplemented

        return(
            type(self) == type(other)
            and self.ID == other.ID
            and self.weight == other.weight
        )