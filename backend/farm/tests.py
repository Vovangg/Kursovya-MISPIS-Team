import secrets
from io import StringIO
from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Harvest, Season


class FarmTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())
        cls.season = Season.objects.get(year=2026)
        cls.agronom = User.objects.get(username="agronom")
        cls.manager = User.objects.get(username="manager")
        cls.payload = dict(season=cls.season.pk, field=1, crop=1, area="10", mass="320")

    def setUp(self):
        self.api = APIClient()
        self.api.force_authenticate(self.agronom)

    def send(self, **changes):
        return self.api.post("/api/harvests/", {**self.payload, **changes}, format="json")

    def close(self):
        return self.api.post(f"/api/seasons/{self.season.pk}/close/")

    def test_seed_twice(self):
        call_command("seed_demo", stdout=StringIO())
        self.assertEqual(Harvest.objects.count(), 12)

    def test_no_anonymous_access(self):
        for url in ("catalog", "harvests", "summary"):
            self.assertEqual(APIClient().get(f"/api/{url}/").status_code, 403)

    def test_session_and_csrf(self):
        c = APIClient(enforce_csrf_checks=True)
        url = "/api/session/"
        login = {"username": "agronom", "password": secrets.token_urlsafe(12)}
        self.agronom.set_password(login["password"])
        self.agronom.save()
        self.assertEqual(c.post(url, login, format="json").status_code, 403)
        token = c.get(url).json()["csrf"]
        s = c.post(url, login, format="json", HTTP_X_CSRFTOKEN=token)
        self.assertEqual(s.json()["role"], "agronom")
        self.assertEqual(c.post("/api/harvests/", self.payload, format="json").status_code, 403)
        self.assertIsNone(c.delete(url, HTTP_X_CSRFTOKEN=s.json()["csrf"]).json()["role"])

    def test_create_and_filter(self):
        res = self.send()
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["rate"], "32.00")
        rows = self.api.get("/api/harvests/?field=1&crop=1").data
        self.assertEqual([x["year"] for x in rows], [2026, 2025, 2023])

    def test_limits(self):
        for values in ({"area": 0}, {"mass": -1}, {"area": 11}, {"crop": 999}, {"area": "1.111"}):
            self.assertEqual(self.send(**values).status_code, 400)
        self.assertEqual(self.send(mass=0).data["rate"], "0.00")

    def test_duplicate(self):
        self.send()
        self.assertEqual(self.send(crop=2).status_code, 400)
        self.assertEqual(self.season.harvest_set.count(), 1)

    def test_summary(self):
        rows = self.api.get("/api/summary/").data
        self.assertEqual([float(r["rate"]) for r in rows], [27.5, 23.11, 28, 24.5, 29, 25])

    def test_agronom_cannot_close(self):
        self.send()
        self.assertEqual(self.close().status_code, 403)
        self.assertFalse(Season.objects.get(year=2026).closed)

    def test_close_empty(self):
        self.api.force_authenticate(self.manager)
        self.assertEqual(self.close().status_code, 400)

    def test_close_and_reject_new_entry(self):
        self.send()
        self.api.force_authenticate(self.manager)
        self.assertEqual(self.close().status_code, 200)
        self.assertEqual(self.close().status_code, 409)
        self.api.force_authenticate(self.agronom)
        self.assertEqual(self.send(field=2).status_code, 400)
