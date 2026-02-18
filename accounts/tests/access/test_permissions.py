from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


# This testcase tests access-related urls for accounts app.
# HTTP status codes used:
# - 200 = OK
# - 302 = Redirection Found
class AccountsAccessPermissionsTests(TestCase):
    def setUp(self):
        self.passenger = User.objects.create_user(
            username="passenger",
            email="passenger@test.com",
            password="asdfasdf.1",
            role="PASSENGER",
        )

    def login_passenger(self):
        self.client.logout()
        self.client.login(username="passenger", password="asdfasdf.1")


    # Test 1:
    # Pass criteria: Anon can view register page.
    #                Authenticated user is redirected to line list.
    def test_register_accessible_to_anon(self):
        url = reverse('accounts:register')

        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 200)
        self.assertTemplateUsed(resp_anon, 'accounts/register.html')

        self.login_passenger()
        resp_auth = self.client.get(url)
        self.assertEqual(resp_auth.status_code, 302)
        self.assertRedirects(resp_auth, reverse('transit:line_list'))


    # Test 2:
    # Pass criteria: Anon can view login page.
    #                Authenticated user is redirected to line list.
    def test_login_accessible_to_anon(self):
        url = reverse('accounts:login')

        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 200)
        self.assertTemplateUsed(resp_anon, 'accounts/login.html')

        self.login_passenger()
        resp_auth = self.client.get(url)
        self.assertEqual(resp_auth.status_code, 302)
        self.assertRedirects(resp_auth, reverse('transit:line_list'))


    # Test 3:
    # Pass criteria: Login POST with valid credentials logs user in and redirects to home.
    #                Login POST with invalid credentials shows form again (200).
    def test_login_post(self):
        url = reverse('accounts:login')

        # incorrect credentials
        resp_invalid = self.client.post(url, {
            'username': 'passenger',
            'password': 'kriva_lozinka',
        })
        self.assertEqual(resp_invalid.status_code, 200)
        self.assertTemplateUsed(resp_invalid, 'accounts/login.html')

        # correct credentials
        resp_valid = self.client.post(url, {
            'username': 'passenger',
            'password': 'asdfasdf.1',
        }, follow=True)
        self.assertRedirects(resp_valid, reverse('home:home'))


    # Test 4:
    # Pass criteria: Anon is redirected to login (because of @login_required).
    #                Authenticated user is logged out and redirected to login page.
    def test_logout(self):
        url = reverse('accounts:logout')

        # anon
        resp_anon = self.client.get(url)
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/accounts/login/', resp_anon.url)

        # logged in
        self.login_passenger()
        resp_auth = self.client.get(url)
        self.assertEqual(resp_auth.status_code, 302)
        self.assertRedirects(resp_auth, reverse('accounts:login'))
        resp_profile = self.client.get(reverse('accounts:profile'))
        self.assertEqual(resp_profile.status_code, 302)
        self.assertIn('/accounts/login/', resp_profile.url)
