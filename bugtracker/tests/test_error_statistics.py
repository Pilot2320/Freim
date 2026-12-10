"""Тесты аналитической страницы статистики по ошибкам (ПР15)."""

from django.urls import reverse


def test_error_statistics_view_and_aggregations(
    authenticated_client,
    error,
    closed_error,
    fixed_error,
):
    """Проверяет доступность страницы статистики и расчёт агрегатов ORM."""
    url = reverse("bugtracker:statistics")
    response = authenticated_client.get(url)

    assert response.status_code == 200
    summary = response.context["summary"]
    assert summary["total_errors"] == 3
    assert summary["active_errors"] == 1
    assert summary["critical_errors"] == 1

    busy_devs = list(response.context["busy_devs"])
    assert len(busy_devs) == 1
    assert busy_devs[0].errors_count == 3
    assert "Статистика по базе данных" in response.content.decode("utf-8")
