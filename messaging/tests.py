from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from connections.models import ConnectionRequest
from startups.models import Startup


class PermissionTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", "alice@example.com", "pass12345!")
        self.bob = User.objects.create_user("bob", "bob@example.com", "pass12345!")
        self.carol = User.objects.create_user("carol", "carol@example.com", "pass12345!")
        ConnectionRequest.objects.create(
            sender=self.alice, receiver=self.bob, message="hi",
            status=ConnectionRequest.ACCEPTED,
        )
        self.startup = Startup.objects.create(
            owner=self.alice, name="Acme", tagline="t", description="d",
            sector="technology", stage="idea",
        )

    def test_connected_users_can_open_chat(self):
        self.client.login(username="alice", password="pass12345!")
        self.assertEqual(self.client.get(reverse("thread", args=["bob"])).status_code, 200)

    def test_unconnected_users_get_403(self):
        self.client.login(username="carol", password="pass12345!")
        self.assertEqual(self.client.get(reverse("thread", args=["alice"])).status_code, 403)

    def test_non_owner_cannot_edit_startup(self):
        self.client.login(username="bob", password="pass12345!")
        resp = self.client.get(reverse("startup_edit", args=[self.startup.pk]))
        self.assertEqual(resp.status_code, 403)

    def test_hidden_startup_returns_404_to_visitors(self):
        self.startup.is_hidden = True
        self.startup.save()
        resp = self.client.get(reverse("startup_detail", args=[self.startup.pk]))
        self.assertEqual(resp.status_code, 404)

    def test_dashboard_is_staff_only(self):
        self.client.login(username="alice", password="pass12345!")
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 403)
