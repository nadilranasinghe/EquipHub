from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.exceptions import ValidationError


class Category(models.Model):
    """
    Represents a category of equipment.
    """

    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Equipment(models.Model):
    """
    Represents equipment available for borrowing.
    """

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="equipment"
    )

    name = models.CharField(max_length=150)
    description = models.TextField()
    total_quantity = models.PositiveIntegerField(default=1)
    available_quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

        constraints = [
            models.CheckConstraint(
                condition=models.Q(total_quantity__gte=0),
                name="equipment_total_nonnegative"
            ),
            models.CheckConstraint(
                condition=models.Q(available_quantity__gte=0),
                name="equipment_available_nonnegative"
            ),
            models.CheckConstraint(
                condition=models.Q(
                    available_quantity__lte=models.F("total_quantity")
                ),
                name="equipment_available_within_total"
            ),
        ]

    def clean(self):
        if self.available_quantity > self.total_quantity:
            raise ValidationError({
                "available_quantity":
                    "Available quantity cannot exceed total quantity."
            })

    @property
    def is_available(self):
        return self.available_quantity > 0

    def __str__(self):
        return self.name


class Loan(models.Model):
    """
    Represents one unit of equipment borrowed by a user.
    """

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        RETURNED = "returned", "Returned"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="loans"
    )

    equipment = models.ForeignKey(
        Equipment,
        on_delete=models.PROTECT,
        related_name="loans"
    )

    borrow_date = models.DateTimeField(default=timezone.now)
    due_date = models.DateTimeField()
    return_date = models.DateTimeField(null=True, blank=True)

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.ACTIVE
    )

    class Meta:
        ordering = ["-borrow_date"]

        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    due_date__gt=models.F("borrow_date")
                ),
                name="loan_due_after_borrow"
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(
                        status="active",
                        return_date__isnull=True
                    )
                    |
                    models.Q(
                        status="returned",
                        return_date__isnull=False
                    )
                ),
                name="loan_status_return_consistency"
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(return_date__isnull=True)
                    |
                    models.Q(
                        return_date__gte=models.F("borrow_date")
                    )
                ),
                name="loan_return_after_borrow"
            ),
        ]

    def clean(self):
        if self.due_date and self.borrow_date:
            if self.due_date <= self.borrow_date:
                raise ValidationError({
                    "due_date":
                        "Due date must be after the borrowing date."
                })

    @property
    def is_overdue(self):
        return (
            self.status == self.Status.ACTIVE
            and self.due_date < timezone.now()
        )

    def __str__(self):
        return f"{self.user.username} - {self.equipment.name}"
