from django.urls import path

from apps.user.views import ListCreateManagersView, BanManagerView, UnbanManagerView, ActivationTokenView, ManagerActivateView, ManagerRecoveryTokenView, \
    ManagerRecoveryPasswordView, SelfManagerView, VerifyActionTokenView

urlpatterns = [
    path('', ListCreateManagersView.as_view(), name='user_manager_list'),
    path('/me', SelfManagerView.as_view(), name='user_manager_me'),
    path('/<int:pk>/ban', BanManagerView.as_view(), name='user_manager_ban'),
    path('/<int:pk>/unban', UnbanManagerView.as_view(), name='user_manager_unban'),
    path('/<int:pk>/activation-token', ActivationTokenView.as_view(), name='user_manager_activation_token'),
    path('/activate/<str:token>', ManagerActivateView.as_view(), name='user_manager_activate'),
    path('/<int:pk>/recovery-token', ManagerRecoveryTokenView.as_view(), name='user_manager_recovery_token'),
    path('/recovery-password/<str:recovery_token>', ManagerRecoveryPasswordView.as_view(), name='user_manager_recovery_password'),
    path('/verify-token', VerifyActionTokenView.as_view(), name='user_manager_verify_token'),
]