"""Перенос данных из SQL-скриптов (schema.sql, seed.sql) в Django ORM."""

import os
from pathlib import Path
import sqlite3
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "freim_project.settings")

import django  # noqa: E402
django.setup()

from django.contrib.auth.hashers import make_password  # noqa: E402
from django.db import transaction  # noqa: E402
from bugtracker.models import Developer, Error, Status, User  # noqa: E402

SCHEMA_SQL = BASE_DIR / "sql" / "schema.sql"
SEED_SQL = BASE_DIR / "sql" / "seed.sql"


def main():
    """Загружает SQL-схему и данные в память, затем переносит в Django ORM."""
    if not SCHEMA_SQL.exists() or not SEED_SQL.exists():
        raise FileNotFoundError(
            "SQL-файлы не найдены в каталоге sql/ (schema.sql, seed.sql)"
        )

    with sqlite3.connect(":memory:") as connection:
        connection.row_factory = sqlite3.Row
        connection.executescript(SCHEMA_SQL.read_text(encoding="utf-8"))
        connection.executescript(SEED_SQL.read_text(encoding="utf-8"))

        users = connection.execute(
            "SELECT id, name, email FROM users ORDER BY id"
        ).fetchall()
        developers = connection.execute(
            "SELECT id, name, specialization FROM developers ORDER BY id"
        ).fetchall()
        statuses = connection.execute(
            "SELECT id, name FROM statuses ORDER BY id"
        ).fetchall()
        errors = connection.execute(
            """
            SELECT id, title, description, severity, priority,
                   status_id, user_id, developer_id
            FROM errors
            ORDER BY id
            """
        ).fetchall()

    with transaction.atomic():
        for row in users:
            user_obj, created = User.objects.update_or_create(
                pk=row["id"],
                defaults={
                    "username": f"user{row['id']}",
                    "name": row["name"],
                    "email": row["email"],
                },
            )
            if created and not user_obj.password:
                user_obj.password = make_password("freim_user_pass")
                user_obj.save(update_fields=["password"])

        for row in developers:
            Developer.objects.update_or_create(
                pk=row["id"],
                defaults={
                    "name": row["name"],
                    "specialization": row["specialization"],
                },
            )

        for row in statuses:
            Status.objects.update_or_create(
                pk=row["id"],
                defaults={"name": row["name"]},
            )

        for row in errors:
            Error.objects.update_or_create(
                pk=row["id"],
                defaults={
                    "title": row["title"],
                    "description": row["description"],
                    "severity": row["severity"],
                    "priority": row["priority"],
                    "status_id": row["status_id"],
                    "user_id": row["user_id"],
                    "developer_id": row["developer_id"],
                },
            )

    print("Перенос данных из SQL в Django ORM завершён.")
    print(f"Пользователей: {User.objects.count()}")
    print(f"Разработчиков: {Developer.objects.count()}")
    print(f"Статусов: {Status.objects.count()}")
    print(f"Ошибок: {Error.objects.count()}")


if __name__ == "__main__":
    main()
