import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import final


class IAcct(ABC):                               # операції з рахунком
    @abstractmethod
    def getBalance(self) -> int:                # поточний баланс
        ...

    @abstractmethod
    def withdraw(self, amount: int) -> None:    # зняти з рахунку
        ...

    @abstractmethod
    def deposit(self, amount: int) -> None:     # зарахувати на рахунок
        ...


class IObserver(ABC):                           # сповіщення
    @abstractmethod
    def update(self, account: IAcct, amount: int) -> None:      # прийняти сповіщення про переказ
        ...


class ISubject(ABC):                            # підписка, відписка, сповіщення
    @abstractmethod
    def attach(self, observer: IObserver) -> None:      # підписка
        ...

    @abstractmethod
    def detach(self, observer: IObserver) -> None:      # відписка
        ...

    @abstractmethod
    def notify(self, amount: int) -> None:              # сповіщення
        ...


class Account(IAcct, ISubject):                                   # зберігає баланс
    def __init__(self, balance: int) -> None:
        if type(balance) is not int or balance < 0:
            raise ValueError("Початковий баланс має бути невід’ємним цілим числом.")
        self._balance = balance
        self._observers: list[IObserver] = []

    def getBalance(self) -> int:                        # повертає баланс
        return self._balance

    def withdraw(self, amount: int) -> None:            # перевірка суми
        if type(amount) is not int or not 0 < amount <= self._balance:
            raise ValueError("Некоректна сума зняття або недостатньо коштів.")
        self._balance -= amount

    def deposit(self, amount: int) -> None:             # додає гроші
        if type(amount) is not int or amount <= 0:
            raise ValueError("Сума переказу має бути додатним цілим числом.")
        self._balance += amount
        self.notify(amount)

    def attach(self, observer: IObserver) -> None:      # наявн клієнта у списку
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: IObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, amount: int) -> None:
        for observer in self._observers.copy():
            if observer in self._observers:
                observer.update(self, amount)


class ATMController:                                    # авторизація і зняття коштів
    def __init__(self, account: IAcct) -> None:
        self._account = account
        self._customer: Customer | None = None

    def authorize(self, customer: "Customer") -> None:  # зберг клієнта як авторизованого
        self._customer = customer

    def logout(self) -> None:                           # завершує сесію
        self._customer = None

    def handleWithdrawal(self, amount: int) -> None:    # пер автор клієнта
        if self._customer is None:
            raise PermissionError("Клієнт має авторизуватися.")
        if not 0 < amount <= self._account.getBalance():
            raise ValueError("Некоректна сума зняття або недостатньо коштів.")
        self._account.withdraw(amount)


class Customer(IObserver):                              # дії клієнта
    def __init__(self, name: str, atm: ATMController) -> None:
        self._name = name
        self._atm = atm

    @final
    def update(self, account: IAcct, amount: int) -> None:          # отр спов і запуск спіл алгоритм
        if not self._should_withdraw(amount):
            return
        withdrawal = self._calc_withdraw_amount(account.getBalance())
        if withdrawal > 0:
            self.withdraw(withdrawal)
            self._after_withdraw(withdrawal)

    def withdraw(self, amount: int) -> None:                        #
        self._atm.handleWithdrawal(amount)

    def _should_withdraw(self, amount: int) -> bool:
        return True

    @abstractmethod
    def _calc_withdraw_amount(self, balance: int) -> int:
        ...

    def _after_withdraw(self, withdrawn: int) -> None:
        pass


class FullBalanceCustomer(Customer):                    # клієнт знімає все
    def _calc_withdraw_amount(self, balance: int) -> int:
        return balance

    def _after_withdraw(self, withdrawn: int) -> None:
        print(f"{self._name} зняла весь баланс: {withdrawn} грн.")


class ReserveCustomer(Customer):                        # клієнт знімає понад резерв
    def __init__(self, name: str, atm: ATMController, reserve: int) -> None:
        super().__init__(name, atm)
        if type(reserve) is not int or reserve < 0:
            raise ValueError("Резерв має бути невід’ємним цілим числом.")
        self._reserve = reserve

    def _calc_withdraw_amount(self, balance: int) -> int:
        return max(0, balance - self._reserve)

    def _after_withdraw(self, withdrawn: int) -> None:
        print(f"{self._name} зняла понад резерв: {withdrawn} грн.")


def main() -> None:
    path = Path(__file__).with_name("data.json")        # чит json
    with path.open(encoding="utf-8") as file:
        scenarios = json.load(file)

    for scenario in scenarios:                          # сцен json
        account = Account(scenario["initial_balance"])
        atm = ATMController(account)
        name = scenario["name"]
        policy = scenario["policy"]

        if policy == "full_balance":
            customer = FullBalanceCustomer(name, atm)
        elif policy == "reserve":
            customer = ReserveCustomer(name, atm, scenario["reserve"])
        else:
            raise ValueError(f"Невідома політика зняття: {policy}")

        print(f"\n{name}. Початковий баланс: {account.getBalance()} грн.")
        atm.authorize(customer)
        account.attach(customer)
        try:
            for amount in scenario["deposits_while_authorized"]:
                print(f"Переказ: {amount} грн.")
                account.deposit(amount)
                print(f"Баланс: {account.getBalance()} грн.")
        finally:
            account.detach(customer)
            atm.logout()

        for amount in scenario["deposits_after_logout"]:
            account.deposit(amount)
            print(f"Переказ після виходу: {amount} грн. Баланс: {account.getBalance()} грн.")


if __name__ == "__main__":
    main()
