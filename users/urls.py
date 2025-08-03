from django.urls import path
from users.views import AdminDashboard, GroupList, CreateGroup, ProfileView, CustomPasswordChangeView, EditProfileView, CustomPasswordResetView, CustomPasswordResetConfirmView, SignUp, activate_user, AssignRole, CustomLoginView
from django.contrib.auth.views import LogoutView
from django.contrib.auth.views import PasswordChangeDoneView, PasswordResetDoneView




urlpatterns = [
    path('sign-up/', SignUp.as_view(), name='sign-up'),
    path('sign-in/', CustomLoginView.as_view(template_name='registration/sign_in.html'), name='sign-in'),
    path('log-out/', LogoutView.as_view(), name='log-out'),
    path('activate/<int:user_id>/<str:token>/', activate_user, name='activate-user'),
    path('admin-dashboard/', AdminDashboard.as_view(), name='admin-dashboard'),
    path('admin-dashboard/<int:user_id>/assign-role/', AssignRole.as_view(), name='assign-role'),
    path('admin-dashboard/create-group/', CreateGroup.as_view(), name='create-group'),
    path('admin/group-list/', GroupList.as_view(), name='group-list'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('password-change/', CustomPasswordChangeView.as_view(), name='password-change'),
    path('password-change-done/', PasswordChangeDoneView.as_view(template_name = 'accounts/password_change_done.html'), name='password_change_done'),
    path('password-reset/', CustomPasswordResetView.as_view(), name='password-reset'),
    path('password-reset-done/', PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', CustomPasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('edit-profile/', EditProfileView.as_view(), name='edit-profile')
]
