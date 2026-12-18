import json
import secrets
from django.conf import settings
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from django.db import transaction
from farm.models import Field, Crop, Season, Harvest


class Command(BaseCommand):
    help = "Загрузить учебное хозяйство без перезаписи имеющихся результатов"

    @transaction.atomic
    def handle(self, *args, **kwargs):
        data = json.loads((settings.BASE_DIR / "harvest.json").read_text(encoding="utf-8"))
        for item in data["fields"]:
            Field.objects.get_or_create(id=item["field_id"], defaults={
                "name": item["name"], "area": item["area_ha"]})
        for item in data["crops"]:
            Crop.objects.get_or_create(id=item["crop_id"], defaults={"name": item["name"]})
        for year in range(2023, 2027):
            Season.objects.get_or_create(year=year, defaults={"closed": year < 2026})
        for row in data["harvests"]:
            Harvest.objects.get_or_create(
                field_id=row["field_id"], season=Season.objects.get(year=row["year"]),
                defaults={"crop_id": row["crop_id"], "area": row["harvested_ha"], "mass": row["mass_c"]})
        for role in ["agronom", "manager"]:
            group, _ = Group.objects.get_or_create(name=role)
            if not User.objects.filter(username=role).exists():
                password = secrets.token_urlsafe(10)
                user = User.objects.create_user(username=role, password=password)
                user.groups.add(group)
                self.stdout.write(f"{role}  {password}")
        self.stdout.write("Данные готовы. Пароли печатаются только для новых пользователей.")
