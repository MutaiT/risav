from django.urls import path

from . import views

urlpatterns = [
    path('payments/callback/<str:token>/', views.stk_callback, name='stk-callback'),
]
