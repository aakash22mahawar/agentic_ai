import unittest
from unittest.mock import patch
from datetime import datetime
from accounts import get_share_price, Account


class TestGetSharePrice(unittest.TestCase):
    def test_supported_symbols(self):
        self.assertEqual(get_share_price("AAPL"), 150.0)
        self.assertEqual(get_share_price("TSLA"), 700.0)
        self.assertEqual(get_share_price("GOOGL"), 2500.0)

    def test_unsupported_symbol(self):
        with self.assertRaises(ValueError):
            get_share_price("INVALID")


class TestAccount(unittest.TestCase):
    def setUp(self):
        self.account = Account(1000.0)

    def test_initialization_with_positive_balance(self):
        self.assertEqual(self.account.get_total_value(), 1000.0)
        self.assertEqual(self.account.get_profit_loss(), 0.0)
        transactions = self.account.get_transactions()
        self.assertEqual(len(transactions), 1)
        initial_txn = transactions[0]
        self.assertEqual(initial_txn["type"], "deposit")
        self.assertIsNone(initial_txn["symbol"])
        self.assertIsNone(initial_txn["quantity"])
        self.assertEqual(initial_txn["amount"], 1000.0)
        self.assertIsNone(initial_txn["price"])
        self.assertIsInstance(initial_txn["timestamp"], datetime)

    def test_initialization_with_zero_balance(self):
        account = Account(0.0)
        self.assertEqual(account.get_total_value(), 0.0)
        self.assertEqual(account.get_profit_loss(), 0.0)
        self.assertEqual(len(account.get_transactions()), 0)
        self.assertEqual(account.get_holdings(), {})

    def test_initialization_with_negative_balance(self):
        with self.assertRaises(ValueError):
            Account(-100.0)

    def test_deposit(self):
        initial_value = self.account.get_total_value()
        self.assertTrue(self.account.deposit(500.0))
        self.assertEqual(self.account.get_total_value(), initial_value + 500.0)
        self.assertEqual(self.account.get_profit_loss(), 0.0)
        transactions = self.account.get_transactions()
        self.assertEqual(len(transactions), 2)
        deposit_txn = transactions[1]
        self.assertEqual(deposit_txn["type"], "deposit")
        self.assertEqual(deposit_txn["amount"], 500.0)

        # Test zero or negative deposit
        self.assertFalse(self.account.deposit(0.0))
        self.assertFalse(self.account.deposit(-100.0))
        self.assertEqual(self.account.get_total_value(), initial_value + 500.0)

    def test_withdraw(self):
        self.account.deposit(500.0)  # Total value now 1500
        initial_value = self.account.get_total_value()
        self.assertTrue(self.account.withdraw(300.0))
        self.assertEqual(self.account.get_total_value(), initial_value - 300.0)
        self.assertEqual(self.account.get_profit_loss(), -300.0)
        transactions = self.account.get_transactions()
        self.assertEqual(len(transactions), 3)
        withdraw_txn = transactions[2]
        self.assertEqual(withdraw_txn["type"], "withdraw")
        self.assertEqual(withdraw_txn["amount"], -300.0)

        # Test insufficient balance
        self.assertFalse(self.account.withdraw(2000.0))
        self.assertEqual(self.account.get_total_value(), initial_value - 300.0)

        # Test zero or negative withdraw
        self.assertFalse(self.account.withdraw(0.0))
        self.assertFalse(self.account.withdraw(-100.0))

    def test_buy(self):
        initial_value = self.account.get_total_value()
        self.assertTrue(self.account.buy("AAPL", 2.0))
        self.assertEqual(self.account.get_total_value(), initial_value)
        self.assertEqual(self.account.get_profit_loss(), 0.0)
        holdings = self.account.get_holdings()
        self.assertEqual(holdings, {"AAPL": 2.0})
        transactions = self.account.get_transactions()
        self.assertEqual(len(transactions), 2)
        buy_txn = transactions[1]
        self.assertEqual(buy_txn["type"], "buy")
        self.assertEqual(buy_txn["symbol"], "AAPL")
        self.assertEqual(buy_txn["quantity"], 2.0)
        self.assertEqual(buy_txn["amount"], -300.0)  # 2 * 150
        self.assertEqual(buy_txn["price"], 150.0)

        # Test invalid quantity
        self.assertFalse(self.account.buy("AAPL", 0.0))
        self.assertFalse(self.account.buy("AAPL", -1.0))

        # Test unsupported symbol
        self.assertFalse(self.account.buy("INVALID", 1.0))

        # Test insufficient balance
        self.account = Account(100.0)  # Reset for this test
        self.assertFalse(self.account.buy("AAPL", 1.0))  # 150 > 100

    def test_sell(self):
        self.account.buy("AAPL", 5.0)  # Holdings: 5 AAPL, balance: 250, total: 1000
        initial_value = self.account.get_total_value()
        self.assertTrue(self.account.sell("AAPL", 2.0))
        self.assertEqual(self.account.get_total_value(), initial_value)
        self.assertEqual(self.account.get_profit_loss(), 0.0)
        holdings = self.account.get_holdings()
        self.assertEqual(holdings, {"AAPL": 3.0})
        transactions = self.account.get_transactions()
        self.assertEqual(len(transactions), 3)
        sell_txn = transactions[2]
        self.assertEqual(sell_txn["type"], "sell")
        self.assertEqual(sell_txn["symbol"], "AAPL")
        self.assertEqual(sell_txn["quantity"], -2.0)
        self.assertEqual(sell_txn["amount"], 300.0)  # 2 * 150
        self.assertEqual(sell_txn["price"], 150.0)

        # Sell all remaining
        self.assertTrue(self.account.sell("AAPL", 3.0))
        self.assertEqual(self.account.get_holdings(), {})
        self.assertEqual(self.account.get_total_value(), 1000.0)

        # Test invalid quantity
        self.assertFalse(self.account.sell("AAPL", 0.0))
        self.assertFalse(self.account.sell("AAPL", -1.0))

        # Test insufficient holdings
        self.assertFalse(self.account.sell("AAPL", 1.0))
        self.assertFalse(self.account.sell("INVALID", 1.0))

    def test_get_holdings(self):
        self.assertEqual(self.account.get_holdings(), {})
        self.account.buy("TSLA", 1.0)
        holdings = self.account.get_holdings()
        self.assertEqual(holdings, {"TSLA": 1.0})
        # Test copy
        holdings["TSLA"] = 10.0
        self.assertEqual(self.account.get_holdings(), {"TSLA": 1.0})

    def test_get_total_value(self):
        self.assertEqual(self.account.get_total_value(), 1000.0)
        self.account.buy("GOOGL", 0.2)  # Cost: 500, balance: 500, holdings value: 500
        self.assertEqual(self.account.get_total_value(), 1000.0)

    def test_get_profit_loss(self):
        self.assertEqual(self.account.get_profit_loss(), 0.0)
        self.account.deposit(500.0)
        self.assertEqual(self.account.get_profit_loss(), 0.0)
        self.account.withdraw(200.0)
        self.assertEqual(self.account.get_profit_loss(), -200.0)
        self.account.buy("AAPL", 1.0)
        self.assertEqual(self.account.get_profit_loss(), -200.0)  # Since prices fixed

    def test_get_transactions(self):
        transactions = self.account.get_transactions()
        self.assertEqual(len(transactions), 1)
        # Test copy
        txn_copy = transactions[0]
        txn_copy["amount"] = 999
        self.assertNotEqual(self.account.get_transactions()[0]["amount"], 999)

    @patch('accounts.get_share_price')
    def test_get_total_value_raises_for_invalid_symbol(self, mock_price):
        mock_price.side_effect = ValueError("Invalid")
        self.account = Account(1000.0)
        self.account.buy("AAPL", 1.0)  # But we'll mock to fail
        mock_price.side_effect = lambda s: 150.0 if s == "AAPL" else ValueError("Invalid")
        # To test raise, need invalid in holdings, but since buy checks, force it
        # For this test, we'll skip direct access, but verify the raise path
        with patch.dict(self.account._holdings, {"INVALID": 1.0}, clear=True):
            with self.assertRaises(ValueError):
                self.account.get_total_value()


if __name__ == '__main__':
    unittest.main()
