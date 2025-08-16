Objective:
    Vending Machine

    Write a vending machine in Python with these features:

    It should sell still and fizzy water in 2 to 3 proportions
    The still should cost 30, the fizzy 35 money
    For buying a bottle It should accept 1, 2, 5 and 10 money coins
    It should give change
    It should track inventory
    We will run it in Python version 3.7 to 3.9.
    Please write a testing module.
    Please store solution online in a repository.

Used Python version:
    Due to limited resources abroad I was only able to test it using python 3.9

Part 1: Core Vending Machine Implementation (vending_machine.py)

Implementing a vending machine logic within a single class named VendingMachine. Currently it is a minimum viable product
(MVP). In the coming sprints, several more classes can be added;
        Coin/Money handling, KeyPad for handling user input, Product for more product types/differentiation.

1. Class Structure and Initialization (VendingMachine)

    __init__(self, products, coin_inventory):

        The constructor to accept two arguments:

            products: A dictionary representing the items for sale.

            coin_inventory: A dictionary representing the machine's initial cash float for making change.

        Initializing the following instance attributes:

            self.products: Stores the product data.

            self.coin_inventory: Stores the machine's available coins for change.

            self.current_balance: The amount of money inserted by the user for the current transaction. Initialize to 0.

2. Product and Coin Configuration

    Products: The machine sells two types of water: "Still Water" and "Fizzy Water".
    It's full capacity is set (VENDING_MACHINE_CAPACITY) to 101.

        "Still Water"  ( option 1) costs 30 money.

        "Fizzy Water" ( option 2) costs 35 money.

    Inventory: The initial inventory is calculated using the full capacity to have a 2:3 proportion of Still to Fizzy water.

        Example initial state: {'Still Water': 40, 'Fizzy Water': 60}.

    Accepted Coins: The machine must only accept coins of these denominations: 1, 2, 5, 10.

    Machine's Coin Float: The machine needs its own reserve of coins to provide change.

        Example initial state: {10: 10, 5: 20, 2: 25, 1: 50} (10x 10-money coins, 20x 5-money coins, etc.).

3. Core Functionality (Class Methods)

    display_products(self):

        Prints a user-friendly list of available products, their prices, and current stock.

        Example output: Still Water (Price: 30) - Stock: 20

    insert_coin(self, coin):

        Accepts an integer coin as input.

        If the coin is one of the valid denominations (1, 2, 5, 10), add it to self.current_balance and return True.

        If the coin is invalid, print an error message (e.g., "Invalid coin. Please use 1, 2, 5, or 10.") and return False.

    select_product(self, product_name):

        This is the main transaction logic method. It takes the name of the product the user wants to buy.

        Validation Checks:

            Check if product_name exists in self.products. If not, print an error and end the transaction attempt.

            Check if the selected product is in stock (self.products[product_name]['stock'] > 0). If not, print "Out of stock." and refund the self.current_balance.

            Check if self.current_balance is sufficient to buy the product. If not, print how much more money is needed.

        Transaction Logic:

            If all checks pass, calculate the required change (change_due = self.current_balance - price).

            Call a helper method self._calculate_change(change_due) to determine if exact change can be given.

            If change can be made:

                Dispense the product (print a message like "Dispensing Still Water...").

                Decrement the product's stock by 1.

                Add the user's inserted coins to the machine's self.coin_inventory.

                Dispense the change (print the coins being returned).

                Reset self.current_balance to 0.

                Return the dispensed change as a dictionary.

            If exact change cannot be made:

                Print a message like "Sorry, I cannot provide the exact change."

                Do not dispense the product or update inventory.

                Refund the user's self.current_balance in full.

                Reset self.current_balance to 0.

                Return None.

    _calculate_change(self, amount) (Private Helper Method):

        This method implements a greedy algorithm to calculate change.

        It should take an integer amount and try to make change using the available coins in self.coin_inventory, starting from the largest denomination (10) down to the smallest (1).

        Return Value:

            If successful, it should return a dictionary representing the coins for change (e.g., {10: 1, 5: 0, 2: 2, 1: 1} for a change of 15).

            If it's impossible to make the exact change with the available float, it should return None.

        Important: This method should only calculate the change; it should not modify self.coin_inventory. The modification happens in select_product after a successful calculation.

    refund(self):

        Returns the self.current_balance to the user if they cancel the transaction.

        Prints a message indicating the refund amount.

        Resets self.current_balance to 0.

    get_user_choice():
        Returns user choice as str as used in the code. Accepts both lower and upper case inputs

    validate_user_choice()
        Returns False if the user choice is not one of the given options, otherwise returns True.


4. Main Execution Loop

    Create a main() function or a main execution block (if __name__ == "__main__":).

    This block should:

        Define the initial product and coin inventories.

        Instantiate the VendingMachine.

        Create a loop that simulates user interaction:

            Display products.

            Prompt the user to select an item or insert a coin.

            Get and validate user input ( get_user_choice, validate_user_choice ).

            Handle user input to call the appropriate methods ( insert_coin, select_product, refund, or exit ).

Part 2: Testing Module (test_vending_machine.py)

Create a separate testing module named test_vending_machine.py using Python's built-in unittest framework.

1. Setup

    Import the unittest module and the VendingMachine class.

    Use the setUp method to create a fresh VendingMachine instance before each test case runs. This ensures tests are isolated from each other.

2. Test Cases

Write test methods (starting with test_) to cover the following scenarios:
    test_validate_user_choice:

        Simulate inserting user choice for both valid and invalid inputs.

        Assert that validate_user_choice correctly identifies valid and invalid choices and returns the correct boolean.

    test_get_user_choice:

        Simulate inserting user choices for different letter cases and with spaces.

        Assert that the function correctly processed the mocked inputs

    test_successful_purchase_with_change:

        Simulate inserting more than enough money (e.g., insert 50 for a 35-cost item).

        Assert that the change is correct (15).

        Assert that the product's inventory has decreased by 1.

        Assert that the machine's coin inventory has been updated correctly.

    test_purchase_with_exact_money:

        Insert the exact amount for a product.

        Assert that the change is 0.

        Assert that the inventory is updated.

    test_purchase_insufficient_funds:

        Insert less money than the product's price.

        Attempt to select the product.

        Assert that the transaction fails and the inventory remains unchanged.

    test_purchase_out_of_stock_item:

        Manually set the stock of an item to 0.

        Attempt to purchase it.

        Assert that the transaction fails and the user's money is refunded.

    test_invalid_coin_insertion:

        Attempt to insert an invalid coin (e.g., 7).

        Assert that the machine's balance does not change.

    test_cannot_make_change:

        Set up the machine's coin float so it cannot make specific change (i.e. give it only 10-money coins) .

        Simulate buying a 35-money item by inserting two 20s (if they were valid) or four 10s (a total of 40). The required change is 5.

        Assert that the transaction fails, the product inventory is unchanged, and the user's original 40 money is refunded.

    test_refund_process:

        Insert some coins.

        Call the refund method.

        Assert that the current balance is reset to 0.



