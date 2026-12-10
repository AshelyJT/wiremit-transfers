from decimal import Decimal
from django.test import TestCase
from transfers.fees import calculate_fee


class FeeCalculationTests(TestCase):
    def test_expected_fee_cases(self):
        cases = [
            ("10.00", Decimal("2.00")),
            ("50.00", Decimal("2.00")),
            ("66.67", Decimal("2.00")),
            ("100.00", Decimal("3.00")),
            ("1000.00", Decimal("30.00")),
        ]
        for amount, expected_fee in cases:
            with self.subTest(amount=amount):
                self.assertEqual(calculate_fee(amount), expected_fee)

    def test_invalid_amounts_raise_value_error(self):
        for bad_value in [0, -25, "abc", None, True]:
            with self.subTest(bad_value=bad_value):
                with self.assertRaises(ValueError):
                    calculate_fee(bad_value)