"""Общие утилиты и примеси (mixins) проекта Freim (ПР13)."""


class DataMixin:
    """Примесь для унификации заголовков страниц, пагинации и контекста."""

    title_page = None
    paginate_by = 5
    extra_context = {}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.title_page:
            self.extra_context = {
                **(self.extra_context or {}),
                "title": self.title_page,
            }

    def get_mixin_context(self, context, **kwargs):
        """Добавляет заголовок и произвольные ключи в контекст шаблона."""
        if self.title_page and "title" not in kwargs:
            context["title"] = self.title_page
        context.update(kwargs)
        return context
