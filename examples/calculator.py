"""
Simple calculator module for demonstrating unit test generation.
"""


class Calculator:
    """A simple calculator class with basic arithmetic operations."""

    def add(self, a: float, b: float) -> float:
        """Add two numbers."""
        return a + b

    def subtract(self, a: float, b: float) -> float:
        """Subtract b from a."""
        return a - b

    def multiply(self, a: float, b: float) -> float:
        """Multiply two numbers."""
        return a * b

    def divide(self, a: float, b: float) -> float:
        """
        Divide a by b.

        Args:
            a: Numerator
            b: Denominator

        Returns:
            Result of division

        Raises:
            ValueError: If b is zero
        """
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b

    def power(self, base: float, exponent: float) -> float:
        """Calculate base raised to the power of exponent."""
        return base ** exponent

    def square_root(self, n: float) -> float:
        """
        Calculate square root of a number.

        Args:
            n: Number to calculate square root of

        Returns:
            Square root of n

        Raises:
            ValueError: If n is negative
        """
        if n < 0:
            raise ValueError("Cannot calculate square root of negative number")
        return n ** 0.5


def calculate_average(numbers: list) -> float:
    """
    Calculate the average of a list of numbers.

    Args:
        numbers: List of numbers

    Returns:
        Average value

    Raises:
        ValueError: If list is empty
    """
    if not numbers:
        raise ValueError("Cannot calculate average of empty list")
    return sum(numbers) / len(numbers)


def is_even(n: int) -> bool:
    """Check if a number is even."""
    return n % 2 == 0


if __name__ == "__main__":
    calc = Calculator()
    print(f"10 + 5 = {calc.add(10, 5)}")
    print(f"10 - 5 = {calc.subtract(10, 5)}")
    print(f"10 * 5 = {calc.multiply(10, 5)}")
    print(f"10 / 5 = {calc.divide(10, 5)}")
    print(f"2 ^ 3 = {calc.power(2, 3)}")
    print(f"√16 = {calc.square_root(16)}")
    print(f"Average of [1,2,3,4,5] = {calculate_average([1, 2, 3, 4, 5])}")
    print(f"Is 4 even? {is_even(4)}")