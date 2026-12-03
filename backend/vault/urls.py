from django.urls import path
from .views import (
    RegisterView, LoginView, MeView, PayeeListView, PayeeDetailView,
    CheckListView, CheckDetailView, VerifyCallView, DecideView, StatsView
)

urlpatterns = [
    path('auth/register/', RegisterView.as_view()),
    path('auth/login/', LoginView.as_view()),
    path('auth/me/', MeView.as_view()),
    path('payees/', PayeeListView.as_view()),
    path('payees/<int:pk>/', PayeeDetailView.as_view()),
    path('checks/', CheckListView.as_view()),
    path('checks/<int:pk>/', CheckDetailView.as_view()),
    path('checks/<int:pk>/verify-call/', VerifyCallView.as_view()),
    path('checks/<int:pk>/decide/', DecideView.as_view()),
    path('stats/', StatsView.as_view()),
]
