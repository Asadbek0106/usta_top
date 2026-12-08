from django.urls import path

from .views import (
    LoginView,
    LogoutView,
    MeView,
    ParolOzgartirishView,
    ParolTiklashView,
    RefreshView,
    RegisterView,
    TelegramSozlamaView,
    TelegramWebhookView,
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('refresh/', RefreshView.as_view(), name='token-refresh'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('me/', MeView.as_view(), name='me'),
    path('parol-ozgartirish/', ParolOzgartirishView.as_view(), name='parol-ozgartirish'),
    path('parol-tiklash/', ParolTiklashView.as_view(), name='parol-tiklash'),
    path('telegram/', TelegramSozlamaView.as_view(), name='telegram-sozlama'),
    path('telegram/webhook/', TelegramWebhookView.as_view(), name='telegram-webhook'),
]
