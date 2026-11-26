from django.urls import path

from . import views

urlpatterns = [
    path('public/<slug:slug>/', views.public_business, name='public-business'),
    path('public/<slug:slug>/slots/', views.public_slots, name='public-slots'),
    path('public/<slug:slug>/bookings/', views.public_create_booking, name='public-create-booking'),
    path('public/bookings/<str:ref>/status/', views.public_booking_status, name='public-booking-status'),
    path('public/bookings/<str:ref>/retry/', views.public_retry_payment, name='public-retry-payment'),
    # Owner dashboard
    path('bookings/', views.owner_bookings, name='owner-bookings'),
    path('bookings/<int:pk>/complete/', views.owner_complete, name='owner-complete'),
    path('bookings/<int:pk>/no-show/', views.owner_no_show, name='owner-no-show'),
    path('bookings/<int:pk>/cancel/', views.owner_cancel, name='owner-cancel'),
    path('bookings/<int:pk>/mark-paid/', views.owner_mark_paid, name='owner-mark-paid'),
]
