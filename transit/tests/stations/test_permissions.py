from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from transit.models import Line, Station, LineStation

User = get_user_model()

# This testcase tests all urls related to stations for transit app.
# HTTP status codes used:
# - 200 = OK
# - 302 = Redirection Found
class TransitStationPermissionsTests(TestCase):
    def setUp(self):
        self.anon_client = self.client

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
            latitude=12.3,
            longitude=12.3
        )
        self.linestation = LineStation.objects.create(
                line=self.line,
                station=self.station,
                direction=LineStation.Direction.OUTBOUND,
                order=1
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
    # Pass criteria: Everyone can view station detail.
    def test_station_detail_accessible_to_all(self):
        url = reverse('transit:station_detail', args=[self.station.id])

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 200)
        self.assertTemplateUsed(resp_anon, 'transit/station_detail.html')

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
    # Pass criteria: Only admin can add station to line.
    #                Anon is redirected to login.
    #                Passenger and driver are redirected to line detail.
    def test_station_add_to_line_accessible_to_admin(self):
        url = reverse('transit:station_add_to_line', args=[self.line.id])

        form_data = {
            'name': 'Nova Stanica',
            'address': 'Nova Adresa',
            'latitude': '45.5611',
            'longitude': '18.6756',
            'direction': 'OUTBOUND',
            'order': '1',
        }

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger
        self.login_passenger()
        resp_pass = self.client.get(url)
        self.assertEqual(resp_pass.status_code, 302)
        self.assertRedirects(resp_pass, reverse('transit:line_detail', args=[self.line.id]))

        # driver
        self.login_driver()
        resp_driver = self.client.get(url)
        self.assertEqual(resp_driver.status_code, 302)
        self.assertRedirects(resp_driver, reverse('transit:line_detail', args=[self.line.id]))

        # admin GET
        self.login_admin()
        resp_admin_get = self.client.get(url)
        self.assertEqual(resp_admin_get.status_code, 200)
        self.assertTemplateUsed(resp_admin_get, 'transit/station_add_to_line_form.html')

        # admin POST
        initial_station_count = Station.objects.count()
        resp_admin_post = self.client.post(url, form_data, follow=True)
        self.assertRedirects(resp_admin_post, reverse('transit:line_detail', args=[self.line.id]))
        self.assertEqual(Station.objects.count(), initial_station_count + 1)
        self.assertTrue(Station.objects.filter(name='Nova Stanica').exists())

        new_station = Station.objects.get(name='Nova Stanica')
        self.assertTrue(
            LineStation.objects.filter(
                line=self.line,
                station=new_station,
                direction='OUTBOUND'
            ).exists()
        )

    # Test 3:
    # Pass criteria: Only admin can edit station.
    #                Anon is redirected to login.
    #                Passenger and driver are redirected to station detail.
    def test_station_edit_accessible_to_admin(self):
        url = reverse('transit:station_edit', args=[self.station.id])

        form_data = {
            'name': 'Editirana Stanica',
            'address': 'Editirana Adresa',
            'latitude': '45.5611',
            'longitude': '18.6756',
        }

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger
        self.login_passenger()
        resp_pass = self.client.get(url)
        self.assertEqual(resp_pass.status_code, 302)
        self.assertRedirects(resp_pass, reverse('transit:station_detail', args=[self.station.id]))

        # driver
        self.login_driver()
        resp_driver = self.client.get(url)
        self.assertEqual(resp_driver.status_code, 302)
        self.assertRedirects(resp_driver, reverse('transit:station_detail', args=[self.station.id]))

        # admin GET
        self.login_admin()
        resp_admin_get = self.client.get(url)
        self.assertEqual(resp_admin_get.status_code, 200)
        self.assertTemplateUsed(resp_admin_get, 'transit/station_form.html')

        # admin POST
        resp_admin_post = self.client.post(url, form_data, follow=True)
        self.assertRedirects(resp_admin_post, reverse('transit:station_detail', args=[self.station.id]))

        self.station.refresh_from_db()
        self.assertEqual(self.station.name, 'Editirana Stanica')
        self.assertEqual(self.station.address, 'Editirana Adresa')


    # Test 4:
    # Pass criteria: Only admin can delete station.
    #                Anon is redirected to login.
    #                Passenger and driver are redirected to station detail.
    #                After delete, redirect goes to line list.
    def test_station_delete_accessible_to_admin(self):
        url = reverse('transit:station_delete', args=[self.station.id])

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger GET
        self.login_passenger()
        resp_pass = self.client.get(url)
        self.assertRedirects(resp_pass, reverse('transit:station_detail', args=[self.station.id]))

        # driver GET
        self.login_driver()
        resp_driver = self.client.get(url)
        self.assertRedirects(resp_driver, reverse('transit:station_detail', args=[self.station.id]))

        # admin POST
        self.login_admin()
        resp_admin_post = self.client.post(url, {}, follow=True)
        self.assertRedirects(resp_admin_post, reverse('transit:line_list'))
        self.assertFalse(Station.objects.filter(id=self.station.id).exists())

    # Test 5:
    # Pass criteria: Only PASSENGER can toggle station favorite.
    #                Anon is redirected to login (because of @login_required)
    #                Driver and admin are redirected back (no favorite created)
    #                Passenger POST adds favorite, second POST removes it (toggle)
    def test_toggle_station_favorite(self):
        from transit.models import FavoriteStation
        url = reverse('transit:toggle_station_favorite', args=[self.station.id])

        # anon
        resp_anon = self.client.post(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # driver POST
        self.login_driver()
        self.client.post(url)
        self.assertFalse(FavoriteStation.objects.filter(user=self.driver, station=self.station).exists())

        # admin POST
        self.login_admin()
        self.client.post(url)
        self.assertFalse(FavoriteStation.objects.filter(user=self.admin, station=self.station).exists())

        # passenger POST (favorite)
        self.login_passenger()
        self.client.post(url)
        self.assertTrue(FavoriteStation.objects.filter(user=self.passenger, station=self.station).exists())

        # passenger POST (unfavorite))
        self.client.post(url)
        self.assertFalse(FavoriteStation.objects.filter(user=self.passenger, station=self.station).exists())


    # Test 6:
    # Pass criteria: Only admin can regenerate schedules.
    #                Anon is redirected to login.
    #                Passenger and driver are redirected to station detail.
    def test_regenerate_schedules_accessible_to_admin(self):
        url = reverse('transit:regenerate_schedules', args=[self.station.id])

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger
        self.login_passenger()
        resp_pass = self.client.get(url)
        self.assertEqual(resp_pass.status_code, 302)
        self.assertRedirects(resp_pass, reverse('transit:station_detail', args=[self.station.id]))

        # driver
        self.login_driver()
        resp_driver = self.client.get(url)
        self.assertEqual(resp_driver.status_code, 302)
        self.assertRedirects(resp_driver, reverse('transit:station_detail', args=[self.station.id]))

        # admin GET - dobije formu
        self.login_admin()
        resp_admin_get = self.client.get(url)
        self.assertEqual(resp_admin_get.status_code, 200)
        self.assertTemplateUsed(resp_admin_get, 'transit/regenerate_schedule_form.html')