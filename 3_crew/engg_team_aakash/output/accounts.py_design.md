### Design Document for `accounts.py`

This document outlines the complete structure and implementation details for the `accounts.py` module. The module is designed to be entirely self-contained, with no external dependencies beyond Python's standard library (e.g., `datetime` for timestamps). It includes a test implementation of `get_share_price` with fixed prices for AAPL ($150.00), TSLA ($700.00), and GOOGL ($2500.00). For other symbols, it raises a `ValueError` to simulate unavailable data.

The module defines:
- A standalone function `get_share_price` for retrieving share prices.
- A single class `Account` that manages all account operations, holdings, transactions, and validations.

The class enforces all business rules:
- Deposits and withdrawals update the cash balance; withdrawals fail if they would result in a negative balance.
- Buys and sells require a symbol and quantity; buys fail if insufficient cash (based on current price), sells fail if insufficient holdings.
- Portfolio value is cash + sum(holdings value at current prices).
- Profit/loss is calculated as (cash + portfolio value) - total deposited (cumulative deposits track "initial investment" basis).
- All operations (deposit, withdraw, buy, sell) append to a transaction history.
- Reports are read-only methods that return current state without side effects.

The module can be tested directly (e.g., via `unittest` or interactive shell) or integrated with a simple UI (e.g., by instantiating `Account` and calling methods). All monetary values use `float` for simplicity; in production, consider `decimal.Decimal` for precision.

#### Module-Level Function

**`get_share_price(symbol: str) -> float`**

- **Description**: Retrieves the current share price for the given stock symbol. This is a test implementation returning fixed prices for supported symbols (AAPL, TSLA, GOOGL). It simulates an external price feed. Raises `ValueError` if the symbol is unsupported.
- **Parameters**:
  - `symbol` (str): The stock ticker symbol (e.g., "AAPL").
- **Returns**: `float` - The current price per share.
- **Raises**:
  - `ValueError`: If the symbol is not one of the supported test symbols.
- **Implementation Notes**:
  - Uses a hardcoded dictionary for prices: `{"AAPL": 150.00, "TSLA": 700.00, "GOOGL": 2500.00}`.
  - Example usage: `price = get_share_price("AAPL")  # Returns 150.00`
  - This function is global and can be imported/used independently if needed.

#### Class: `Account`

**`class Account`**

- **Description**: Represents a user's trading account in the simulation platform. Manages cash balance, share holdings, transaction history, and all operations with validations. Total deposited tracks the cumulative deposits for profit/loss calculations (treating it as the "initial deposit" basis). Holdings are stored as quantities (floats for fractional shares). Transactions are stored as a list of dictionaries for easy reporting.
- **Attributes** (private, for internal use):
  - `_balance: float` - Current cash balance (starts at 0.0).
  - `_total_deposited: float` - Cumulative total of all deposits (starts at 0.0; used for profit/loss).
  - `_holdings: dict[str, float]` - Symbol to quantity owned (e.g., `{"AAPL": 10.5}`).
  - `_transactions: list[dict]` - History of all actions. Each dict has keys: `type` (str: "deposit", "withdraw", "buy", "sell"), `symbol` (str or None for deposit/withdraw), `quantity` (float or None for deposit/withdraw), `amount` (float: cash impact, positive for inflow), `price` (float or None for deposit/withdraw), `timestamp` (datetime.datetime).
- **Instantiation**: `account = Account(initial_balance: float = 0.0)` - Optional initial balance (treated as an initial deposit).

##### `__init__(self, initial_balance: float = 0.0) -> None`

- **Description**: Initializes a new account with optional starting balance (automatically treated as an initial deposit and recorded as a transaction).
- **Parameters**:
  - `initial_balance` (float): Starting cash (default 0.0). Must be >= 0.
- **Returns**: None.
- **Behavior**:
  - Sets `_balance = initial_balance`.
  - Sets `_total_deposited = initial_balance`.
  - Initializes `_holdings = {}`.
  - Initializes `_transactions = []`.
  - If `initial_balance > 0`, appends a "deposit" transaction.
- **Raises**: `ValueError` if `initial_balance < 0`.

##### `deposit(self, amount: float) -> bool`

- **Description**: Deposits funds into the account, updating balance and total deposited. Records as a transaction. Always succeeds if `amount > 0`.
- **Parameters**:
  - `amount` (float): Amount to deposit (> 0).
- **Returns**: `bool` - True if successful, False otherwise (e.g., amount <= 0).
- **Behavior**:
  - If `amount <= 0`, return False.
  - Else: `_balance += amount`, `_total_deposited += amount`.
  - Append transaction: `{"type": "deposit", "symbol": None, "quantity": None, "amount": amount, "price": None, "timestamp": datetime.datetime.now()}`.
- **Example**: `success = account.deposit(1000.0)  # True, balance=1000.0`

##### `withdraw(self, amount: float) -> bool`

- **Description**: Withdraws funds if sufficient balance exists. Records as a transaction. Prevents negative balance.
- **Parameters**:
  - `amount` (float): Amount to withdraw (> 0).
- **Returns**: `bool` - True if successful, False otherwise (insufficient funds or amount <= 0).
- **Behavior**:
  - If `amount <= 0` or `_balance < amount`, return False.
  - Else: `_balance -= amount`.
  - Append transaction: `{"type": "withdraw", "symbol": None, "quantity": None, "amount": -amount, "price": None, "timestamp": datetime.datetime.now()}`.
