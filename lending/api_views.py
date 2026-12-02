from django.db.models.deletion import ProtectedError
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Category, Equipment, Loan
from .serializers import (
    CategorySerializer,
    EquipmentSerializer,
    LoanSerializer,
)
from .permissions import IsAdminOrReadOnly


class CategoryViewSet(viewsets.ModelViewSet):
    """
    Provide CRUD operations for equipment categories.
    """

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]

    search_fields = ["name"]
    ordering_fields = ["name"]

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)

        except ProtectedError:
            return Response(
                {
                    "detail":
                        "Cannot delete a category containing equipment."
                },
                status=status.HTTP_409_CONFLICT
            )


class EquipmentViewSet(viewsets.ModelViewSet):
    """
    Provide equipment CRUD, searching, filtering and ordering.
    """

    queryset = Equipment.objects.select_related("category").all()

    serializer_class = EquipmentSerializer
    permission_classes = [IsAdminOrReadOnly]

    filterset_fields = ["category"]

    search_fields = [
        "name",
        "description",
        "category__name",
    ]

    ordering_fields = [
        "name",
        "total_quantity",
        "available_quantity",
        "created_at",
    ]

    ordering = ["name", "id"]

    def get_queryset(self):
        queryset = super().get_queryset()

        available = self.request.query_params.get("available")

        if available == "true":
            queryset = queryset.filter(
                available_quantity__gt=0
            )

        elif available == "false":
            queryset = queryset.filter(
                available_quantity=0
            )

        return queryset

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)

        except ProtectedError:
            return Response(
                {
                    "detail":
                        "Cannot delete equipment with loan history."
                },
                status=status.HTTP_409_CONFLICT
            )


class LoanViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Allow students to view their own loans.
    Administrators can view all loans.
    """

    serializer_class = LoanSerializer
    permission_classes = [IsAuthenticated]

    filterset_fields = ["status"]

    ordering_fields = [
        "borrow_date",
        "due_date",
        "return_date",
    ]

    ordering = ["-borrow_date", "-id"]

    def get_queryset(self):

        queryset = Loan.objects.select_related(
            "user",
            "equipment"
        )

        if self.request.user.is_staff:
            return queryset

        return queryset.filter(
            user=self.request.user
        )
