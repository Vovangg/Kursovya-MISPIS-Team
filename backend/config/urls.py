from django.urls import path
from farm import views

urlpatterns = [
    path("api/session/", views.session),
    path("api/catalog/", views.catalog),
    path("api/harvests/", views.harvests),
]

from farm.reports import summary

urlpatterns.append(path("api/summary/", summary))

from farm.seasons import close

urlpatterns.append(path("api/seasons/<int:pk>/close/", close))
