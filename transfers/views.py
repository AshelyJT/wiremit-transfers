import json
from decimal import Decimal, InvalidOperation
from django.db import connection, OperationalError, transaction
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_http_methods

from .fees import calculate_fee
from .models import Customer, Recipient, Transfer

MIN_AMOUNT = Decimal("10.00")
MAX_AMOUNT = Decimal("1000.00")
VALID_STATUSES = {choice.value for choice in Transfer.Status}


@require_GET
def health_check(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1;")
            cursor.fetchone()
        return JsonResponse({"status": "ok"}, status=200)
    except OperationalError as exc:
        return JsonResponse(
            {"status": "error", "detail": f"Database unreachable: {exc}"},
            status=503,
        )


@require_http_methods(["POST"])
def create_transfer(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"error": "Invalid JSON body."}, status=400)

    if not isinstance(payload, dict):
        return JsonResponse({"error": "JSON payload must be an object."}, status=400)

    customer_id = payload.get("customerId")
    recipient_id = payload.get("recipientId")
    raw_amount = payload.get("amount")

    if customer_id is None or recipient_id is None or raw_amount is None:
        return JsonResponse(
            {"error": "customerId, recipientId, and amount are required."},
            status=400,
        )

    if isinstance(customer_id, bool) or isinstance(recipient_id, bool):
        return JsonResponse({"error": "customerId and recipientId must be integers."}, status=400)

    try:
        customer_id_int = int(customer_id)
        recipient_id_int = int(recipient_id)
    except (TypeError, ValueError):
        return JsonResponse({"error": "customerId and recipientId must be valid integers."}, status=400)

    if isinstance(raw_amount, bool):
        return JsonResponse({"error": "amount must be a valid number."}, status=400)

    try:
        amount = Decimal(str(raw_amount))
    except (InvalidOperation, ValueError):
        return JsonResponse({"error": "amount must be a valid number."}, status=400)

    if not amount.is_finite() or amount < MIN_AMOUNT or amount > MAX_AMOUNT:
        return JsonResponse(
            {"error": "amount must be between 10 and 1,000 USD."},
            status=400,
        )

    customer = Customer.objects.filter(pk=customer_id_int).first()
    if not customer:
        return JsonResponse({"error": "Customer does not exist."}, status=400)

    recipient = Recipient.objects.filter(pk=recipient_id_int).first()
    if not recipient:
        return JsonResponse({"error": "Recipient does not exist."}, status=400)

    if recipient.customer_id != customer.id:
        return JsonResponse(
            {"error": "Recipient does not belong to the specified customer."},
            status=400,
        )

    fee = calculate_fee(amount)
    total = amount + fee

    with transaction.atomic():
        transfer = Transfer.objects.create(
            customer=customer,
            recipient=recipient,
            amount=amount.quantize(Decimal("0.01")),
            fee=fee,
            total=total.quantize(Decimal("0.01")),
            status=Transfer.Status.PENDING,
        )

    return JsonResponse(transfer.to_dict(), status=201)


@require_GET
def get_transfer(request, transfer_id: int):
    transfer = Transfer.objects.filter(pk=transfer_id).first()
    if not transfer:
        return JsonResponse({"error": "Transfer not found."}, status=404)
    return JsonResponse(transfer.to_dict(), status=200)


@require_http_methods(["PATCH"])
def cancel_transfer(request, transfer_id: int):
    with transaction.atomic():
        transfer = Transfer.objects.filter(pk=transfer_id).first()
        if not transfer:
            return JsonResponse({"error": "Transfer not found."}, status=404)

        if transfer.status != Transfer.Status.PENDING:
            return JsonResponse(
                {
                    "error": f"Only PENDING transfers can be cancelled. Current status: {transfer.status}."
                },
                status=409,
            )

        transfer.status = Transfer.Status.CANCELLED
        transfer.save(update_fields=["status"])

    return JsonResponse(transfer.to_dict(), status=200)


@require_GET
def list_customer_transfers(request, customer_id: int):
    customer = Customer.objects.filter(pk=customer_id).first()
    if not customer:
        return JsonResponse({"error": "Customer not found."}, status=404)

    status_filter = request.GET.get("status")
    qs = Transfer.objects.filter(customer_id=customer_id).order_by("-created_at", "-id")

    if status_filter:
        normalized_status = status_filter.upper()
        if normalized_status not in VALID_STATUSES:
            return JsonResponse(
                {
                    "error": f"Invalid status '{status_filter}'. Allowed values: {', '.join(sorted(VALID_STATUSES))}."
                },
                status=400,
            )
        qs = qs.filter(status=normalized_status)

    transfers = [t.to_dict() for t in qs]
    return JsonResponse({"transfers": transfers, "count": len(transfers)}, status=200)