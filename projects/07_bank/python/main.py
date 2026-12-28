"""Python version of VeyroPages 07 — Bank account simulation."""

import os


class ContractError(Exception):
    pass


class Account:
    def __init__(self, owner, balance):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        if not (amount > 0):
            raise ContractError("requires amount > 0")
        self.balance += amount
        return ("ok", self.balance)

    def withdraw(self, amount):
        if not (amount > 0):
            raise ContractError("requires amount > 0")
        if amount > self.balance:
            return ("err", "insufficient funds")
        self.balance -= amount
        return ("ok", self.balance)


n = int(os.environ.get("N", "200"))

account = Account("Ada", 1000)
seed = 7
applied = 0
rejected = 0
contract_failures = 0

for _ in range(0, n):
    seed = (seed * 31337 + 123) % 1000003
    amount = 0 if seed % 10 == 0 else (seed % 300) + 1
    tx = ("deposit", amount) if seed % 2 == 0 else ("withdraw", amount)
    try:
        kind, a = tx
        result = account.deposit(a) if kind == "deposit" else account.withdraw(a)
        if result[0] == "ok":
            applied += 1
        else:
            rejected += 1
    except ContractError:
        rejected += 1
        contract_failures += 1

print(
    f"balance={account.balance} applied={applied} rejected={rejected} "
    f"contract_failures={contract_failures}"
)
