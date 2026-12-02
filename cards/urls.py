from django.urls import path

from .views import CardCreateView, CardDetailView, CardListView

urlpatterns = [
    path("", CardListView.as_view(), name="card-list"),
    path("cards/new/", CardCreateView.as_view(), name="card-create"),
    path("cards/<int:pk>/", CardDetailView.as_view(), name="card-detail"),
]
