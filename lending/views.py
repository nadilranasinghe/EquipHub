from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def home(request):
    """
    Display the EquipHub home page.
    """
    return render(request, "lending/home.html")


@login_required
def dashboard(request):
    """
    Display the dashboard for authenticated users.
    """
    return render(request, "lending/dashboard.html")


@login_required
def admin_dashboard(request):
    """
    Display the administrator-only dashboard.
    """
    if not request.user.is_staff:
        raise PermissionDenied(
            "You do not have permission to access this page."
        )

    return render(request, "lending/admin_dashboard.html")

@login_required
def catalogue(request):
    """
    Display the equipment catalogue for authenticated users.
    """
    return render(request, "lending/catalogue.html")

@login_required
def equipment_detail(request, equipment_id):
    """
    Display the details of an individual equipment record.
    """
    return render(
        request,
        "lending/equipment_detail.html",
        {"equipment_id": equipment_id}
    )
    
@login_required
def my_loans(request):
    """
    Display the authenticated user's equipment loans.
    """
    return render(request, "lending/my_loans.html")