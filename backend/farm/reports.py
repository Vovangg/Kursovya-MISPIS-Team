from django.db.models import Sum
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import Harvest, yield_per_ha
from .views import FarmMember


@api_view(["GET"])
@permission_classes([FarmMember])
def summary(request):
    totals = (Harvest.objects.values("season__year", "crop_id", "crop__name")
              .annotate(total_area=Sum("area"), total_mass=Sum("mass"))
              .order_by("season__year", "crop_id"))
    return Response([{
        "year": row["season__year"], "crop": row["crop_id"], "crop_name": row["crop__name"],
        "area": row["total_area"], "mass": row["total_mass"],
        "rate": yield_per_ha(row["total_mass"], row["total_area"]),
    } for row in totals])
