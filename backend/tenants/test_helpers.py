from accounts.models import User

from .models import Business, DepositPolicy

PASSWORD = 'test-pass-2026'


def make_business(slug, role='owner'):
    business = Business.objects.create(name=slug.title(), slug=slug, phone='254712345678')
    DepositPolicy.objects.create(business=business)
    user = User.objects.create_user(f'{slug}-{role}', password=PASSWORD, business=business, role=role)
    return business, user
