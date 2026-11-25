from django.urls import path

from . import views

urlpatterns = [
    path('public/<slug:slug>/', views.public_business, name='public-business'),
    path('public/<slug:slug>/slots/', views.public_slots, name='public-slots'),
]
