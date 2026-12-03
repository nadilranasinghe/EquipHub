"""
Automated tests for the EquipHub equipment lending system.

Tests cover authentication, authorization, CRUD operations,
borrowing, returning and inventory consistency.
"""

from django.contrib.auth import get_user_model
from django.test import TestCase

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Category, Equipment, Loan
from .serializers import EquipmentSerializer
from .services import (
    borrow_equipment,
    return_equipment,
    LendingError,
)


User = get_user_model()

class TestDataMixin:
    """
    Provide reusable test data for automated test classes.
    """

    @classmethod
    def setUpTestData(cls):

        cls.student = User.objects.create_user(
            username="teststudent",
            password="TestStudent123!"
        )

        cls.other_student = User.objects.create_user(
            username="otherstudent",
            password="OtherStudent123!"
        )

        cls.admin = User.objects.create_user(
            username="testadmin",
            password="TestAdmin123!",
            is_staff=True
        )

        cls.category = Category.objects.create(
            name="Testing Equipment"
        )

        cls.equipment = Equipment.objects.create(
            category=cls.category,
            name="Test Laptop",
            description="Laptop used for automated testing.",
            total_quantity=3,
            available_quantity=3
        )

        cls.out_of_stock = Equipment.objects.create(
            category=cls.category,
            name="Test Docking Station",
            description="Out-of-stock equipment for testing.",
            total_quantity=0,
            available_quantity=0
        )

