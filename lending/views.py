from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Sum
from django.utils import timezone
from .models import Category, Equipment, Loan
from django.shortcuts import redirect
from django.contrib import messages
from .forms import RegisterForm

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
    Display inventory and loan statistics to administrators.
    """

    if not request.user.is_staff:
        raise PermissionDenied

    inventory = Equipment.objects.aggregate(
        total=Sum("total_quantity"),
        available=Sum("available_quantity")
    )

    context = {
        "category_count": Category.objects.count(),

        "equipment_count": Equipment.objects.count(),

        "total_units": inventory["total"] or 0,

        "available_units": inventory["available"] or 0,

        "active_loans": Loan.objects.filter(
            status=Loan.Status.ACTIVE
        ).count(),

        "returned_loans": Loan.objects.filter(
            status=Loan.Status.RETURNED
        ).count(),

        "overdue_loans": Loan.objects.filter(
            status=Loan.Status.ACTIVE,
            due_date__lt=timezone.now()
        ).count(),
    }

    return render(
        request,
        "lending/admin_dashboard.html",
        context
    )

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

@login_required
def manage_equipment(request):
    """
    Allow administrators to manage equipment.
    """

    if not request.user.is_staff:
        raise PermissionDenied

    return render(
        request,
        "lending/manage_equipment.html"
    )


@login_required
def manage_categories(request):
    """
    Allow administrators to manage equipment categories.
    """

    if not request.user.is_staff:
        raise PermissionDenied

    return render(
        request,
        "lending/manage_categories.html"
    )


@login_required
def manage_loans(request):
    """
    Allow administrators to monitor all equipment loans.
    """

    if not request.user.is_staff:
        raise PermissionDenied

    loans = Loan.objects.select_related(
        "user",
        "equipment"
    ).order_by("-borrow_date")

    return render(
        request,
        "lending/manage_loans.html",
        {"loans": loans}
    )
def register(request):
    """
    Allow new users to create a student account.
    """

    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save(commit=False)

            user.is_staff = False
            user.is_superuser = False

            user.save()

            messages.success(
                request,
                "Account created successfully. Please log in."
            )

            return redirect("login")

    else:

        form = RegisterForm()

    return render(
        request,
        "registration/register.html",
        {"form": form}
    )