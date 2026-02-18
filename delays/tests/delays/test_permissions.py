from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.utils import timezone
from transit.models import Line, Station
from delays.models import Delay

User = get_user_model()


# This testcase tests all urls related to delays app.
# HTTP status codes used:
# - 200 = OK
# - 302 = Redirection Found
class DelayPermissionsTests(TestCase):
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
        self.station = Station.objects.create(
            name="Station 1",
            address="Address 1",
            latitude=45.0,
            longitude=18.0,
        )

        # delay created by driver
        self.delay = Delay.objects.create(
            line=self.line,
            reported_by=self.driver,
            delay_type="MINOR",
            delay_minutes=5,
            description="Test kašnjenje",
            resolved=False,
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
    # Pass criteria: Everyone can view delay list.
    def test_delay_list_accessible_to_all(self):
        url = reverse('delays:list')

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 200)
        self.assertTemplateUsed(resp_anon, 'delays/list.html')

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
    # Pass criteria: Everyone can view chat.
    def test_chat_accessible_to_all(self):
        url = reverse('delays:chat')

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 200)
        self.assertTemplateUsed(resp_anon, 'delays/chat.html')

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


    # Test 3:
    # Pass criteria: Only DRIVER and ADMIN can create delay.
    #                Anon is redirected to login (because of @login_required)
    #                Passenger is redirected to delay list.
    def test_delay_create_accessible_to_driver_and_admin(self):
        url = reverse('delays:create')

        form_data = {
            'line': self.line.id,
            'delay_type': 'MINOR',
            'delay_minutes': 10,
            'description': 'Test opis kašnjenja',
        }

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger
        self.login_passenger()
        resp_pass_get = self.client.get(url)
        self.assertEqual(resp_pass_get.status_code, 302)
        self.assertRedirects(resp_pass_get, reverse('delays:list'))

        resp_pass_post = self.client.post(url, form_data)
        self.assertRedirects(resp_pass_post, reverse('delays:list'))
        self.assertEqual(Delay.objects.count(), 1)

        # driver GET
        self.login_driver()
        resp_driver_get = self.client.get(url)
        self.assertEqual(resp_driver_get.status_code, 200)
        self.assertTemplateUsed(resp_driver_get, 'delays/form.html')

        # driver POST
        initial_count = Delay.objects.count()
        resp_driver_post = self.client.post(url, form_data, follow=True)
        self.assertRedirects(resp_driver_post, reverse('delays:list'))
        self.assertEqual(Delay.objects.count(), initial_count + 1)

        new_delay = Delay.objects.filter(description='Test opis kašnjenja').first()
        self.assertIsNotNone(new_delay)
        self.assertEqual(new_delay.reported_by, self.driver)

        # admin GET
        self.login_admin()
        resp_admin_get = self.client.get(url)
        self.assertEqual(resp_admin_get.status_code, 200)

        # admin POST
        initial_count = Delay.objects.count()
        resp_admin_post = self.client.post(url, form_data, follow=True)
        self.assertRedirects(resp_admin_post, reverse('delays:list'))
        self.assertEqual(Delay.objects.count(), initial_count + 1)


    # Test 4:
    # Pass criteria: ADMIN can resolve any delay.
    #                DRIVER can only resolve delays they reported.
    #                Anon is redirected to login (because of @login_required)
    #                Passenger is redirected to delay list.
    def test_resolve_delay_permissions(self):
        url = reverse('delays:resolve', args=[self.delay.id])

        # anon
        resp_anon = self.client.post(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger POST
        self.login_passenger()
        resp_pass = self.client.post(url, {})
        self.assertRedirects(resp_pass, reverse('delays:list'))
        self.delay.refresh_from_db()
        self.assertFalse(self.delay.resolved)

        # driver (non-owner)
        other_driver = User.objects.create_user(
            username="other_driver",
            email="other@test.com",
            password="asdfasdf.1",
            role="DRIVER",
        )
        self.client.logout()
        self.client.login(username="other_driver", password="asdfasdf.1")
        resp_other_driver = self.client.post(url, {})
        self.assertRedirects(resp_other_driver, reverse('delays:list'))
        self.delay.refresh_from_db()
        self.assertFalse(self.delay.resolved)

        # driver (owner)
        self.login_driver()
        resp_driver = self.client.post(url, {}, follow=True)
        self.assertRedirects(resp_driver, reverse('delays:list'))
        self.delay.refresh_from_db()
        self.assertTrue(self.delay.resolved)
        self.assertIsNotNone(self.delay.resolved_at)
