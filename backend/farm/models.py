from decimal import Decimal, ROUND_HALF_UP
from django.db import models
from django.core.exceptions import ValidationError


def yield_per_ha(mass, area):
    return (mass / area).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class Field(models.Model):
    name = models.CharField(max_length=80, unique=True)
    area = models.DecimalField(max_digits=9, decimal_places=2)

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(area__gt=0), name="positive_field")]


class Crop(models.Model):
    name = models.CharField(max_length=80, unique=True)


class Season(models.Model):
    year = models.PositiveSmallIntegerField(unique=True)
    closed = models.BooleanField(default=False)


class Harvest(models.Model):
    field = models.ForeignKey(Field, on_delete=models.PROTECT)
    crop = models.ForeignKey(Crop, on_delete=models.PROTECT)
    season = models.ForeignKey(Season, on_delete=models.PROTECT)
    area = models.DecimalField(max_digits=9, decimal_places=2)
    mass = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["field", "season"], name="one_harvest"),
            models.CheckConstraint(condition=models.Q(area__gt=0), name="positive_area"),
            models.CheckConstraint(condition=models.Q(mass__gte=0), name="nonnegative_mass"),
        ]

    def clean(self):
        if self.field_id and self.area is not None and self.area > self.field.area:
            raise ValidationError({"area": "Убранная площадь превышает площадь поля."})

    @property
    def rate(self):
        return yield_per_ha(self.mass, self.area)
