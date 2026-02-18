from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.utils import timezone
from transit.models import Line, InfoPanel

User = get_user_model()


# This testcase tests all urls related to info panel for transit app.
# HTTP status codes used:
# - 200 = OK
# - 302 = Redirection Found
class TransitInfoPanelPermissionsTests(TestCase):
    def setUp(self):
        self.passenger = User.objects.create_user(
            username="passenger",
            email="passenger@test.com",
            password="asdfasdf.1",
            role="PASSENGER",
        )
        self.driver = User.objects.create_user(
            username="driver",
            email="driver@test.com",
            password="asdfasdf.1",
            role="DRIVER",
        )
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@test.com",
            password="asdfasdf.1",
            role="ADMIN",
        )

        self.line = Line.objects.create(number="1", name="Line 1")

        self.info = InfoPanel.objects.create(
            title="Test Obavijest",
            description="Test opis",
            info_type="INFO",
            priority="MEDIUM",
            is_active=True,
            start_date=timezone.now(),
            created_by=self.admin,
        )

    def login_passenger(self):
        self.client.logout()
        self.client.login(username="passenger", password="asdfasdf.1")

    def login_driver(self):
        self.client.logout()
        self.client.login(username="driver", password="asdfasdf.1")

    def login_admin(self):
        self.client.logout()
        self.client.login(username="admin", password="asdfasdf.1")


    # Test 1:
    # Pass criteria: Everyone can view info panel.
    def test_info_panel_accessible_to_all(self):
        url = reverse('transit:info_panel')

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 200)
        self.assertTemplateUsed(resp_anon, 'transit/info_panel.html')

        # passenger
        self.login_passenger()
        resp_pass = self.client.get(url)
        self.assertEqual(resp_pass.status_code, 200)

        # driver
        self.login_driver()
        resp_driver = self.client.get(url)
        self.assertEqual(resp_driver.status_code, 200)

        # admin
        self.login_admin()
        resp_admin = self.client.get(url)
        self.assertEqual(resp_admin.status_code, 200)


    # Test 2:
    # Pass criteria: Only admin can create info panel entry.
    #                Anon is redirected to login (because of @login_required)
    #                Passenger and driver are redirected to info_panel.
    def test_info_create_accessible_to_admin(self):
        url = reverse('transit:info_create')

        form_data = {
            'title': 'Nova Obavijest',
            'description': 'Novi opis',
            'info_type': 'INFO',
            'priority': 'MEDIUM',
            'is_active': 'on',
            'start_date': '2026-01-01 00:00:00',
        }

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger
        self.login_passenger()
        resp_pass = self.client.get(url)
        self.assertEqual(resp_pass.status_code, 302)
        self.assertRedirects(resp_pass, reverse('transit:info_panel'))

        # driver
        self.login_driver()
        resp_driver = self.client.get(url)
        self.assertEqual(resp_driver.status_code, 302)
        self.assertRedirects(resp_driver, reverse('transit:info_panel'))

        # admin GET
        self.login_admin()
        resp_admin_get = self.client.get(url)
        self.assertEqual(resp_admin_get.status_code, 200)
        self.assertTemplateUsed(resp_admin_get, 'transit/info_form.html')

        # admin POST
        initial_count = InfoPanel.objects.count()
        resp_admin_post = self.client.post(url, form_data, follow=True)
        self.assertRedirects(resp_admin_post, reverse('transit:info_panel'))
        self.assertEqual(InfoPanel.objects.count(), initial_count + 1)
        self.assertTrue(InfoPanel.objects.filter(title='Nova Obavijest').exists())

        new_info = InfoPanel.objects.get(title='Nova Obavijest')
        self.assertEqual(new_info.created_by, self.admin)  # provjeri da je admin autor


    # Test 3:
    # Pass criteria: Only admin can delete info panel entry.
    #                Anon is redirected to login (because of @login_required)
    #                Passenger and driver are redirected to info_panel.
    #                GET also redirects to info_panel (no confirmation page)
    def test_info_delete_accessible_to_admin(self):
        url = reverse('transit:info_delete', args=[self.info.id])

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger GET
        self.login_passenger()
        resp_pass = self.client.get(url)
        self.assertRedirects(resp_pass, reverse('transit:info_panel'))
        self.assertTrue(InfoPanel.objects.filter(id=self.info.id).exists())

        # driver GET
        self.login_driver()
        resp_driver = self.client.get(url)
        self.assertRedirects(resp_driver, reverse('transit:info_panel'))
        self.assertTrue(InfoPanel.objects.filter(id=self.info.id).exists())

        # admin GET
        self.login_admin()
        resp_admin_get = self.client.get(url)
        self.assertRedirects(resp_admin_get, reverse('transit:info_panel'))
        self.assertTrue(InfoPanel.objects.filter(id=self.info.id).exists())

        # admin POST
        resp_admin_post = self.client.post(url, {}, follow=True)
        self.assertRedirects(resp_admin_post, reverse('transit:info_panel'))
        self.assertFalse(InfoPanel.objects.filter(id=self.info.id).exists())
