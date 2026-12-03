from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html",
            redirect_authenticated_user=True
        ),
        name="login"
    ),

    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout"
    ),

    path("dashboard/", views.dashboard, name="dashboard"),

    path(
        "admin-dashboard/",
        views.admin_dashboard,
        name="admin_dashboard"
    ),
    path("catalogue/", views.catalogue, name="catalogue"),path(
    "equipment/<int:equipment_id>/",
    views.equipment_detail,
    name="equipment_detail"
    ),   
    path("my-loans/", views.my_loans, name="my_loans"),
    path(
        "manage/equipment/",
        views.manage_equipment,
        name="manage_equipment"
    ),

    path(
        "manage/categories/",
        views.manage_categories,
        name="manage_categories"
    ),

    path(
        "manage/loans/",
        views.manage_loans,
        name="manage_loans"
    ),
    path("register/", views.register, name="register"),
]