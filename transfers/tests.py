import json
from decimal import Decimal
from django.test import TestCase
from transfers.fees import calculate_fee
from transfers.models import Customer, Recipient, Transfer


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


class TransferApiTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            full_name="Tariro Moyo",
            email="tariro@example.com",
        )
        self.other_customer = Customer.objects.create(
            full_name="Farai Sibanda",
            email="farai@example.com",
        )
        self.recipient = Recipient.objects.create(
            customer=self.customer,
            full_name="Tatenda Moyo",
            account_number="ACC-1001",
        )
        self.other_recipient = Recipient.objects.create(
            customer=self.other_customer,
            full_name="Chipo Ndlovu",
            account_number="ACC-2001",
        )

    def test_health_check_returns_ok(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_create_transfer_success(self):
        payload = {
            "customerId": self.customer.id,
            "recipientId": self.recipient.id,
            "amount": "100.00",
        }
        response = self.client.post(
            "/transfers",
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["status"], "PENDING")
        self.assertEqual(data["amount"], "100.00")
        self.assertEqual(data["fee"], "3.00")
        self.assertEqual(data["total"], "103.00")

    def test_create_transfer_invalid_inputs_return_400(self):
        bad_payloads = [
            # Below minimum USD 10
            {"customerId": self.customer.id, "recipientId": self.recipient.id, "amount": "9.99"},
            # Above maximum USD 1000
            {"customerId": self.customer.id, "recipientId": self.recipient.id, "amount": "1000.01"},
            # Recipient belongs to a different customer
            {"customerId": self.customer.id, "recipientId": self.other_recipient.id, "amount": "50.00"},
            # Non-existent customer
            {"customerId": 99999, "recipientId": self.recipient.id, "amount": "50.00"},
        ]
        for payload in bad_payloads:
            with self.subTest(payload=payload):
                response = self.client.post(
                    "/transfers",
                    data=json.dumps(payload),
                    content_type="application/json",
                )
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.json())

    def test_get_transfer_and_not_found(self):
        transfer = Transfer.objects.create(
            customer=self.customer,
            recipient=self.recipient,
            amount=Decimal("50.00"),
            fee=Decimal("2.00"),
            total=Decimal("52.00"),
            status=Transfer.Status.PENDING,
        )
        ok_resp = self.client.get(f"/transfers/{transfer.id}")
        self.assertEqual(ok_resp.status_code, 200)
        self.assertEqual(ok_resp.json()["id"], transfer.id)

        missing_resp = self.client.get("/transfers/99999")
        self.assertEqual(missing_resp.status_code, 404)

    def test_cancel_pending_transfer_and_conflict_on_paid(self):
        pending = Transfer.objects.create(
            customer=self.customer,
            recipient=self.recipient,
            amount=Decimal("50.00"),
            fee=Decimal("2.00"),
            total=Decimal("52.00"),
            status=Transfer.Status.PENDING,
        )
        cancel_resp = self.client.patch(f"/transfers/{pending.id}/cancel")
        self.assertEqual(cancel_resp.status_code, 200)
        self.assertEqual(cancel_resp.json()["status"], "CANCELLED")

        # Trying to cancel an already CANCELLED transfer returns 409
        conflict_resp = self.client.patch(f"/transfers/{pending.id}/cancel")
        self.assertEqual(conflict_resp.status_code, 409)

    def test_list_customer_transfers_newest_first_and_status_filter(self):
        t1 = Transfer.objects.create(
            customer=self.customer,
            recipient=self.recipient,
            amount=Decimal("20.00"),
            fee=Decimal("2.00"),
            total=Decimal("22.00"),
            status=Transfer.Status.PENDING,
        )
        t2 = Transfer.objects.create(
            customer=self.customer,
            recipient=self.recipient,
            amount=Decimal("100.00"),
            fee=Decimal("3.00"),
            total=Decimal("103.00"),
            status=Transfer.Status.PAID,
        )
        all_resp = self.client.get(f"/customers/{self.customer.id}/transfers")
        self.assertEqual(all_resp.status_code, 200)
        ids = [item["id"] for item in all_resp.json()["transfers"]]
        self.assertEqual(ids, [t2.id, t1.id])

        paid_resp = self.client.get(f"/customers/{self.customer.id}/transfers?status=PAID")
        self.assertEqual(paid_resp.status_code, 200)
        self.assertEqual([item["id"] for item in paid_resp.json()["transfers"]], [t2.id])