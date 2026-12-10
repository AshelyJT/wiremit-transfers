from django.db import models


class Customer(models.Model):
    full_name = models.CharField(max_length=120)
    email = models.EmailField(max_length=150, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "customers"

    def __str__(self):
        return self.full_name


class Recipient(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="recipients",
        db_column="customer_id",
    )
    full_name = models.CharField(max_length=120)
    account_number = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "recipients"

    def __str__(self):
        return f"{self.full_name} ({self.account_number})"


class Transfer(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "PENDING"
        PAID = "PAID", "PAID"
        FAILED = "FAILED", "FAILED"
        CANCELLED = "CANCELLED", "CANCELLED"

    customer = models.ForeignKey(
        Customer,
        on_delete=models.RESTRICT,
        related_name="transfers",
        db_column="customer_id",
    )
    recipient = models.ForeignKey(
        Recipient,
        on_delete=models.RESTRICT,
        related_name="transfers",
        db_column="recipient_id",
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    fee = models.DecimalField(max_digits=12, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "transfers"

    def to_dict(self):
        return {
            "id": self.id,
            "customerId": self.customer_id,
            "recipientId": self.recipient_id,
            "amount": f"{self.amount:.2f}",
            "fee": f"{self.fee:.2f}",
            "total": f"{self.total:.2f}",
            "status": self.status,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
        }