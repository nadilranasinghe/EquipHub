from datetime import timedelta

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from .models import Equipment, Loan


LOAN_PERIOD_DAYS = 14


class LendingError(Exception):

    pass


@transaction.atomic
def borrow_equipment(user, equipment_id):
    """
    Borrow one unit of equipment and create a loan.
    """

    if not user.is_authenticated:
        raise LendingError("Authentication is required.")

    updated = Equipment.objects.filter(
        pk=equipment_id,
        available_quantity__gt=0
    ).update(
        available_quantity=F("available_quantity") - 1
    )

    if updated == 0:
        raise LendingError(
            "Equipment does not exist or is out of stock."
        )

    now = timezone.now()

    loan = Loan.objects.create(
        user=user,
        equipment_id=equipment_id,
        borrow_date=now,
        due_date=now + timedelta(days=LOAN_PERIOD_DAYS),
        status=Loan.Status.ACTIVE
    )

    return loan


@transaction.atomic
def return_equipment(user, loan_id):
    """
    Return an active loan and restore inventory.
    """

    if not user.is_authenticated:
        raise LendingError("Authentication is required.")

    loans = Loan.objects.filter(
        pk=loan_id,
        user=user
    )

    updated = loans.filter(
        status=Loan.Status.ACTIVE
    ).update(
        status=Loan.Status.RETURNED,
        return_date=timezone.now()
    )

    if updated == 0:
        raise LendingError(
            "Loan is unavailable or has already been returned."
        )

    loan = loans.get()

    inventory_updated = Equipment.objects.filter(
        pk=loan.equipment_id,
        available_quantity__lt=F("total_quantity")
    ).update(
        available_quantity=F("available_quantity") + 1
    )

    if inventory_updated == 0:
        raise LendingError(
            "Inventory could not be restored."
        )

    return loan
