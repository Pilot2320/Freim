from django.urls import path

from . import views

app_name = "bugtracker"

urlpatterns = [
    path("", views.ErrorListView.as_view(), name="error_list"),
    path("", views.ErrorListView.as_view(), name="list"),
    path("create/", views.ErrorCreateView.as_view(), name="error_create"),
    path(
        "<int:error_id>/",
        views.ErrorDetailView.as_view(),
        name="error_detail",
    ),
    path(
        "<int:error_id>/",
        views.ErrorDetailView.as_view(),
        name="detail",
    ),
    path(
        "<int:error_id>/edit/",
        views.ErrorUpdateView.as_view(),
        name="error_edit",
    ),
    path("<int:error_id>/close/", views.error_close, name="error_close"),
    path("search/", views.error_search, name="search"),
    path("statistics/", views.statistics, name="statistics"),
]
