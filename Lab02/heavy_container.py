# вага >= 3000 коеф = 3.0

from container import Container

class HeavyContainer(Container):
    def consumption(self):              # витрати палива
        return 3.00 * self.weight
    