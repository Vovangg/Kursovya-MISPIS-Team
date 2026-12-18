from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import Season
from .views import FarmMember, role


@api_view(["POST"])
@permission_classes([FarmMember])
def close(request, pk):
    if role(request.user) != "manager":
        return Response({"detail": "Только руководитель может закрыть сезон."}, status=403)
    with transaction.atomic():
        season = get_object_or_404(Season, pk=pk)
        if season.closed:
            return Response({"detail": "Сезон уже закрыт."}, status=409)
        if not season.harvest_set.exists():
            return Response({"detail": "В сезоне ещё нет записей."}, status=400)
        season.closed = True
        season.save(update_fields=["closed"])
        return Response({"year": season.year, "closed": True})
