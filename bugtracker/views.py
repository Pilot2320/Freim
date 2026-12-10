"""Представления для работы с ошибками: CBV, ORM, Forms и доступ (ПР9–ПР14)."""

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Avg, Count, Max, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from freim_project.utils import DataMixin

from .forms import ErrorFilterForm, ErrorForm
from .models import Developer, Error, Severity, Status


class ErrorListView(LoginRequiredMixin, DataMixin, ListView):
    """Список ошибок текущего пользователя с фильтрацией и пагинацией."""

    model = Error
    template_name = "errors/error_list.html"
    context_object_name = "errors"
    title_page = "Список ошибок"
    allow_empty = True
    extra_context = {
        "page_description": (
            "Просмотр, фильтрация и сортировка зарегистрированных дефектов"
        ),
    }

    sort_fields = {
        "id": "id",
        "-id": "-id",
        "title": "title",
        "severity": "severity",
        "priority": "priority",
        "status": "status__name",
        "developer": "developer__name",
    }
    default_ordering = "id"

    def get_queryset(self):
        """Формирует выборку ошибок текущего пользователя с фильтрацией."""
        self.filter_form = ErrorFilterForm(self.request.GET or None)
        errors_qs = Error.objects.select_related(
            "status", "developer", "user"
        ).filter(user=self.request.user)
        sort = self.default_ordering

        if self.filter_form.is_bound:
            if self.filter_form.is_valid():
                data = self.filter_form.cleaned_data
            else:
                data = getattr(self.filter_form, "cleaned_data", {})

            if data.get("q"):
                q_val = data["q"].strip()
                errors_qs = errors_qs.filter(
                    Q(title__icontains=q_val) | Q(description__icontains=q_val)
                )
            if data.get("severity"):
                errors_qs = errors_qs.filter(severity=data["severity"])
            if data.get("priority"):
                errors_qs = errors_qs.filter(priority=data["priority"])
            if data.get("status"):
                errors_qs = errors_qs.filter(status=data["status"])
            if data.get("developer"):
                errors_qs = errors_qs.filter(developer=data["developer"])
            if data.get("sort"):
                sort = data["sort"]

        sort_field = self.sort_fields.get(sort, self.default_ordering)
        return errors_qs.order_by(sort_field)

    def get_context_data(self, **kwargs):
        """Передаёт форму фильтрации и общее число найденных ошибок."""
        context = super().get_context_data(**kwargs)
        total_count = context["paginator"].count
        return self.get_mixin_context(
            context,
            form=self.filter_form,
            total_count=total_count,
        )


class ErrorDetailView(LoginRequiredMixin, DataMixin, DetailView):
    """Карточка отдельной ошибки текущего пользователя (DetailView)."""

    model = Error
    template_name = "errors/error_detail.html"
    context_object_name = "error"
    pk_url_kwarg = "error_id"

    def get_queryset(self):
        return Error.objects.select_related(
            "status", "developer", "user"
        ).filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            title=f"Ошибка №{self.object.id}: {self.object.title}",
        )


class ErrorCreateView(LoginRequiredMixin, DataMixin, CreateView):
    """Создание новой ошибки через CreateView и ErrorForm."""

    model = Error
    form_class = ErrorForm
    template_name = "errors/error_form.html"
    title_page = "Регистрация ошибки"
    extra_context = {"is_edit": False}
    success_url = reverse_lazy("bugtracker:error_list")

    def form_valid(self, form):
        """Назначение текущего пользователя автором ошибки на сервере."""
        form.instance.user = self.request.user
        return super().form_valid(form)


class ErrorUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    """Редактирование существующей ошибки владельца (UpdateView)."""

    model = Error
    form_class = ErrorForm
    template_name = "errors/error_form.html"
    pk_url_kwarg = "error_id"
    title_page = "Редактирование ошибки"
    extra_context = {"is_edit": True}
    success_url = reverse_lazy("bugtracker:error_list")

    def get_queryset(self):
        return Error.objects.filter(user=self.request.user)


@login_required
@require_POST
def error_close(request, error_id: int):
    """Закрытие активной ошибки текущего пользователя через POST-запрос."""
    error = get_object_or_404(
        Error.objects.active(),
        pk=error_id,
        user=request.user,
    )
    error.close()
    return redirect(error.get_absolute_url())


def error_search(request):
    """Поиск ошибок по уровню серьезности или запросу через Django ORM."""
    severity = request.GET.get("severity", "").strip()
    query = request.GET.get("q", "").strip()

    errors = []
    if severity or query:
        qs = Error.objects.select_related("status", "developer", "user")
        if severity:
            qs = qs.filter(severity=severity)
        if query:
            qs = qs.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )
        errors = qs.order_by("id")

    return render(
        request,
        "errors/error_search.html",
        {
            "errors": errors,
            "severity": severity,
            "query": query,
        },
    )


def statistics(request):
    """Аналитическая страница со статистикой через aggregate() и annotate()."""
    summary = Error.objects.aggregate(
        total_errors=Count("id"),
        active_errors=Count(
            "id", filter=~Q(status__name__in=["Закрыта", "Исправлена"])
        ),
        critical_errors=Count(
            "id", filter=Q(severity=Severity.CRITICAL)
        ),
    )
    status_stats = (
        Status.objects
        .annotate(errors_count=Count("errors"))
        .order_by("id")
    )
    dev_stats = (
        Developer.objects
        .annotate(errors_count=Count("errors"))
        .order_by("-errors_count")
    )
    dev_summary = dev_stats.aggregate(
        avg_errors=Avg("errors_count"),
        max_errors=Max("errors_count"),
    )
    busy_devs = (
        Developer.objects
        .annotate(errors_count=Count("errors"))
        .filter(errors_count__gt=1)
        .order_by("-errors_count")
    )

    return render(
        request,
        "errors/statistics.html",
        {
            "summary": summary,
            "dev_summary": dev_summary,
            "status_stats": status_stats,
            "dev_stats": dev_stats,
            "busy_devs": busy_devs,
        },
    )
