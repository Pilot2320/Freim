from django.urls import path

from . import views

app_name = "bugtracker"

urlpatterns = [
    path("", views.error_list, name="error_list"),
    path("", views.error_list, name="list"),
    path("create/", views.error_create, name="error_create"),
    path("<int:error_id>/", views.error_detail, name="error_detail"),
    path("<int:error_id>/", views.error_detail, name="detail"),
    path("<int:error_id>/edit/", views.error_update, name="error_edit"),
    path("<int:error_id>/close/", views.error_close, name="error_close"),
    path("search/", views.error_search, name="search"),
    path("statistics/", views.statistics, name="statistics"),
]
