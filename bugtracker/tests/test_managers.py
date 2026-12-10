"""Тесты пользовательского менеджера ErrorManager и ErrorQuerySet (ПР15)."""

import pytest

from bugtracker.models import Error, Priority, Severity


def test_error_manager_active_critical_and_high_priority(
    error,
    closed_error,
    fixed_error,
):
    """Проверяет фильтрацию активных, критических и приоритетных ошибок."""
    active_qs = Error.objects.active()
    assert list(active_qs) == [error]
    assert closed_error not in active_qs
    assert fixed_error not in active_qs

    critical_qs = Error.objects.critical()
    assert list(critical_qs) == [error]
    assert all(e.severity == Severity.CRITICAL for e in critical_qs)

    high_qs = Error.objects.high_priority()
    assert list(high_qs) == [error]
    assert all(e.priority == Priority.HIGH for e in high_qs)


@pytest.mark.parametrize(
    ("status_name", "expected_count"),
    [
        ("Новая", 1),
        ("Закрыта", 1),
        ("Исправлена", 1),
        ("В работе", 0),
    ],
)
def test_by_status_parametrized(
    status_name,
    expected_count,
    error,
    closed_error,
    fixed_error,
    status_in_progress,
):
    """Параметризованная проверка метода Error.objects.by_status()."""
    qs = Error.objects.by_status(status_name)
    assert qs.count() == expected_count
    assert all(item.status.name == status_name for item in qs)
