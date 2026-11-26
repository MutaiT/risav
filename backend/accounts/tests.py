from django.test import TestCase
from django.urls import reverse

from tenants.models import Business
from tenants.test_helpers import make_business

from .models import User


class SignupTests(TestCase):
    def test_signup_creates_business_policy_and_staff(self):
        resp = self.client.post(reverse('signup'), {
            'username': 'wanjiku', 'email': 'w@example.com',
            'password1': 'braids-and-more-2026', 'password2': 'braids-and-more-2026',
            'business_name': 'Glam by Wanjiku', 'phone': '0712 345 678',
        })
        self.assertRedirects(resp, reverse('dashboard'))
        user = User.objects.get(username='wanjiku')
        self.assertEqual(user.business.slug, 'glam-by-wanjiku')
        self.assertEqual(user.business.phone, '254712345678')
        self.assertTrue(hasattr(user.business, 'policy'))
        self.assertEqual(user.business.staff.count(), 1)

    def test_duplicate_business_name_gets_new_slug(self):
        Business.objects.create(name='Glam', slug='glam', phone='254712345678')
        self.client.post(reverse('signup'), {
            'username': 'a', 'email': 'a@example.com',
            'password1': 'braids-and-more-2026', 'password2': 'braids-and-more-2026',
            'business_name': 'Glam', 'phone': '0712345678',
        })
        self.assertEqual(User.objects.get(username='a').business.slug, 'glam-2')

    def test_dashboard_needs_login(self):
        resp = self.client.get(reverse('dashboard'))
        self.assertRedirects(resp, f"{reverse('login')}?next={reverse('dashboard')}")


class ReactHelperApiTests(TestCase):
    def test_me_needs_login(self):
        self.assertEqual(self.client.get('/api/me/').status_code, 403)

    def test_me_returns_business_and_sets_csrf(self):
        _, owner = make_business('glam')
        self.client.force_login(owner)
        resp = self.client.get('/api/me/')
        self.assertEqual(resp.json()['business']['slug'], 'glam')
        self.assertIn('csrftoken', resp.cookies)

    def test_csrf_endpoint_sets_cookie(self):
        self.assertIn('csrftoken', self.client.get('/api/csrf/').cookies)
