# вага < 3000 коеф = 2.5

from container import Container

class BasicContainer(Container):
    def consumption(self):              # витрати палива
        return 2.50 * self.weight

