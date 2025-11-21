#python
from datetime import datetime

def get_share_price(symbol: str) -> float:
    """
    Retrieves the current share price for the given stock symbol.
    This is a test implementation returning fixed prices for supported symbols (AAPL, TSLA, GOOGL).
    Raises ValueError if the symbol is unsupported.
    """
    prices = {
        "AAPL": 150.00,
        "TSLA": 700.00,
        "GOOGL": 2500.00
    }
    if symbol not in prices:
        raise ValueError(f"Unsupported symbol: {symbol}")
    return prices[symbol]

class Account:
    """
    Represents a user's trading account in the simulation platform.
    Manages cash balance, share holdings, transaction history, and all operations with validations.
    """
    
    def __init__(self, initial_balance: float = 0.0) -> None:
        """
        Initializes a new account with optional starting balance (automatically treated as an initial deposit).
        """
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative")
        self._balance = initial_balance
        self._total_deposited = initial_balance
        self._holdings = {}
        self._transactions = []
        if initial_balance > 0:
            self._append_transaction("deposit", None, None, initial_balance, None)
    
    def _append_transaction(self, txn_type: str, symbol: str | None, quantity: float | None, amount: float, price: float | None) -> None:
        """
        Internal method to append a transaction to the history.
        """
        txn = {
            "type": txn_type,
            "symbol": symbol,
            "quantity": quantity,
            "amount": amount,
            "price": price,
            "timestamp": datetime.now()
        }
        self._transactions.append(txn)
    
    def deposit(self, amount: float) -> bool:
        """
        Deposits funds into the account, updating balance and total deposited.
        """
        if amount <= 0:
            return False
        self._balance += amount
        self._total_deposited += amount
        self._append_transaction("deposit", None, None, amount, None)
        return True
    
    def withdraw(self, amount: float) -> bool:
        """
        Withdraws funds if sufficient balance exists.
        """
        if amount <= 0 or self._balance < amount:
            return False
        self._balance -= amount
        self._append_transaction("withdraw", None, None, -amount, None)
        return True
    
    def buy(self, symbol: str, quantity: float) -> bool:
        """
        Buys shares if sufficient cash.
        """
        if quantity <= 0:
            return False
        try:
            price = get_share_price(symbol)
        except ValueError:
            return False
        cost = quantity * price
        if self._balance < cost:
            return False
        self._balance -= cost
        self._holdings[symbol] = self._holdings.get(symbol, 0.0) + quantity
        self._append_transaction("buy", symbol, quantity, -cost, price)
        return True
    
    def sell(self, symbol: str, quantity: float) -> bool:
        """
        Sells shares if sufficient holdings.
        """
        if quantity <= 0:
            return False
        if symbol not in self._holdings or self._holdings[symbol] < quantity:
            return False
        try:
            price = get_share_price(symbol)
        except ValueError:
            return False
        proceeds = quantity * price
        self._balance += proceeds
        self._holdings[symbol] -= quantity
        if self._holdings[symbol] == 0:
            del self._holdings[symbol]
        self._append_transaction("sell", symbol, -quantity, proceeds, price)
        return True
    
    def get_holdings(self) -> dict[str, float]:
        """
        Reports current share holdings (symbol to quantity).
        """
        return self._holdings.copy()
    
    def get_total_value(self) -> float:
        """
        Calculates current total portfolio value: cash balance + value of all holdings at current prices.
        """
        portfolio_value = 0.0
        for symbol, qty in self._holdings.items():
            try:
                price = get_share_price(symbol)
                portfolio_value += qty * price
            except ValueError:
                raise ValueError(f"Cannot fetch price for symbol: {symbol}")
        return self._balance + portfolio_value
    
    def get_profit_loss(self) -> float:
        """
        Calculates profit/loss: total value - total deposited.
        """
        return self.get_total_value() - self._total_deposited
    
    def get_transactions(self) -> list[dict]:
        """
        Reports the full transaction history.
        """
        return [tx.copy() for tx in self._transactions]
