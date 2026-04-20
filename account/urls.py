from django.urls import path
from .import views

from django.contrib.auth import views as auth_views

urlpatterns = [
    path('register', views.register, name='register'),
    
    #email varification urls
    
    path('email-varification/<str:uidb64>/<str:token>/', views.email_varification, name='email-varification'),
    
    path('email-varification-sent', views.email_varification_sent, name='email-varification-sent'),
    
    path('email-varification-success', views.email_varification_success, name='email-varification-success'),
    
    path('email-varification-failed', views.email_varification_failed, name='email-varification-failed'),
    
    
    
    
    #Login and Logout URLS
    
    path('my-login', views.my_login, name='my-login'),
    
    path('dashboard', views.dashoboard, name='dashboard'),
    
    path('user-logout', views.user_logout, name='user-logout'),
    
    
    
    path('profile-management', views.profile_management, name='profile-management'),
    
    path('delete-account', views.delete_account, name='delete-account'),
    
    
    #password management urls
    
    # submit e-mail form
    path('reset_password', auth_views.PasswordResetView.as_view(template_name='account/password/password-reset.html'), name='reset_password'),

    # success message that email sent
    path('reset_password_sent', auth_views.PasswordResetDoneView.as_view(template_name='account/password/password-reset-sent.html'), name='password_reset_done'),

    # password reset link
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='account/password/password-reset-form.html'), name='password_reset_confirm'),

    # password reset complete
    path('reset_password_complete', auth_views.PasswordResetCompleteView.as_view(template_name='account/password/password-reset-complete.html'), name='password_reset_complete'),
    
    
    #manage shipping url
    path('manage-shipping', views.manage_shipping, name='manage-shipping'),
    
    
    # Track orders
    path('track-orders', views.track_orders, name='track-orders'),



]