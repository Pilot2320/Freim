"""Тесты главной страницы приложения homepage (ПР15)."""

from django.urls import reverse


def test_homepage_opens(client, db):
    """Проверяет доступность главной страницы для всех посетителей."""
    response = client.get(reverse("homepage:index"))
    assert response.status_code == 200
    assert "Сервис учета ошибок Freim" in response.content.decode("utf-8")


def test_homepage_context_metrics(client, error, closed_error):
    """Проверяет счётчики и список последних ошибок в контексте главной."""
    response = client.get(reverse("homepage:home"))
    assert response.status_code == 200
    assert response.context["total_errors"] == 2
    assert response.context["open_errors"] == 1
    assert response.context["high_priority"] == 1
    assert error in list(response.context["errors"])
