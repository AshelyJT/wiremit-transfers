from django.contrib import admin
from django.urls import path
from transfers import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health", views.health_check, name="health_check"),
    path("transfers", views.create_transfer, name="create_transfer"),
    path("transfers/<int:transfer_id>", views.get_transfer, name="get_transfer"),
    path("transfers/<int:transfer_id>/cancel", views.cancel_transfer, name="cancel_transfer"),
    path("customers/<int:customer_id>/transfers", views.list_customer_transfers, name="list_customer_transfers"),
]