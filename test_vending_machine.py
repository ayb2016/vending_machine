import unittest
from io import StringIO
from unittest.mock import patch

from vending_machine import VendingMachine, get_user_choice, validate_user_choice


class TestVendingMachine(unittest.TestCase):

    def setUp(self):
        """Set up a fresh VendingMachine instance for each test."""

        products = {
            "Still Water": {"price": 30, "stock": 10},
            "Fizzy Water": {"price": 35, "stock": 5},
        }
        coin_inventory = {10: 10, 5: 10, 2: 10, 1: 10}
        # Use .copy() to ensure test isolation
        self.vm = VendingMachine(products.copy(), coin_inventory.copy())

    def test_validate_user_choice(self):
        """
        Tests the validate_user_choice function for both valid and invalid inputs.
        """
        valid_inputs = ['c', 's', 'r', 'q']
        invalid_inputs = ['a', 'x', '1', '']

        # # Test all valid inputs
        for choice in valid_inputs:
            # patch('sys.stdout') captures anything printed to the console
            with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                result = validate_user_choice(choice)
                self.assertTrue(result, f"Expected '{choice}' to be a valid choice.")

        # Test all invalid inputs
        for choice in invalid_inputs:
            with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                result = validate_user_choice(choice)

                self.assertFalse(result, f"Expected '{choice}' to be an invalid choice.")
                self.assertIn("Invalid option.", mock_stdout.getvalue())

    @patch('builtins.input', return_value=' c ')
    def test_get_user_choice(self, mock_input):
        """
        Tests that get_user_choice correctly formats user input.
        It should convert to lowercase and strip whitespace.
        """
        # The @patch decorator intercepts the call to input() and makes it
        # return ' c ' instead of waiting for a user.

        result = get_user_choice()

        # Assert that the function correctly processed the mocked input
        self.assertEqual(result, 'c')

        # You can also test other variations
        mock_input.return_value = '  Q'
        self.assertEqual(get_user_choice(), 'q')

        mock_input.return_value = 'S  '
        self.assertEqual(get_user_choice(), 's')

    def test_successful_purchase_with_change(self):
        """Test buying an item with more than enough money."""
        self.vm.insert_coin(10)
        self.vm.insert_coin(10)
        self.vm.insert_coin(10)
        self.vm.insert_coin(10)  # Total: 40

        initial_stock = self.vm.products["Fizzy Water"]["stock"]
        initial_10s = self.vm.coin_inventory[10]
        initial_5s = self.vm.coin_inventory[5]

        change = self.vm.select_product("Fizzy Water")  # Price: 35

        self.assertIsNotNone(change)
        self.assertEqual(sum(k * v for k, v in change.items()), 5)
        self.assertEqual(change, {5: 1})
        self.assertEqual(self.vm.products["Fizzy Water"]["stock"], initial_stock - 1)
        self.assertEqual(self.vm.current_balance, 0)
        # Machine gains four 10s, loses one 5
        self.assertEqual(self.vm.coin_inventory[10], initial_10s + 4)
        self.assertEqual(self.vm.coin_inventory[5], initial_5s - 1)

    def test_purchase_with_exact_money(self):
        """Test buying an item with the exact amount."""
        self.vm.insert_coin(10)
        self.vm.insert_coin(10)
        self.vm.insert_coin(10)  # Total: 30

        initial_stock = self.vm.products["Still Water"]["stock"]
        change = self.vm.select_product("Still Water")  # Price: 30

        self.assertEqual(change, {})  # No change given
        self.assertEqual(self.vm.products["Still Water"]["stock"], initial_stock - 1)
        self.assertEqual(self.vm.current_balance, 0)

    def test_purchase_insufficient_funds(self):
        """Test attempting a purchase with not enough money."""
        self.vm.insert_coin(10)  # Total: 10
        initial_stock = self.vm.products["Still Water"]["stock"]

        result = self.vm.select_product("Still Water")  # Price: 30

        self.assertIsNone(result)
        self.assertEqual(self.vm.products["Still Water"]["stock"], initial_stock)
        self.assertEqual(self.vm.current_balance, 10)  # Balance is not refunded

    def test_purchase_out_of_stock_item(self):
        """Test attempting to buy an item that is out of stock."""
        self.vm.products["Still Water"]["stock"] = 0
        self.vm.insert_coin(10)
        self.vm.insert_coin(10)
        self.vm.insert_coin(10)  # Total: 30

        result = self.vm.select_product("Still Water")

        self.assertIsNone(result)
        self.assertEqual(self.vm.current_balance, 0)  # Money should be refunded

    def test_invalid_coin_insertion(self):
        """Test inserting a coin with an invalid denomination."""
        result = self.vm.insert_coin(7)
        self.assertFalse(result)
        self.assertEqual(self.vm.current_balance, 0)

    def test_cannot_make_change(self):
        """Test a scenario where the machine cannot provide exact change."""
        # Machine only has 10-value coins
        self.vm.coin_inventory = {10: 5, 5: 0, 2: 0, 1: 0}
        self.vm.insert_coin(10)
        self.vm.insert_coin(10)
        self.vm.insert_coin(10)
        self.vm.insert_coin(10)  # Total: 40

        initial_stock = self.vm.products["Fizzy Water"]["stock"]
        initial_inventory = self.vm.coin_inventory.copy()

        # Try to buy item for 35, requiring 5 in change
        result = self.vm.select_product("Fizzy Water")

        self.assertIsNone(result)
        self.assertEqual(self.vm.products["Fizzy Water"]["stock"], initial_stock)
        self.assertEqual(self.vm.current_balance, 0)  # Full refund
        self.assertEqual(self.vm.coin_inventory, initial_inventory)  # Inventory unchanged

    def test_refund_process(self):
        """Test the manual refund process."""
        self.vm.insert_coin(10)
        self.vm.insert_coin(5)
        self.assertEqual(self.vm.current_balance, 15)

        refunded_amount = self.vm.refund()

        self.assertEqual(refunded_amount, 15)
        self.assertEqual(self.vm.current_balance, 0)
        # _session_coins should also be cleared
        self.assertEqual(self.vm._session_coins, {})

if __name__ == '__main__':
    unittest.main(argv=['first-arg-is-ignored'], exit=False)