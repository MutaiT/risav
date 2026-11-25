from django.urls import path

from . import views

urlpatterns = [
    path('staff/', views.staff_list, name='staff-list'),
    path('staff/<int:pk>/', views.staff_detail, name='staff-detail'),
    path('staff/<int:staff_pk>/hours/', views.hours_list, name='hours-list'),
    path('hours/<int:pk>/', views.hours_detail, name='hours-detail'),
]
