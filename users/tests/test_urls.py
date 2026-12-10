"""Тесты URL-маршрутов приложения users (ПР15)."""

import pytest
from django.urls import reverse


@pytest.mark.parametrize(
    ("route_name", "expected_path"),
    [
        ("users:login", "/users/login/"),
        ("users:logout", "/users/logout/"),
        ("users:register", "/users/register/"),
        ("users:register_done", "/users/register/done/"),
        ("users:profile", "/users/profile/"),
        ("users:password_change", "/users/password-change/"),
        ("users:password_reset", "/users/password-reset/"),
    ],
)
def test_users_reverse_urls(route_name, expected_path):
    """Проверяет соответствие имён маршрутов приложения users путям URL."""
    assert reverse(route_name) == expected_path
