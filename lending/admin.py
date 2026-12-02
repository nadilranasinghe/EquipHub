from django.contrib import admin
from .models import Category, Equipment, Loan


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "name",
        "category",
        "total_quantity",
        "available_quantity",
        "is_available",
    )

    list_filter = ("category",)

    search_fields = ("name", "description")

    readonly_fields = (
        "created_at",
        "available_quantity",
        "total_quantity",
    )

    

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "equipment",
        "borrow_date",
        "due_date",
        "status",
        "is_overdue",
    )

    list_filter = ("status", "borrow_date")
    search_fields = (
        "user__username",
        "equipment__name",
    )

    # Loan modifications will be handled by the lending workflow.
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