class AuthenticationTests(TestDataMixin, APITestCase):
    """
    Verify authentication and role-based access control.
    """

    # AUTH-01
    def test_unauthenticated_equipment_access(self):

        response = self.client.get("/api/equipment/")

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # AUTH-02
    def test_authenticated_equipment_access(self):

        self.client.force_login(self.student)

        response = self.client.get("/api/equipment/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    # AUTH-03
    def test_student_cannot_create_equipment(self):

        self.client.force_login(self.student)

        response = self.client.post(
            "/api/equipment/",
            {
                "category": self.category.id,
                "name": "Unauthorized Equipment",
                "description": "Unauthorized creation attempt.",
                "total_quantity": 5
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # AUTH-04
    def test_student_cannot_update_equipment(self):

        self.client.force_login(self.student)

        response = self.client.patch(
            f"/api/equipment/{self.equipment.id}/",
            {"total_quantity": 20},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.equipment.refresh_from_db()

        self.assertEqual(
            self.equipment.total_quantity, 3
        )

    # AUTH-05
    def test_student_cannot_delete_equipment(self):

        self.client.force_login(self.student)

        response = self.client.delete(
            f"/api/equipment/{self.equipment.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertTrue(
            Equipment.objects.filter(
                pk=self.equipment.id
            ).exists()
        )

    # AUTH-06
    def test_student_cannot_access_admin_dashboard(self):

        self.client.force_login(self.student)

        response = self.client.get("/admin-dashboard/")

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # AUTH-07
    def test_admin_can_access_admin_dashboard(self):

        self.client.force_login(self.admin)

        response = self.client.get("/admin-dashboard/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    # AUTH-08
    def test_unauthenticated_borrowing_rejected(self):

        response = self.client.post(
            "/api/loans/borrow/",
            {"equipment_id": self.equipment.id},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )
class EquipmentCRUDTests(TestDataMixin, APITestCase):
    """
    Verify equipment and category management operations.
    """

    def setUp(self):

        self.client.force_login(self.admin)

    # CRUD-01
    def test_admin_can_create_equipment(self):

        response = self.client.post(
            "/api/equipment/",
            {
                "category": self.category.id,
                "name": "Test Camera",
                "description": "Camera for automated testing.",
                "total_quantity": 5
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        equipment = Equipment.objects.get(
            name="Test Camera"
        )

        self.assertEqual(equipment.total_quantity, 5)
        self.assertEqual(equipment.available_quantity, 5)

    # CRUD-02
    def test_admin_can_update_equipment(self):

        response = self.client.patch(
            f"/api/equipment/{self.equipment.id}/",
            {"total_quantity": 8},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.equipment.refresh_from_db()

        self.assertEqual(self.equipment.total_quantity, 8)
        self.assertEqual(self.equipment.available_quantity, 8)

    # CRUD-03
    def test_admin_can_delete_unused_equipment(self):

        response = self.client.delete(
            f"/api/equipment/{self.equipment.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Equipment.objects.filter(
                pk=self.equipment.id
            ).exists()
        )

    # CRUD-04
    def test_negative_quantity_rejected(self):

        response = self.client.patch(
            f"/api/equipment/{self.equipment.id}/",
            {"total_quantity": -5},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.equipment.refresh_from_db()

        self.assertEqual(self.equipment.total_quantity, 3)

    # CRUD-05
    def test_invalid_equipment_name_rejected(self):

        response = self.client.post(
            "/api/equipment/",
            {
                "category": self.category.id,
                "name": "A",
                "description": "Equipment validation test.",
                "total_quantity": 3
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # CRUD-06
    def test_admin_can_create_category(self):

        response = self.client.post(
            "/api/categories/",
            {"name": "New Test Category"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            Category.objects.filter(
                name="New Test Category"
            ).exists()
        )

    # CRUD-07
    def test_category_with_equipment_cannot_be_deleted(self):

        response = self.client.delete(
            f"/api/categories/{self.category.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT
        )

    # CRUD-08
    def test_equipment_with_loan_history_cannot_be_deleted(self):

        loan = borrow_equipment(
            self.student,
            self.equipment.id
        )

        return_equipment(
            self.student,
            loan.id
        )

        response = self.client.delete(
            f"/api/equipment/{self.equipment.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT
        )

        self.assertTrue(
            Equipment.objects.filter(
                pk=self.equipment.id
            ).exists()
        )
class LoanWorkflowTests(TestDataMixin, APITestCase):
    """
    Verify borrowing, returning and loan ownership rules.
    """

    def setUp(self):

        self.client.force_login(self.student)

    # LOAN-01
    def test_successful_borrowing(self):

        response = self.client.post(
            "/api/loans/borrow/",
            {"equipment_id": self.equipment.id},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            Loan.objects.filter(
                user=self.student,
                equipment=self.equipment,
                status=Loan.Status.ACTIVE
            ).exists()
        )

        self.equipment.refresh_from_db()

        self.assertEqual(
            self.equipment.available_quantity, 2
        )

    # LOAN-02
    def test_out_of_stock_borrowing_rejected(self):

        response = self.client.post(
            "/api/loans/borrow/",
            {"equipment_id": self.out_of_stock.id},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT
        )

        self.assertFalse(
            Loan.objects.filter(
                equipment=self.out_of_stock
            ).exists()
        )

    # LOAN-03
    def test_invalid_equipment_id_rejected(self):

        response = self.client.post(
            "/api/loans/borrow/",
            {"equipment_id": -1},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # LOAN-04
    def test_nonexistent_equipment_rejected(self):

        response = self.client.post(
            "/api/loans/borrow/",
            {"equipment_id": 999999},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # LOAN-05
    def test_successful_return(self):

        loan = borrow_equipment(
            self.student,
            self.equipment.id
        )

        response = self.client.post(
            f"/api/loans/{loan.id}/return/",
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        loan.refresh_from_db()
        self.equipment.refresh_from_db()

        self.assertEqual(
            loan.status,
            Loan.Status.RETURNED
        )

        self.assertIsNotNone(loan.return_date)

        self.assertEqual(
            self.equipment.available_quantity, 3
        )

    # LOAN-06
    def test_duplicate_return_rejected(self):

        loan = borrow_equipment(
            self.student,
            self.equipment.id
        )

        return_equipment(
            self.student,
            loan.id
        )

        response = self.client.post(
            f"/api/loans/{loan.id}/return/",
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT
        )

        self.equipment.refresh_from_db()

        self.assertEqual(
            self.equipment.available_quantity, 3
        )

    # LOAN-07
    def test_student_cannot_return_another_users_loan(self):

        loan = borrow_equipment(
            self.other_student,
            self.equipment.id
        )

        response = self.client.post(
            f"/api/loans/{loan.id}/return/",
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        loan.refresh_from_db()

        self.assertEqual(
            loan.status,
            Loan.Status.ACTIVE
        )

    # LOAN-08
    def test_student_only_sees_own_loans(self):

        own_loan = borrow_equipment(
            self.student,
            self.equipment.id
        )

        other_loan = borrow_equipment(
            self.other_student,
            self.equipment.id
        )

        response = self.client.get("/api/loans/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        loan_ids = [
            item["id"]
            for item in response.data["results"]
        ]

        self.assertIn(own_loan.id, loan_ids)
        self.assertNotIn(other_loan.id, loan_ids)

    # LOAN-09
    def test_admin_can_view_all_loans(self):

        borrow_equipment(
            self.student,
            self.equipment.id
        )

        borrow_equipment(
            self.other_student,
            self.equipment.id
        )

        self.client.force_login(self.admin)

        response = self.client.get("/api/loans/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 2)

    # LOAN-10
    def test_loan_period_is_fourteen_days(self):

        loan = borrow_equipment(
            self.student,
            self.equipment.id
        )

        loan_period = loan.due_date - loan.borrow_date

        self.assertEqual(loan_period.days, 14)
        self.assertEqual(loan_period.seconds, 0)
class InventoryConsistencyTests(TestDataMixin, TestCase):
    """
    Verify inventory integrity and lending business rules.
    """

    # INV-01
    def test_inventory_cannot_be_reduced_below_active_loans(self):

        borrow_equipment(
            self.student,
            self.equipment.id
        )

        borrow_equipment(
            self.other_student,
            self.equipment.id
        )

        self.equipment.refresh_from_db()

        serializer = EquipmentSerializer(
            self.equipment,
            data={"total_quantity": 1},
            partial=True
        )

        from rest_framework.exceptions import ValidationError

        with self.assertRaises(ValidationError):

            serializer.is_valid(raise_exception=True)
            serializer.save()

        self.equipment.refresh_from_db()

        self.assertEqual(self.equipment.total_quantity, 3)
        self.assertEqual(self.equipment.available_quantity, 1)

    # INV-02
    def test_inventory_update_preserves_borrowed_quantity(self):

        borrow_equipment(
            self.student,
            self.equipment.id
        )

        self.equipment.refresh_from_db()

        serializer = EquipmentSerializer(
            self.equipment,
            data={"total_quantity": 5},
            partial=True
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        self.equipment.refresh_from_db()

        self.assertEqual(self.equipment.total_quantity, 5)
        self.assertEqual(self.equipment.available_quantity, 4)

    # INV-03
    def test_inventory_cannot_be_overborrowed(self):

        for index in range(3):

            borrow_equipment(
                self.student,
                self.equipment.id
            )

        with self.assertRaises(LendingError):

            borrow_equipment(
                self.other_student,
                self.equipment.id
            )

        self.equipment.refresh_from_db()

        self.assertEqual(self.equipment.available_quantity, 0)

        active_loans = Loan.objects.filter(
            equipment=self.equipment,
            status=Loan.Status.ACTIVE
        ).count()

        self.assertEqual(active_loans, 3)

    # INV-04
    def test_stale_inventory_update_preserves_new_loan(self):

        stale_equipment = Equipment.objects.get(
            pk=self.equipment.id
        )

        borrow_equipment(
            self.student,
            self.equipment.id
        )

        serializer = EquipmentSerializer(
            stale_equipment,
            data={"total_quantity": 5},
            partial=True
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        self.equipment.refresh_from_db()

        self.assertEqual(self.equipment.total_quantity, 5)
        self.assertEqual(self.equipment.available_quantity, 4)

        active_loans = Loan.objects.filter(
            equipment=self.equipment,
            status=Loan.Status.ACTIVE
        ).count()

        self.assertEqual(active_loans, 1)
        
class RegistrationTests(TestDataMixin, TestCase):
    """
    Verify new user registration, validation and security.
    """

    def setUp(self):
        self.registration_data = {
            "username": "newstudent",
            "first_name": "Test",
            "last_name": "Student",
            "email": "newstudent@example.com",
            "password1": "EquipHubSecure2026!",
            "password2": "EquipHubSecure2026!"
        }

    # REG-01
    def test_registration_page_accessible(self):

        response = self.client.get("/register/")

        self.assertEqual(response.status_code, 200)

    # REG-02
    def test_successful_registration(self):

        response = self.client.post(
            "/register/",
            self.registration_data
        )

        self.assertRedirects(response, "/login/")

        user = User.objects.get(username="newstudent")

        self.assertEqual(user.email, "newstudent@example.com")

        self.assertTrue(
            user.check_password("EquipHubSecure2026!")
        )

    # REG-03
    def test_duplicate_username_rejected(self):

        self.registration_data["username"] = self.student.username

        response = self.client.post(
            "/register/",
            self.registration_data
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            "username",
            response.context["form"].errors
        )

    # REG-04
    def test_duplicate_email_rejected(self):

        self.student.email = "existing@example.com"
        self.student.save()

        self.registration_data["email"] = "existing@example.com"

        response = self.client.post(
            "/register/",
            self.registration_data
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            "email",
            response.context["form"].errors
        )

        self.assertFalse(
            User.objects.filter(username="newstudent").exists()
        )

    # REG-05
    def test_weak_password_rejected(self):

        self.registration_data["password1"] = "123"
        self.registration_data["password2"] = "123"

        response = self.client.post(
            "/register/",
            self.registration_data
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            User.objects.filter(username="newstudent").exists()
        )

    # REG-06
    def test_mismatched_passwords_rejected(self):

        self.registration_data["password2"] = "DifferentPassword123!"

        response = self.client.post(
            "/register/",
            self.registration_data
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            "password2",
            response.context["form"].errors
        )

        self.assertFalse(
            User.objects.filter(username="newstudent").exists()
        )

    # REG-07
    def test_registration_cannot_grant_admin_privileges(self):

        self.registration_data["is_staff"] = True
        self.registration_data["is_superuser"] = True

        response = self.client.post(
            "/register/",
            self.registration_data
        )

        self.assertRedirects(response, "/login/")

        user = User.objects.get(username="newstudent")

        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    # REG-08
    def test_authenticated_user_redirected_from_registration(self):

        self.client.force_login(self.student)

        response = self.client.get("/register/")

        self.assertRedirects(response, "/dashboard/")