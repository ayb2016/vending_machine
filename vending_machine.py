import sys
from typing import Dict, Optional, Set

# Type aliases for clarity
CoinInventory = Dict[int, int]
ProductInfo = Dict[str, int]
Products = Dict[str, ProductInfo]

VENDING_MACHINE_CAPACITY: int = 101
VALID_CHOICES: Set[str] = {'c', 's', 'r', 'q'}
ACCEPTED_COINS: Set[int] = {1, 2, 5, 10}
STILL_WATER_PRICE: int = 30
FIZZY_WATER_PRICE: int = 35
INITIAL_COIN_INVENTORY: CoinInventory = {
    10: 10,
    5: 20,
    2: 25,
    1: 50
}


class VendingMachine:
    """
    A class to simulate a command-line vending machine.
    Manages products, coin inventory, and user transactions.
    """

    def __init__(self, products: Products, coin_inventory: CoinInventory):
        """
        Initializes the VendingMachine.

        Args:
            products: A dictionary of products with their price and stock.
            coin_inventory: A dictionary of available coins for making change.
        """
        self.products: Products = products
        self.coin_inventory: CoinInventory = coin_inventory
        self.accepted_coins = ACCEPTED_COINS
        self.current_balance: int = 0
        # Tracks coins inserted in the current session before a purchase
        self._session_coins: CoinInventory = {}

    def display_products(self) -> None:
        """Prints a list of available products, their prices, and stock."""
        print("\n--- Available Products ---")
        for name, details in self.products.items():
            stock_status = f"Stock: {details['stock']}" if details['stock'] > 0 else "OUT OF STOCK"
            print(f"{name} (Price: {details['price']}) - {stock_status}")
        print("--------------------------")

    def insert_coin(self, coin: int) -> bool:
        """
        Accepts a coin, validates it, and adds it to the current balance.

        Args:
            coin: The denomination of the inserted coin.

        Returns:
            True if the coin is valid and accepted, False otherwise.
        """
        if coin in self.accepted_coins:
            self.current_balance += coin
            self._session_coins[coin] = self._session_coins.get(coin, 0) + 1
            print(f"Accepted {coin}. Current balance: {self.current_balance}")
            return True
        else:
            print(f"Invalid coin: {coin}. Please use {', '.join(map(str, sorted(self.accepted_coins)))}.")
            return False

    def _calculate_change(self, amount: int) -> Optional[CoinInventory]:
        """
        Calculates the change using a greedy algorithm.

        This method does not modify the machine's state.

        Args:
            amount: The total amount of change to be calculated.

        Returns:
            A dictionary representing the coins for change if successful,
            otherwise None.
        """
        if amount == 0:
            return {}

        change_to_give: CoinInventory = {}
        remaining_amount = amount
        # Iterate from largest to smallest coin denomination and use as many as possible
        for coin in sorted(self.coin_inventory.keys(), reverse=True):
            if remaining_amount == 0:
                break

            available_coins = self.coin_inventory.get(coin, 0)
            if available_coins > 0:
                coins_needed = remaining_amount // coin
                coins_to_use = min(coins_needed, available_coins)
                if coins_to_use > 0:
                    change_to_give[coin] = coins_to_use
                    remaining_amount -= coins_to_use * coin

        if remaining_amount == 0:
            return change_to_give
        else:
            # Could not make exact change
            return None

    def select_product(self, product_name: str) -> Optional[CoinInventory]:
        """
        Handles the full logic of selecting and purchasing a product.

        Args:
            product_name: The name of the product to purchase.

        Returns:
            A dictionary of change coins if the purchase is successful,
            otherwise None.
        """
        # 1. Validate product existence
        if product_name not in self.products:
            print(f"Error: Product '{product_name}' not found.")
            return None

        product = self.products[product_name]
        price = product['price']

        # 2. Validate stock
        if product['stock'] <= 0:
            print(f"Sorry, '{product_name}' is out of stock.")
            self.refund()
            return None

        # 3. Validate funds
        if self.current_balance < price:
            needed = price - self.current_balance
            print(f"Insufficient funds. Please insert at least {needed} more.")
            return None

        # 4. Calculate and validate change
        change_due = self.current_balance - price
        change_coins = self._calculate_change(change_due)

        if change_coins is None:
            print("Sorry, I cannot provide the exact change for this transaction.")
            print("Your transaction has been cancelled.")
            self.refund()
            return None

        # 5. Process successful transaction
        print(f"Dispensing {product_name}...")
        product['stock'] -= 1

        # Add inserted coins to the machine's inventory
        for coin, count in self._session_coins.items():
            self.coin_inventory[coin] = self.coin_inventory.get(coin, 0) + count

        # Dispense change by removing it from inventory
        if change_coins:
            print("Your change is:")
            for coin, count in change_coins.items():
                print(f"- {count} x {coin}")
                self.coin_inventory[coin] -= count

        # Reset for the next transaction
        self.current_balance = 0
        self._session_coins.clear()

        return change_coins

    def refund(self) -> int:
        """
        Refunds the current balance to the user and cancels the transaction.

        Returns:
            The amount that was refunded.
        """
        refund_amount = self.current_balance
        if refund_amount > 0:
            print(f"Transaction cancelled. Refunding {refund_amount}.")
        self.current_balance = 0
        self._session_coins.clear()
        return refund_amount

# Move it to KeyPad Class in next sprint, for now, makes testing logic in main while loop possible
def get_user_choice() -> str:
    choice = input("What would you like to do? ").lower().strip()
    print(f"You selected: {choice}")
    return choice

# Move it to KeyPad Class in next sprint, for now makes testing logic in main while loop possible
def validate_user_choice(choice: str) -> bool:
    ret_value : bool = True

    if not choice in VALID_CHOICES:
        print("Invalid option. Please try again.")
        ret_value = False
    return ret_value


def main():
    """Main function to run the vending machine simulation."""
    num_ratio_units = VENDING_MACHINE_CAPACITY // 5
    still_stock_size: int = num_ratio_units*2
    fizzy_stock_size: int = num_ratio_units*3

    initial_products: Products = {
        "Still Water": {"price": STILL_WATER_PRICE, "stock": still_stock_size},
        "Fizzy Water": {"price": FIZZY_WATER_PRICE, "stock": fizzy_stock_size},
    }
    initial_coin_inventory: CoinInventory = INITIAL_COIN_INVENTORY

    vm = VendingMachine(initial_products, initial_coin_inventory)

    while True:
        vm.display_products()
        print(f"Current balance: {vm.current_balance}")
        print("\nOptions: [c] Insert Coin, [s] Select Product, [r] Refund, [q] Quit")

        #get and validate user choice
        choice = get_user_choice()
        if not validate_user_choice(choice):
            continue

        # Process user choice based on user input
        if choice == 'c':
            # next sprint, turn it into a coin accepting loop - until coin insertion is finished -
            try:
                coin_str = input("Insert coin (1, 2, 5, 10): ")
                coin = int(coin_str)
                vm.insert_coin(coin)
            except ValueError:
                print("Invalid input. Please enter a number.")
        elif choice == 's':
            product_name = input("Enter product number ( 1. Still Water, 2. Fizzy Water): ").strip()
            if product_name == '1':
                product_name = 'Still Water'
            elif product_name == '2':
                product_name = 'Fizzy Water'
            else:
                print("Invalid product number. Please try again.")
                continue
            vm.select_product(product_name)
        elif choice == 'r':
            vm.refund()
        elif choice == 'q':
            print("Thank you for using the vending machine. Goodbye!")
            sys.exit(0)
        else:  # unnecessary code, should not happen due to validate_user_choice, here for easy code reading
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()