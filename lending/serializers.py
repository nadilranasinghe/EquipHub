from rest_framework import serializers
from .models import Category, Equipment, Loan
from django.db import transaction
from django.db.models import F


class CategorySerializer(serializers.ModelSerializer):
    """
    Convert category records into JSON and validate input.
    """

    class Meta:
        model = Category
        fields = ["id", "name"]

    def validate_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Category name cannot be empty."
            )

        return value


class EquipmentSerializer(serializers.ModelSerializer):
    """
    Serialize equipment records and validate inventory data.
    """

    category_name = serializers.CharField(
        source="category.name",
        read_only=True
    )

    is_available = serializers.BooleanField(
        read_only=True
    )

    class Meta:
        model = Equipment

        fields = [
            "id",
            "category",
            "category_name",
            "name",
            "description",
            "total_quantity",
            "available_quantity",
            "is_available",
            "created_at",
        ]

        read_only_fields = [
            "available_quantity",
            "created_at",
        ]

    def validate_name(self, value):
        value = value.strip()

        if len(value) < 3:
            raise serializers.ValidationError(
                "Equipment name must contain at least 3 characters."
            )

        return value

    def validate_description(self, value):
        value = value.strip()

        if len(value) < 10:
            raise serializers.ValidationError(
                "Description must contain at least 10 characters."
            )

        return value

    def validate_total_quantity(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Total quantity cannot be negative."
            )

        return value


    def create(self, validated_data):
        validated_data["available_quantity"] = (
            validated_data.get("total_quantity", 1)
        )

        return super().create(validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        """
        Update equipment while preserving inventory consistency.
        Prevent concurrent updates from overwriting availability.
        """

        queryset = Equipment.objects.filter(pk=instance.pk)

        if "total_quantity" in validated_data:

            new_total = validated_data["total_quantity"]

            queryset = queryset.filter(
                total_quantity__lte=F("available_quantity") + new_total
            )

            validated_data["available_quantity"] = (
                F("available_quantity")
                + new_total
                - F("total_quantity")
            )

        if validated_data:

            updated = queryset.update(**validated_data)

            if updated == 0:
                raise serializers.ValidationError({
                    "total_quantity": (
                        "Equipment no longer exists or total quantity "
                        "cannot be less than the number of borrowed units."
                    )
                })

        instance.refresh_from_db()

        return instance


class LoanSerializer(serializers.ModelSerializer):
    """
    Serialize borrowing records without exposing
    unauthorized modification fields.
    """

    username = serializers.CharField(
        source="user.username",
        read_only=True
    )

    equipment_name = serializers.CharField(
        source="equipment.name",
        read_only=True
    )

    is_overdue = serializers.BooleanField(
        read_only=True
    )

    class Meta:
        model = Loan

        fields = [
            "id",
            "user",
            "username",
            "equipment",
            "equipment_name",
            "borrow_date",
            "due_date",
            "return_date",
            "status",
            "is_overdue",
        ]

        read_only_fields = fields


class BorrowEquipmentSerializer(serializers.Serializer):
    """
    Validate an equipment borrowing request.
    """

    equipment_id = serializers.IntegerField(
        min_value=1
    )

    def validate_equipment_id(self, value):
        if not Equipment.objects.filter(pk=value).exists():
            raise serializers.ValidationError(
                "The selected equipment does not exist."
            )

        return value
