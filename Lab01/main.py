import json
import sys

from customer import Customer
from telecom_operator import Operator

DEFAULT_INPUT = {
    "N": 2, "M": 1, # к-сть клієнтів і к-сть операторів
    "operations": [
        {"op": 2, "id": 0, "talkingCharge": 2.0, "messageCost": 1.0, "networkCharge": 0.05, "discountRate": 20}, # ств оператора
        {"op": 1, "id": 0, "name": "Ana", "age": 17, "operatorID": 0, "limit": 500.0},             # ств клієнта
        {"op": 1, "id": 1, "name": "Bogdan", "age": 24, "operatorID": 0, "limit": 300.0},          # ств клієнта
        {"op": 3, "customer": 0, "other": 1, "minute": 30},                     # телеф розмова
        {"op": 4, "customer": 1, "other": 0, "quantity": 10},                   # повідомлення
        {"op": 5, "customer": 0, "amount": 200},                # використ інтернету
        {"op": 6, "customer": 0, "amount": 20.0},               # погасити борг
        {"op": 8, "customer": 0, "amount": 750.0},              # зміна ліміту
    ],
}

def main():
    if len(sys.argv) > 1:              # читати дані з імпорт файлу
        with open(sys.argv[1], encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = DEFAULT_INPUT           # інакше дефолт приклад

    N, M = data["N"], data["M"]
    if N == M:                      # за умовою
        print("Помилка: M має бути не рівним N")
        return

    customers = [None] * N      # масив для клієнтів
    operators = [None] * M      # масив для операторів
    bills = [None] * N          # масив для рахунків

    for step, o in enumerate(data["operations"], 1):
        op = o["op"]                                # в масиві о по "op"
        print(f"Крок {step}: операція {op}")

        if op == 1:
            c = Customer(o["id"], o["name"], o["age"], operators, bills, o["limit"], o["operatorID"])  # об'єкт в с, Анна

            customers[c.ID] = c     # кладе с на 0 поз
            bills[c.ID] = c.bill

        elif op == 2:       # об'єкт в масив
            operators[o["id"]] = Operator(o["id"], o["talkingCharge"], o["messageCost"], o["networkCharge"], o["discountRate"])

        elif op == 3:
            customers[o["customer"]].talk(o["minute"], customers[o["other"]])

        elif op == 4:
            customers[o["customer"]].message(o["quantity"], customers[o["other"]])

        elif op == 5:
            customers[o["customer"]].connection(o["amount"])

        elif op == 6:
            customers[o["customer"]].pay(o["amount"])

        elif op == 7:
            customers[o["customer"]].changeOperator(o["operatorID"])

        elif op == 8:
            customers[o["customer"]].changeLimit(o["amount"])

    print("\nПідсумок:")

    for c in customers:
        if c is not None:
            print(f"  {c.name}: борг = {c.bill.currentDebt:.2f}, ліміт = {c.bill.limitingAmount:.2f}")


main()