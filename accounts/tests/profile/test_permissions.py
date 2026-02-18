from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from transit.models import Line, Station, FavoriteLine, FavoriteStation

User = get_user_model()


# This testcase tests profile-related urls for accounts app.
# HTTP status codes used:
# - 200 = OK
# - 302 = Redirection Found
class AccountsProfilePermissionsTests(TestCase):
    def setUp(self):
        self.passenger = User.objects.create_user(
            username="passenger",
            email="passenger@test.com",
            password="asdfasdf.1",
            role="PASSENGER",
        )

        self.line = Line.objects.create(number="1", name="Line 1")
        self.station = Station.objects.create(
            name="Station 1",
            address="Address 1",
            latitude=45.0,
            longitude=18.0,
        )

        self.favorite_line = FavoriteLine.objects.create(
            user=self.passenger,
            line=self.line,
        )
        self.favorite_station = FavoriteStation.objects.create(
            user=self.passenger,
            station=self.station,
        )

    def login_passenger(self):
        self.client.logout()
        self.client.login(username="passenger", password="asdfasdf.1")


    # Test 1:
    # Pass criteria: Anon is redirected to login.
    #                Authenticated user can view profile.
    def test_profile_accessible_to_authenticated(self):
        url = reverse('accounts:profile')

        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        self.login_passenger()
        resp_auth = self.client.get(url)
        self.assertEqual(resp_auth.status_code, 200)
        self.assertTemplateUsed(resp_auth, 'accounts/profile.html')


    # Test 2:
    # Pass criteria: Only authenticated passenger can remove favorite line.
    #                POST removes favorite.
    def test_remove_favorite_line(self):
        url = reverse('accounts:remove_favorite_line', args=[self.line.id])

        # anon
        resp_anon = self.client.post(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)
        self.assertTrue(FavoriteLine.objects.filter(user=self.passenger, line=self.line).exists())

        self.login_passenger()

        # POST
        resp_post = self.client.post(url)
        self.assertRedirects(resp_post, reverse('accounts:profile'))
        self.assertFalse(FavoriteLine.objects.filter(user=self.passenger, line=self.line).exists())


    # Test 3:
    # Pass criteria: Only authenticated passenger can undo remove favorite line.
    #                Undo restores the favorite line.
    def test_undo_remove_favorite_line(self):
        self.favorite_line.delete()

        url = reverse('accounts:undo_remove_favorite_line', args=[self.line.id])

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # logged-in
        self.login_passenger()
        resp_auth = self.client.get(url)
        self.assertRedirects(resp_auth, reverse('accounts:profile'))
        self.assertTrue(FavoriteLine.objects.filter(user=self.passenger, line=self.line).exists())


    # Test 4:
    # Pass criteria: Only authenticated passenger can remove favorite station.
    #                POST removes favorite.
    def test_remove_favorite_station(self):
        url = reverse('accounts:remove_favorite_station', args=[self.station.id])

        # anon
        resp_anon = self.client.post(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)
        self.assertTrue(FavoriteStation.objects.filter(user=self.passenger, station=self.station).exists())

        self.login_passenger()

        # POST
        resp_post = self.client.post(url)
        self.assertRedirects(resp_post, reverse('accounts:profile'))
        self.assertFalse(FavoriteStation.objects.filter(user=self.passenger, station=self.station).exists())


    # Test 5:
    # Pass criteria: Only authenticated passenger can undo remove favorite station.
    #                Undo restores the favorite station.
    def test_undo_remove_favorite_station(self):
        self.favorite_station.delete()

        url = reverse('accounts:undo_remove_favorite_station', args=[self.station.id])

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        #  logged-in
        self.login_passenger()
        resp_auth = self.client.get(url)
        self.assertRedirects(resp_auth, reverse('accounts:profile'))
        self.assertTrue(FavoriteStation.objects.filter(user=self.passenger, station=self.station).exists())
