# клас Bill
class Bill: #рахунок зберігає ліміт і борг

    def __init__(self, limitingAmount):   # конструктор з 1 параметром, приймає лише ліміт
        self.limitingAmount = limitingAmount
        self.currentDebt = 0.0

    def check(self, amount):
        """docstring """
        # перевірка на перевищення ліміту
        return self.currentDebt + amount <= self.limitingAmount

    def add(self, amount):  # додати борг
        self.currentDebt += amount

    def pay(self, amount):  # оплатити частину боргу
        self.currentDebt = max(0.0, self.currentDebt - amount)

    def changeTheLimit(self, amount):   # змінити лімітч
        self.limitingAmount = amount





