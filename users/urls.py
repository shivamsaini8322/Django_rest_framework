
from django.urls import path
from .views import *

urlpatterns = [
    # User CRUD APIs
    path('users/', UserListCreateAPIView.as_view(), name='user-list-create'),
    path('users/<int:pk>/', UserDetailAPIView.as_view(), name='user-detail'),

    # Authentication APIs
    path('auth/login/', LoginAPIView.as_view(), name='login'),
    path('auth/send-otp/', SendOTPAPIView.as_view(), name='send-otp'),
    path('auth/verify-otp/', VerifyOTPAPIView.as_view(), name='verify-otp'),
    path('auth/forgot-password/', ForgotPasswordAPIView.as_view(), name='forgot-password'),
    path('auth/reset-password/', ResetPasswordAPIView.as_view(), name='reset-password'),

    # Client APIs
    path('clients/', ClientListCreateAPIView.as_view(), name='client-list-create'),
    path('clients/<int:pk>/', ClientDetailAPIView.as_view(), name='client-detail'),
    path('clients/<int:pk>/restore/', ClientRestoreAPIView.as_view(), name='client-restore'),

    # Profile APIs
    path('profiles/', ProfileListCreateAPIView.as_view(), name='profile-list-create'),
    path('profiles/<int:pk>/', ProfileDetailAPIView.as_view(), name='profile-detail'),

    # Project APIs
    path('projects/', ProjectListCreateAPIView.as_view(), name='managed-project-list-create'),
    path('projects/<int:pk>/', ProjectDetailAPIView.as_view(), name='managed-project-detail'),
    path('projects/<int:pk>/restore/', ManagedProjectRestoreAPIView.as_view(), name='project-restore'),
    path("projects/", ProjectListCreateAPIView.as_view(), name="project-list-create"),

    # Project attachment APIs
    path('projects/attachments/', ManagedProjectAttachmentListCreateAPIView.as_view(), name='managed-project-attachments'),
    path('projects/attachments/<int:pk>/delete/', ManagedProjectAttachmentHardDeleteAPIView.as_view(), name='managed-project-attachment-hard-delete'),

    # User restore API
    path('users/<int:pk>/restore/', UserRestoreAPIView.as_view(), name='user-restore'),

    path('clients/<int:pk>/restore/', ClientRestoreAPIView.as_view(), name='client-restore'),

    path('projects/<int:pk>/restore/', ManagedProjectRestoreAPIView.as_view(), name='user-restore'),
]
