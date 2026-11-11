"""Представления для работы с ошибками через Django ORM и Forms (ПР9–ПР11)."""

from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ErrorFilterForm, ErrorForm
from .models import Developer, Error, Status


def error_list(request):
    """Список ошибок с фильтрацией через ErrorFilterForm и пагинацией."""
    form = ErrorFilterForm(request.GET or None)
    errors_qs = Error.objects.select_related("status", "developer", "user")

    sort_fields = {
        "id": "id",
        "-id": "-id",
        "title": "title",
        "severity": "severity",
        "priority": "priority",
        "status": "status__name",
        "developer": "developer__name",
    }
    sort = "id"

    if form.is_bound:
        if form.is_valid():
            data = form.cleaned_data
        else:
            data = getattr(form, "cleaned_data", {})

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

    sort_field = sort_fields.get(sort, "id")
    errors_qs = errors_qs.order_by(sort_field)

    paginator = Paginator(errors_qs, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "form": form,
        "errors": page_obj,
        "page_obj": page_obj,
        "total_count": errors_qs.count(),
    }
    return render(request, "errors/error_list.html", context)


def error_detail(request, error_id: int):
    """Карточка отдельной ошибки, полученная через get_object_or_404."""
    error = get_object_or_404(
        Error.objects.select_related("status", "developer", "user"),
        pk=error_id,
    )
    return render(
        request,
        "errors/error_detail.html",
        {"error": error},
    )


def error_create(request):
    """Создание новой ошибки через форму ModelForm."""
    if request.method == "POST":
        form = ErrorForm(request.POST, request.FILES)
        if form.is_valid():
            error = form.save()
            return redirect(error.get_absolute_url())
    else:
        form = ErrorForm()

    return render(
        request,
        "errors/error_form.html",
        {"form": form, "is_edit": False},
    )


def error_update(request, error_id: int):
    """Редактирование существующей ошибки через ModelForm."""
    error = get_object_or_404(Error, pk=error_id)
    if request.method == "POST":
        form = ErrorForm(request.POST, request.FILES, instance=error)
        if form.is_valid():
            updated = form.save()
            return redirect(updated.get_absolute_url())
    else:
        form = ErrorForm(instance=error)

    return render(
        request,
        "errors/error_form.html",
        {"form": form, "error": error, "is_edit": True},
    )


@require_POST
def error_close(request, error_id: int):
    """Закрытие активной ошибки через POST-запрос без удаления."""
    error = get_object_or_404(Error.objects.active(), pk=error_id)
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
    """Аналитическая страница со статистикой через annotate() и Count()."""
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
            "status_stats": status_stats,
            "dev_stats": dev_stats,
            "busy_devs": busy_devs,
        },
    )