- **Example**: `success = account.withdraw(500.0)  # True if balance >=500`

##### `buy(self, symbol: str, quantity: float) -> bool`

- **Description**: Buys shares if sufficient cash. Deducts cost from balance, adds to holdings. Records as a transaction with price at time of buy. Prevents buying if unaffordable or quantity <= 0.
- **Parameters**:
  - `symbol` (str): Stock symbol.
  - `quantity` (float): Number of shares (> 0).
- **Returns**: `bool` - True if successful, False otherwise (e.g., insufficient funds, invalid quantity/symbol).
- **Behavior**:
  - If `quantity <= 0`, return False.
  - Try: `price = get_share_price(symbol)`.
  - If fails (ValueError), return False.
  - `cost = quantity * price`.
  - If `_balance < cost`, return False.
  - Else: `_balance -= cost`, `_holdings[symbol] = _holdings.get(symbol, 0.0) + quantity`.
  - Append transaction: `{"type": "buy", "symbol": symbol, "quantity": quantity, "amount": -cost, "price": price, "timestamp": datetime.datetime.now()}`.
- **Example**: `success = account.buy("AAPL", 5.0)  # True if balance >= 750.0 (5*150)`

##### `sell(self, symbol: str, quantity: float) -> bool`

- **Description**: Sells shares if sufficient holdings. Adds proceeds to balance, subtracts from holdings. Records as a transaction with current price. Prevents selling more than owned or quantity <= 0.
- **Parameters**:
  - `symbol` (str): Stock symbol.
  - `quantity` (float): Number of shares (> 0).
- **Returns**: `bool` - True if successful, False otherwise (e.g., insufficient holdings, invalid quantity/symbol).
- **Behavior**:
  - If `quantity <= 0`, return False.
  - If `symbol not in _holdings` or `_holdings[symbol] < quantity`, return False.
  - Try: `price = get_share_price(symbol)`.
  - If fails (ValueError), return False.
  - `proceeds = quantity * price`.
  - `_balance += proceeds`, `_holdings[symbol] -= quantity`.
  - If `_holdings[symbol] == 0`, delete the key.
  - Append transaction: `{"type": "sell", "symbol": symbol, "quantity": -quantity, "amount": proceeds, "price": price, "timestamp": datetime.datetime.now()}`.
- **Example**: `success = account.sell("AAPL", 2.0)  # True if holdings["AAPL"] >=2`

##### `get_holdings(self) -> dict[str, float]`

- **Description**: Reports current share holdings (symbol to quantity). Read-only.
- **Parameters**: None.
- **Returns**: `dict[str, float]` - Copy of holdings (empty if none).
- **Behavior**: Returns `_holdings.copy()` to avoid mutation.
- **Example**: `holdings = account.get_holdings()  # {"AAPL": 10.0}`

##### `get_total_value(self) -> float`

- **Description**: Calculates current total portfolio value: cash balance + value of all holdings at current prices.
- **Parameters**: None.
- **Returns**: `float` - Total value.
- **Behavior**:
  - `portfolio_value = 0.0`.
  - For each `symbol, qty` in `_holdings`: `portfolio_value += qty * get_share_price(symbol)`.
  - Return `_balance + portfolio_value`.
- **Raises**: `ValueError` if any symbol price fetch fails (e.g., unsupported symbol in holdings).
- **Example**: `value = account.get_total_value()  # e.g., 1000.0 + (10*150) = 2500.0`

##### `get_profit_loss(self) -> float`

- **Description**: Calculates profit/loss: total value - total deposited.
- **Parameters**: None.
- **Returns**: `float` - Profit (positive) or loss (negative).
- **Behavior**: `return self.get_total_value() - _total_deposited`.
- **Example**: `pl = account.get_profit_loss()  # e.g., 2500.0 - 1000.0 = 1500.0`

##### `get_transactions(self) -> list[dict]`

- **Description**: Reports the full transaction history. Read-only.
- **Parameters**: None.
- **Returns**: `list[dict]` - Copy of all transactions, sorted by timestamp (oldest first).
- **Behavior**: Returns `[tx.copy() for tx in _transactions]` to avoid mutation. Transactions are already appended in chronological order.
- **Example**: `txns = account.get_transactions()  # List of dicts, e.g., [{"type": "deposit", ...}]`

#### Additional Module Notes

- **Imports**: Only `from datetime import datetime` (standard library).
- **Error Handling**: Methods return `bool` for success/failure on operations; use `ValueError` for invalid states (e.g., negative init balance, bad symbols). No exceptions on reports unless price fetch fails.
- **Testing Readiness**: 
  - Example test script at module bottom (if desired): Create `Account`, deposit, buy/sell, assert values.
  - Edge cases: Zero quantity, unsupported symbols, partial sells, multiple symbols.
- **Extensibility**: Holdings allow fractional shares. Transactions include timestamps for auditing. Prices are "current" at operation time (for buys/sells) but reports use live `get_share_price`.
- **Assumptions**: No fees/taxes. Symbols are uppercase. No multi-threading (prices are static in test). Total deposited only increases with deposits (withdraws don't reduce it, as it's the investment basis).

This design ensures the module is complete, testable, and adheres to all requirements. The engineer can implement directly from this outline.