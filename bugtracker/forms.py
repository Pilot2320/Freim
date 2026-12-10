"""Формы Django для фильтрации, создания и редактирования ошибок (ПР11)."""

from django import forms

from .models import Developer, Error, Priority, Severity, Status


class ErrorFilterForm(forms.Form):
    """Форма фильтрации, поиска и сортировки списка ошибок (GET)."""

    SORT_CHOICES = [
        ("id", "ID (возр.)"),
        ("-id", "ID (убыв.)"),
        ("title", "Заголовку"),
        ("severity", "Серьезности"),
        ("priority", "Приоритету"),
        ("status", "Статусу"),
        ("developer", "Разработчику"),
    ]

    q = forms.CharField(
        required=False,
        label="Поиск",
        widget=forms.TextInput(
            attrs={
                "class": "form-control form-control-sm",
                "placeholder": "Заголовок или текст...",
            }
        ),
    )
    status = forms.ModelChoiceField(
        queryset=Status.objects.order_by("id"),
        required=False,
        empty_label="Все статусы",
        label="Статус",
        widget=forms.Select(
            attrs={"class": "form-select form-select-sm"}
        ),
    )
    developer = forms.ModelChoiceField(
        queryset=Developer.objects.order_by("name"),
        required=False,
        empty_label="Все разработчики",
        label="Разработчик",
        widget=forms.Select(
            attrs={"class": "form-select form-select-sm"}
        ),
    )
    severity = forms.ChoiceField(
        choices=[("", "Любая")] + list(Severity.choices),
        required=False,
        label="Серьезность",
        widget=forms.Select(
            attrs={"class": "form-select form-select-sm"}
        ),
    )
    priority = forms.ChoiceField(
        choices=[("", "Любой")] + list(Priority.choices),
        required=False,
        label="Приоритет",
        widget=forms.Select(
            attrs={"class": "form-select form-select-sm"}
        ),
    )
    sort = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        label="Сортировать по",
        widget=forms.Select(
            attrs={"class": "form-select form-select-sm"}
        ),
    )


class ErrorForm(forms.ModelForm):
    """Форма создания и редактирования ошибки на основе модели Error."""

    class Meta:
        model = Error
        fields = (
            "title",
            "description",
            "severity",
            "priority",
            "status",
            "developer",
            "screenshot",
        )
        labels = {
            "title": "Заголовок ошибки",
            "description": "Подробное описание",
            "severity": "Уровень серьезности",
            "priority": "Приоритет устранения",
            "status": "Статус",
            "developer": "Ответственный разработчик",
            "screenshot": "Скриншот ошибки",
        }
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Например: Ошибка 500 при оплате",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Опишите шаги воспроизведения...",
                }
            ),
            "severity": forms.Select(attrs={"class": "form-select"}),
            "priority": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "developer": forms.Select(attrs={"class": "form-select"}),
            "screenshot": forms.ClearableFileInput(
                attrs={"class": "form-control"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk and not self.initial.get("status"):
            default_status = Status.objects.filter(name="Новая").first()
            if default_status:
                self.initial["status"] = default_status.pk

    def clean_title(self):
        """Проверка длины и уникальности среди активных ошибок."""
        title = self.cleaned_data.get("title", "").strip()
        if len(title) < 5:
            raise forms.ValidationError(
                "Заголовок ошибки должен содержать не менее 5 символов."
            )
        duplicate_qs = Error.objects.active()
        if self.instance.pk:
            duplicate_qs = duplicate_qs.exclude(pk=self.instance.pk)
        title_cf = title.casefold()
        has_duplicate = any(
            existing.casefold() == title_cf
            for existing in duplicate_qs.values_list("title", flat=True)
        )
        if has_duplicate:
            raise forms.ValidationError(
                "Активная ошибка с таким заголовком уже зарегистрирована."
            )
        return title

    def clean_description(self):
        """Проверка минимальной информативности описания."""
        description = self.cleaned_data.get("description", "").strip()
        if len(description) < 10:
            raise forms.ValidationError(
                "Описание должно содержать не менее 10 символов."
            )
        return description

    def clean(self):
        """Кросс-полевая бизнес-проверка совместимости параметров."""
        cleaned_data = super().clean()
        severity = cleaned_data.get("severity")
        priority = cleaned_data.get("priority")
        if severity == Severity.CRITICAL and priority == Priority.LOW:
            raise forms.ValidationError(
                "Критическая ошибка не может иметь низкий приоритет."
            )
        return cleaned_data
