from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

FEE_RATE = Decimal("0.03")
MIN_FEE = Decimal("2.00")
CENT = Decimal("0.01")


def calculate_fee(amount) -> Decimal:
    """Calculate Wiremit transfer fee: 3% of amount, minimum USD 2.00, rounded to 2 d.p."""
    if isinstance(amount, bool) or amount is None:
        raise ValueError("Amount must be a valid number.")

    try:
        dec_amount = Decimal(str(amount))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("Amount must be a valid number.") from exc

    if not dec_amount.is_finite() or dec_amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    raw_fee = dec_amount * FEE_RATE
    fee = raw_fee if raw_fee >= MIN_FEE else MIN_FEE
    return fee.quantize(CENT, rounding=ROUND_HALF_UP)