from decimal import Decimal
from rest_framework import serializers
from .models import Harvest


class HarvestSerializer(serializers.ModelSerializer):
    area = serializers.DecimalField(max_digits=9, decimal_places=2, min_value=Decimal("0.01"))
    mass = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal("0"))
    rate = serializers.DecimalField(max_digits=15, decimal_places=2, read_only=True)
    field_name = serializers.CharField(source="field.name", read_only=True)
    crop_name = serializers.CharField(source="crop.name", read_only=True)
    year = serializers.IntegerField(source="season.year", read_only=True)

    class Meta:
        model = Harvest
        fields = ["id", "field", "crop", "season", "area", "mass", "rate", "field_name", "crop_name", "year"]
        validators = []

    def validate(self, attrs):
        if attrs["season"].closed:
            raise serializers.ValidationError("Сезон закрыт. Вносить записи нельзя.")
        if attrs["area"] > attrs["field"].area:
            raise serializers.ValidationError({"area": "Убранная площадь превышает площадь поля."})
        if Harvest.objects.filter(field=attrs["field"], season=attrs["season"]).exists():
            raise serializers.ValidationError("Для этого поля уже есть запись в выбранном сезоне.")
        return attrs
