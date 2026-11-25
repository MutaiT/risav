from rest_framework.test import APITestCase

from tenants.test_helpers import make_business

from .models import Service


class ServiceApiTests(APITestCase):
    def setUp(self):
        self.biz_a, self.owner_a = make_business('salon-a')
        self.biz_b, self.owner_b = make_business('salon-b')
        self.service_a = Service.objects.create(business=self.biz_a, name='Cornrows', duration_min=120, price=1500)

    def test_needs_login(self):
        self.assertEqual(self.client.get('/api/services/').status_code, 403)

    def test_owner_creates_service_for_own_business(self):
        self.client.force_login(self.owner_a)
        # A business id in the body is ignored; the login decides.
        resp = self.client.post('/api/services/', {
            'name': 'Lashes', 'duration_min': 90, 'price': 2500, 'business': self.biz_b.id,
        }, format='json')
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(Service.objects.get(pk=resp.data['id']).business, self.biz_a)
        self.assertEqual(resp.data['deposit'], 500)  # from the default policy

    def test_list_shows_only_own_services(self):
        Service.objects.create(business=self.biz_b, name='Nails', duration_min=60, price=1000)
        self.client.force_login(self.owner_a)
        names = [s['name'] for s in self.client.get('/api/services/').data]
        self.assertEqual(names, ['Cornrows'])

    def test_other_business_gets_404(self):
        self.client.force_login(self.owner_b)
        url = f'/api/services/{self.service_a.pk}/'
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.patch(url, {'price': 1}, format='json').status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)
        self.service_a.refresh_from_db()
        self.assertEqual(self.service_a.price, 1500)

    def test_deposit_cannot_exceed_price(self):
        self.client.force_login(self.owner_a)
        resp = self.client.patch(f'/api/services/{self.service_a.pk}/', {'deposit_override': 5000}, format='json')
        self.assertEqual(resp.status_code, 400)

    def test_staff_role_can_read_but_not_change(self):
        _, staff_user = make_business('salon-c', role='staff')
        self.client.force_login(staff_user)
        self.assertEqual(self.client.get('/api/services/').status_code, 200)
        resp = self.client.post('/api/services/', {'name': 'X', 'duration_min': 30, 'price': 100}, format='json')
        self.assertEqual(resp.status_code, 403)
