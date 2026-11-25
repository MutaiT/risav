from django.urls import path

from . import views

urlpatterns = [
    path('public/<slug:slug>/', views.public_business, name='public-business'),
    path('public/<slug:slug>/slots/', views.public_slots, name='public-slots'),
    path('public/<slug:slug>/bookings/', views.public_create_booking, name='public-create-booking'),
    path('public/bookings/<str:ref>/status/', views.public_booking_status, name='public-booking-status'),
    path('public/bookings/<str:ref>/retry/', views.public_retry_payment, name='public-retry-payment'),
]
