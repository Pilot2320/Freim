"""Представление главной страницы на основе TemplateView и ORM (ПР13)."""

from django.views.generic import TemplateView

from bugtracker.models import Error


def _load_error_context() -> dict:
    total = Error.objects.count()
    open_errors = Error.objects.active().count()
    high_priority = Error.objects.high_priority().count()
    recent = (
        Error.objects.select_related("status", "developer", "user")
        .order_by("-id")[:5]
    )
    return {
        "errors": recent,
        "total_errors": total,
        "open_errors": open_errors,
        "high_priority": high_priority,
    }


class HomePageView(TemplateView):
    """Главная страница сервиса Freim на основе TemplateView."""

    template_name = "homepage/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(_load_error_context())
        return context
