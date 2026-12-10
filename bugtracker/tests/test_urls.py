"""Тесты URL-маршрутов приложения bugtracker (ПР15)."""

import pytest
from django.urls import resolve, reverse

from bugtracker import views


@pytest.mark.parametrize(
    ("route_name", "kwargs", "expected_path"),
    [
        ("bugtracker:error_list", {}, "/errors/"),
        ("bugtracker:error_create", {}, "/errors/create/"),
        ("bugtracker:error_detail", {"error_id": 1}, "/errors/1/"),
        ("bugtracker:error_edit", {"error_id": 1}, "/errors/1/edit/"),
        ("bugtracker:error_close", {"error_id": 1}, "/errors/1/close/"),
        ("bugtracker:search", {}, "/errors/search/"),
        ("bugtracker:statistics", {}, "/errors/statistics/"),
    ],
)
def test_bugtracker_reverse_urls(route_name, kwargs, expected_path):
    """Проверяет соответствие имён маршрутов ожидаемым URL-адресам."""
    assert reverse(route_name, kwargs=kwargs) == expected_path


def test_bugtracker_url_resolvers():
    """Проверяет привязку URL-адресов к классовым и функциональным view."""
    assert resolve("/errors/").func.view_class is views.ErrorListView
    assert resolve("/errors/create/").func.view_class is views.ErrorCreateView
    assert resolve("/errors/1/").func.view_class is views.ErrorDetailView
    assert resolve("/errors/1/edit/").func.view_class is views.ErrorUpdateView
    assert resolve("/errors/1/close/").func is views.error_close
