from rest_framework.routers import DefaultRouter


from .api_views import (
    CategoryViewSet,
    EquipmentViewSet,
    LoanViewSet,
)


router = DefaultRouter()

router.register(
    "categories",
    CategoryViewSet,
    basename="category"
)

router.register(
    "equipment",
    EquipmentViewSet,
    basename="equipment"
)

router.register(
    "loans",
    LoanViewSet,
    basename="loan"
)

urlpatterns = router.urls
