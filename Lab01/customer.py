from bill import Bill


class Customer:  # дані + дії
    def __init__ (self, ID, name, age, operators, bills, limitingAmount, operatorID=0):
        self.ID = ID
        self.name = name
        self.age = age
        self.operators = operators          # посилання на список
        self.bills = bills                  # 2
        self.limitingAmount = limitingAmount
        self.operator = operators[operatorID]   # дістати ел зі списку
        self.bill = Bill(limitingAmount)

    def _charge(self, cost):            # перевірка по ліміту
        if not self.bill.check(cost):
            print(f" {self.name}: Відхилено")
            return False

        self.bill.add(cost)

        if self.bill.currentDebt > 0.9 * self.bill.limitingAmount:
            print(f" Увага, {self.name}, перевищено 90% ліміту! ")

        print(f"  {self.name}: +{cost:.2f}, борг = {self.bill.currentDebt:.2f}")
        return True

    def talk(self, minute, other):
        cost = self.operator.calculateTalkingCost(minute, self)     # рахує вартість
        self._charge(cost)                                          # перевірка ліміту

    def message(self, quantity, other):
        cost = self.operator.calculateMessageCost(quantity, self, other)
        self._charge(cost)

    def connection(self, amount):
        cost = self.operator.calculateNetworkCost(amount)
        self._charge(cost)

    def pay(self, amount):
        self.bill.pay(amount)
        print(f"  {self.name} сплатив {amount:.2f}, борг = {self.bill.currentDebt:.2f}")

    def changeOperator(self, operatorID):
        self.operator = self.operators[operatorID]
        print(f"  {self.name} тепер має оператора {operatorID}")

    def changeLimit(self, amount):
        self.bill.changeTheLimit(amount)
        self.limitingAmount = amount
        print(f"  {self.name}: новий ліміт = {amount:.2f}")



