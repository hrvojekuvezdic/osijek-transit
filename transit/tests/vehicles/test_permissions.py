from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from transit.models import Line, Station, LineStation, Vehicle

User = get_user_model()


# This testcase tests all urls related to vehicles for transit app.
# HTTP status codes used:
# - 200 = OK
# - 302 = Redirection Found
class TransitVehiclePermissionsTests(TestCase):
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
        self.vehicle = Vehicle.objects.create(
            vehicle_id="T-101",
            line=self.line,
            status="ACTIVE",
            current_direction="OUTBOUND",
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
    # Pass criteria: Only DRIVER can access vehicle_assign.
    #                Anon is redirected to login.
    #                Passenger and admin are redirected to home.
    def test_vehicle_assign_accessible_to_driver_only(self):
        url = reverse('transit:vehicle_assign')

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger
        self.login_passenger()
        resp_pass = self.client.get(url)
        self.assertEqual(resp_pass.status_code, 302)
        self.assertRedirects(resp_pass, reverse('home:home'))

        # admin
        self.login_admin()
        resp_admin = self.client.get(url)
        self.assertEqual(resp_admin.status_code, 302)
        self.assertRedirects(resp_admin, reverse('home:home'))

        # driver GET
        self.login_driver()
        resp_driver = self.client.get(url)
        self.assertEqual(resp_driver.status_code, 200)
        self.assertTemplateUsed(resp_driver, 'transit/vehicle_assign.html')


    # Test 2:
    # Pass criteria: Driver can assign and release a vehicle.
    def test_vehicle_assign_and_release(self):
        url = reverse('transit:vehicle_assign')
        self.login_driver()

        # POST assign
        resp_assign = self.client.post(url, {'vehicle': self.vehicle.pk}, follow=True)
        self.assertRedirects(resp_assign, url)

        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.driver, self.driver)
        self.assertEqual(self.vehicle.status, 'ACTIVE')
        self.assertIsNotNone(self.vehicle.driver_assigned_at)

        # POST release
        resp_release = self.client.post(url, {'release': '1'}, follow=True)
        self.assertRedirects(resp_release, url)

        self.vehicle.refresh_from_db()
        self.assertIsNone(self.vehicle.driver)
        self.assertIsNone(self.vehicle.driver_assigned_at)


    # Test 3:
    # Pass criteria: Only DRIVER and ADMIN can view vehicle list.
    #                Anon is redirected to login.
    #                Passenger is redirected to home.
    def test_vehicle_list_accessible_to_driver_and_admin(self):
        url = reverse('transit:vehicle_list')

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger
        self.login_passenger()
        resp_pass = self.client.get(url)
        self.assertEqual(resp_pass.status_code, 302)
        self.assertRedirects(resp_pass, reverse('home:home'))

        # driver
        self.login_driver()
        resp_driver = self.client.get(url)
        self.assertEqual(resp_driver.status_code, 200)
        self.assertTemplateUsed(resp_driver, 'transit/vehicle_list.html')

        # admin
        self.login_admin()
        resp_admin = self.client.get(url)
        self.assertEqual(resp_admin.status_code, 200)
        self.assertTemplateUsed(resp_admin, 'transit/vehicle_list.html')


    # Test 4:
    # Pass criteria: Only ADMIN can create a vehicle.
    #                Anon is redirected to login.
    #                Passenger and driver are redirected to home.
    def test_vehicle_create_accessible_to_admin_only(self):
        url = reverse('transit:vehicle_create')

        form_data = {
            'vehicle_id': 'T-999',
            'line': self.line.pk,
            'status': 'ACTIVE',
            'current_direction': 'OUTBOUND',
        }

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger
        self.login_passenger()
        resp_pass = self.client.get(url)
        self.assertEqual(resp_pass.status_code, 302)
        self.assertRedirects(resp_pass, reverse('home:home'))

        # driver
        self.login_driver()
        resp_driver = self.client.get(url)
        self.assertEqual(resp_driver.status_code, 302)
        self.assertRedirects(resp_driver, reverse('home:home'))

        # admin GET
        self.login_admin()
        resp_admin_get = self.client.get(url)
        self.assertEqual(resp_admin_get.status_code, 200)
        self.assertTemplateUsed(resp_admin_get, 'transit/vehicle_form.html')

        # admin POST
        initial_count = Vehicle.objects.count()
        resp_admin_post = self.client.post(url, form_data, follow=True)
        self.assertRedirects(resp_admin_post, reverse('transit:vehicle_list'))
        self.assertEqual(Vehicle.objects.count(), initial_count + 1)
        self.assertTrue(Vehicle.objects.filter(vehicle_id='T-999').exists())


    # Test 5:
    # Pass criteria: Only ADMIN can delete a vehicle.
    #                Anon is redirected to login.
    #                Passenger and driver are redirected to home.
    #                After delete, vehicle no longer exists in DB.
    def test_vehicle_delete_accessible_to_admin_only(self):
        url = reverse('transit:vehicle_delete', args=[self.vehicle.pk])

        # anon
        resp_anon = self.client.post(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger
        self.login_passenger()
        resp_pass = self.client.post(url)
        self.assertEqual(resp_pass.status_code, 302)
        self.assertRedirects(resp_pass, reverse('home:home'))
        self.assertTrue(Vehicle.objects.filter(pk=self.vehicle.pk).exists())

        # driver
        self.login_driver()
        resp_driver = self.client.post(url)
        self.assertEqual(resp_driver.status_code, 302)
        self.assertRedirects(resp_driver, reverse('home:home'))
        self.assertTrue(Vehicle.objects.filter(pk=self.vehicle.pk).exists())

        # admin POST
        self.login_admin()
        resp_admin = self.client.post(url, follow=True)
        self.assertRedirects(resp_admin, reverse('transit:vehicle_list'))
        self.assertFalse(Vehicle.objects.filter(pk=self.vehicle.pk).exists())
