class Operator:  # оператор зберігає тарифи
    def __init__(self, ID, talkingCharge, massageCost, networkCharge, discountRate):
        self.ID = ID
        self.talkingCharge = talkingCharge # ціна за хв розмови
        self.messageCost = massageCost # ціна за повідомлення
        self.networkCharge = networkCharge  # ціна за 1 мб
        self.discountRate = discountRate  # знижка %

    def _discounted(self, cost):  #додаткова ф-ія застосування знижки
        return cost * (1 - self.discountRate / 100)  # сума * (20% = 20/100 = 0.2)

    def calculateTalkingCost (self, minute, customer): # вартість розмови
        cost = minute * self.talkingCharge  # хв * тариф дзвінків
        if customer.age < 18 or customer.age > 65:
            cost = self._discounted(cost)
        return cost

    def calculateMessageCost (self, quantity, customer, other): # вартість повідомлення
        cost = quantity * self.messageCost # к-сть * тариф повідомлень
        if customer.operator.ID == other.operator.ID:
            cost = self._discounted(cost)
        return cost

    def calculateNetworkCost (self, amount): # вартість інтернету
        cost = amount * self.networkCharge
        return cost






