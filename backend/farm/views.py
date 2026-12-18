from django.contrib.auth import authenticate, login, logout
from django.db import transaction
from django.middleware.csrf import get_token
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
import json
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import BasePermission
from rest_framework.response import Response
from .models import Field, Crop, Season, Harvest
from .serializers import HarvestSerializer


def role(user):
    if not user.is_authenticated:
        return None
    return user.groups.filter(name__in=["manager", "agronom"]).order_by("-name").values_list("name", flat=True).first()


class FarmMember(BasePermission):
    def has_permission(self, request, view):
        return bool(role(request.user))


@csrf_protect
@require_http_methods(["GET", "POST", "DELETE"])

def session(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            if not isinstance(data, dict) or not all(isinstance(data.get(k), str) for k in ("username", "password")):
                raise ValueError
        except ValueError:
            return JsonResponse({"detail": "Нужны логин и пароль."}, status=400)
        user = authenticate(request, username=data["username"], password=data["password"])
        if not user or not role(user):
            return JsonResponse({"detail": "Проверьте логин и пароль."}, status=403)
        login(request, user)
    elif request.method == "DELETE":
        logout(request)
    return JsonResponse({"role": role(request.user), "csrf": get_token(request)})


@api_view(["GET"])
@permission_classes([FarmMember])
def catalog(request):
    return Response({
        "fields": list(Field.objects.order_by("id").values()),
        "crops": list(Crop.objects.order_by("id").values()),
        "seasons": list(Season.objects.order_by("-year").values()),
    })


@api_view(["GET", "POST"])
@permission_classes([FarmMember])
def harvests(request):
    if request.method == "POST":
        with transaction.atomic():
            form = HarvestSerializer(data=request.data)
            form.is_valid(raise_exception=True)
            form.save()
            return Response(form.data, status=201)
    rows = Harvest.objects.select_related("field", "crop", "season").order_by("-season__year", "field_id")
    for key in ["field", "season", "crop"]:
        value = request.query_params.get(key)
        if value:
            if not value.isascii() or not value.isdigit() or len(value) > 9:
                return Response({"detail": "Неверный код фильтра."}, status=400)
            rows = rows.filter(**{key + "_id": value})
    return Response(HarvestSerializer(rows, many=True).data)
