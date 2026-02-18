from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from transit.models import Line, Station

User = get_user_model()

# This testcase tests all urls related to lines for transit app.
# HTTP status codes used:
# - 200 = OK
# - 302 = Redirection Found
class TransitLinePermissionsTests(TestCase):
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
    # Pass criteria: Everyone can view line list.
    def test_line_list_accessible_to_all(self):
        url = reverse('transit:line_list')

        # anon
        resp_anon = self.anon_client.get(url)
        self.assertEqual(resp_anon.status_code, 200)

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
    # Pass criteria: Everyone can view line detail.
    def test_line_detail_accessible_to_all(self):
        url = reverse('transit:line_detail', args=[self.line.id])

        # anon
        resp_anon = self.anon_client.get(url)
        self.assertEqual(resp_anon.status_code, 200)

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
    # Pass criteria: Only admin can create new line.
    #                Anon is redirected to login (because of @login_required)
    #                Passenger and driver are redirected to line list.
    def test_line_create_accessible_to_admin(self):
        url = reverse('transit:line_create')

        form_data = {
            'number': '99',
            'name': 'Test 99',
            'color': '#FF0000',
            'is_active': 'on',
        }

        # anon
        resp_anon = self.anon_client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger
        self.login_passenger()
        resp_pass = self.client.get(url)
        self.assertEqual(resp_pass.status_code, 302)
        self.assertRedirects(resp_pass, reverse('transit:line_list'))

        # driver
        self.login_driver()
        resp_driver = self.client.get(url)
        self.assertEqual(resp_driver.status_code, 302)
        self.assertRedirects(resp_driver, reverse('transit:line_list'))

        # admin GET
        self.login_admin()
        resp_admin_GET = self.client.get(url)
        self.assertEqual(resp_admin_GET.status_code, 200)
        self.assertTemplateUsed(resp_admin_GET, 'transit/line_form.html')

        # admin POST
        initial_count = Line.objects.count()
        resp_admin_POST = self.client.post(url, form_data, follow=True)
        self.assertRedirects(resp_admin_POST, reverse('transit:line_list'))
        self.assertEqual(Line.objects.count(), initial_count + 1)
        self.assertTrue(Line.objects.filter(number='99').exists())

    # Test 4:
    # Pass criteria: Only admin can edit existing line.
    #                Anon is redirected to login (because of @login_required)
    #                Passenger and driver are redirected to line list.
    def test_line_edit_accessible_to_admin(self):
        url = reverse('transit:line_edit', args=[self.line.id])

        form_data = {
            'number': '11',
            'name': 'Test 11',
            'color': '#FF0000',
            'is_active': 'on',
        }

        # anon
        resp_anon = self.anon_client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger
        self.login_passenger()
        resp_pass = self.client.get(url)
        self.assertEqual(resp_pass.status_code, 302)
        self.assertRedirects(resp_pass, reverse('transit:line_list'))

        # driver
        self.login_driver()
        resp_driver = self.client.get(url)
        self.assertEqual(resp_driver.status_code, 302)
        self.assertRedirects(resp_driver, reverse('transit:line_list'))

        # admin GET
        self.login_admin()
        resp_admin_GET = self.client.get(url)
        self.assertEqual(resp_admin_GET.status_code, 200)
        self.assertTemplateUsed(resp_admin_GET, 'transit/line_form.html')

        # admin POST
        resp_admin_POST = self.client.post(url, form_data, follow=True)
        self.line.refresh_from_db()
        self.assertEqual(self.line.number, '11')
        self.assertEqual(self.line.name, 'Test 11')
        self.assertRedirects(resp_admin_POST, reverse('transit:line_list'))

    # Test 5:
    # Pass criteria: Only admin can delete existing line.
    #                Anon is redirected to login (because of @login_required)
    #                Passenger and driver are redirected to line list.
    def test_line_delete_accessible_to_admin(self):
        url = reverse('transit:line_delete', args=[self.line.id])

        # anon
        resp_anon = self.anon_client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # passenger
        self.login_passenger()
        resp_pass = self.client.get(url)
        self.assertEqual(resp_pass.status_code, 302)
        self.assertRedirects(resp_pass, reverse('transit:line_list'))

        # driver
        self.login_driver()
        resp_driver = self.client.get(url)
        self.assertEqual(resp_driver.status_code, 302)
        self.assertRedirects(resp_driver, reverse('transit:line_list'))

        # admin POST
        self.login_admin()
        resp_admin_POST = self.client.post(url, {}, follow=True)
        self.assertRedirects(resp_admin_POST, reverse('transit:line_list'))
        self.assertFalse(Line.objects.filter(id=self.line.id).exists())

    # Test 6:
    # Pass criteria: Only PASSENGER can toggle line favorite.
    #                Anon is redirected to login (because of @login_required)
    #                Driver and admin are redirected back (no favorite created)
    #                Passenger POST adds favorite, second POST removes it (toggle)
    def test_toggle_line_favorite(self):
        from transit.models import FavoriteLine
        url = reverse('transit:toggle_line_favorite', args=[self.line.id])

        # anon
        resp_anon = self.client.post(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # driver POST
        self.login_driver()
        self.client.post(url)
        self.assertFalse(FavoriteLine.objects.filter(user=self.driver, line=self.line).exists())

        # admin POST
        self.login_admin()
        self.client.post(url)
        self.assertFalse(FavoriteLine.objects.filter(user=self.admin, line=self.line).exists())

        # passenger POST (favorite)
        self.login_passenger()
        self.client.post(url)
        self.assertTrue(FavoriteLine.objects.filter(user=self.passenger, line=self.line).exists())

        # passenger POST (unfavorite)
        self.client.post(url)
        self.assertFalse(FavoriteLine.objects.filter(user=self.passenger, line=self.line).exists())
