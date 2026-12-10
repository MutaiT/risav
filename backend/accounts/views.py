from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.text import slugify
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from bookings.models import Booking
from scheduling.models import StaffMember
from tenants.models import Business, DepositPolicy

from .forms import SignupForm


def public_booking_link(request, slug):
    """Build the customer-facing booking URL, using PUBLIC_BASE_URL in production."""
    if settings.PUBLIC_BASE_URL:
        return f"{settings.PUBLIC_BASE_URL.rstrip('/')}/b/{slug}"
    return request.build_absolute_uri(f'/b/{slug}')


def unique_slug(name):
    """glam-by-wanjiku, or glam-by-wanjiku-2 if that is taken."""
    base = slugify(name)[:50] or 'business'
    slug, n = base, 2
    while Business.objects.filter(slug=slug).exists():
        slug, n = f'{base}-{n}', n + 1
    return slug


def home(request):
    return render(request, 'home.html')


def signup(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            # All or nothing: never a user without a business
            with transaction.atomic():
                business = Business.objects.create(
                    name=form.cleaned_data['business_name'],
                    slug=unique_slug(form.cleaned_data['business_name']),
                    phone=form.cleaned_data['phone'],
                )
                DepositPolicy.objects.create(business=business)
                user = form.save(commit=False)
                user.business = business
                user.role = 'owner'
                user.phone = form.cleaned_data['phone']
                user.save()
                # A solo artist is their own first staff member
                StaffMember.objects.create(business=business, user=user, name=user.get_full_name() or user.username)
            login(request, user)
            messages.success(request, f'Welcome! {business.name} is set up.')
            return redirect('dashboard')
    else:
        form = SignupForm()
    return render(request, 'accounts/signup.html', {'form': form})


@login_required
def dashboard(request):
    """Placeholder until the React dashboard (week 2)."""
    business = request.user.business
    if business is None:  # platform admin
        return redirect('admin:index')
    today = timezone.localdate()
    bookings_today = (
        Booking.objects.filter(business=business, start__date=today)
        .exclude(status__in=['expired', 'cancelled'])
        .select_related('customer', 'service', 'staff')
    )
    context = {
        'business': business,
        'bookings_today': bookings_today,
        'booking_link': public_booking_link(request, business.slug),
        'service_count': business.services.filter(is_active=True).count(),
        'staff_count': business.staff.filter(is_active=True).count(),
        'confirmed_count': Booking.objects.filter(business=business, status='confirmed', start__gte=timezone.now()).count(),
    }
    return render(request, 'accounts/dashboard.html', context)


# --- Small API endpoints for the React app ---

@api_view(['GET'])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def api_csrf(request):
    """Sets the csrftoken cookie. React reads it and sends it back as the X-CSRFToken header."""
    return Response({'detail': 'CSRF cookie set'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@ensure_csrf_cookie
def api_me(request):
    """Who is logged in. React calls this first; a 403 means "go to /login/"."""
    user = request.user
    business = user.business
    return Response({
        'username': user.username,
        'name': user.get_full_name() or user.username,
        'role': user.role,
        'business': {
            'name': business.name,
            'slug': business.slug,
            'booking_link': public_booking_link(request, business.slug),
        } if business else None,
    })
