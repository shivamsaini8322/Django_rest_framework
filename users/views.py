
import secrets
from datetime import timedelta
from typing import Self

from django.db.migrations import serializer
from django.db.models import Q
from django.core.mail import send_mail
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.db import transaction

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from django.core.mail import send_mail
from django.conf import settings

from .models import (
    User,
    Profile,
    Client,
    Project,
    ManagedProjectAttachment,
)

from .serializers import (
    ProfileSerializer,
    UserSerializer,
    UserCreateSerializer,
    UserUpdateSerializer,
    ClientSerializer,
    LoginSerializer,
    SendOTPSerializer,
    VerifyOTPSerializer,
    ForgotPasswordSerializer,
    ResetPasswordSerializer,
    ProjectSerializer,
    ManagedProjectAttachmentSerializer,
)


# Pagination
class Pagination(PageNumberPagination):
    page_size = 3
    page_size_query_param = "page_size"
    max_page_size = 100



# 1. User List and Create API
class UserListCreateAPIView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    # GET - List Users with Search, Filters and Pagination
    def get(self, request):

        users = User.objects.filter(
            status="Active"
        ).order_by("id")

        # Global search
        search = request.query_params.get("search", "").strip()

        if search:
            for word in search.split():
                users = users.filter(
                    Q(username__icontains=word) |
                    Q(email__icontains=word) |
                    Q(first_name__icontains=word) |
                    Q(last_name__icontains=word) |
                    Q(phone__icontains=word) |
                    Q(profiles__role__icontains=word)
                )

        # Individual filters
        first_name = request.query_params.get(
            "first_name", ""
        ).strip()

        last_name = request.query_params.get(
            "last_name", ""
        ).strip()

        email = request.query_params.get(
            "email", ""
        ).strip()

        profile = request.query_params.get(
            "profile", ""
        ).strip()

        phone = request.query_params.get(
            "phone", ""
        ).strip()

        if first_name:
            users = users.filter(
                first_name__icontains=first_name
            )

        if last_name:
            users = users.filter(
                last_name__icontains=last_name
            )

        if email:
            users = users.filter(
                email__icontains=email
            )

        if profile:
            users = users.filter(
                profiles__role__iexact=profile
            )

        if phone:
            users = users.filter(
                phone__icontains=phone
            )

        users = users.order_by("id")

        # Pagination
        paginator = Pagination()

        paginated_users = paginator.paginate_queryset(
            users, request
        )

        serializer = UserSerializer(
            paginated_users,
            many=True,
            context={"request": request}
        )

        return paginator.get_paginated_response(
            serializer.data
        )

    # POST - Create New User
    def post(self, request):

        serializer = UserCreateSerializer(
            data=request.data,
            context={"request": request}
        )

        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        # Send Welcome Email
        send_mail(
            subject="Welcome to Our Platform",
            message=(
                f"Hello {user.first_name},\n\n"
                "Welcome! Your account has been created successfully.\n\n"
                "Thank you for joining us."
            ),
            from_email=None,
            recipient_list=[user.email],
            fail_silently=True,
        )

        # Return Created User Data
        response_serializer = UserSerializer(
            user,
            context={"request": request}
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )


# 2. User Detail API
class UserDetailAPIView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request, pk):

        user = get_object_or_404(
            User,
            pk=pk,
            status="Active"
        )

        serializer = UserSerializer(
            user,
            context={"request": request}
        )

        return Response(serializer.data)

    def put(self, request, pk):

        user = get_object_or_404(User, pk=pk)

        serializer = UserUpdateSerializer(
            user,
            data=request.data,
            context={"request": request}
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            UserSerializer(
                user,
                context={"request": request}
            ).data
        )

    def patch(self, request, pk):

        user = get_object_or_404(User, pk=pk)

        serializer = UserUpdateSerializer(
            user,
            data=request.data,
            partial=True,
            context={"request": request}
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            UserSerializer(
                user,
                context={"request": request}
            ).data
        )

    def delete(self, request, pk):

        user = get_object_or_404(User, pk=pk)

        user.status = "Inactive"
        user.is_active = False

        user.save(
            update_fields=["status", "is_active"]
        )

        return Response(
            {"message": "User deactivated successfully."},
            status=status.HTTP_200_OK
        )


# 3. Login API
class LoginAPIView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        return Response(
            serializer.validated_data,
            status=status.HTTP_200_OK
        )


# 4. Send OTP API
class SendOTPAPIView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = SendOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]

        try:
            user = User.objects.get(
                email__iexact=email,
                status="Active"
            )
        except User.DoesNotExist:
            return Response(
                {"message": "Active user not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        otp = f"{secrets.randbelow(1000000):06d}"

        user.otp = otp
        user.is_otp_used = False
        user.otp_expires_at = (
            timezone.now() + timedelta(minutes=5)
        )

        user.save(
            update_fields=[
                "otp",
                "is_otp_used",
                "otp_expires_at"
            ]
        )

        send_mail(
            subject="Your Verification OTP",
            message=(
                f"Your OTP is {otp}. "
                "It expires in 5 minutes."
            ),
            from_email=None,
            recipient_list=[user.email],
            fail_silently=False,
        )

        return Response(
            {"message": "OTP sent successfully."},
            status=status.HTTP_200_OK
        )


# 5. Verify OTP API
class VerifyOTPAPIView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        otp = serializer.validated_data["otp"]

        try:
            user = User.objects.get(
                email__iexact=email,
                status="Active"
            )
        except User.DoesNotExist:
            return Response(
                {"message": "Active user not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        if (
            user.otp != otp
            or user.is_otp_used
            or user.otp_expires_at is None
            or user.otp_expires_at <= timezone.now()
        ):
            return Response(
                {"message": "Invalid or expired OTP."},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.is_otp_used = True
        user.otp = ""
        user.otp_expires_at = None

        user.save(
            update_fields=[
                "otp",
                "is_otp_used",
                "otp_expires_at"
            ]
        )

        return Response(
            {"message": "OTP verified successfully."},
            status=status.HTTP_200_OK
        )


# 6. Forgot Password API
class ForgotPasswordAPIView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]

        try:
            user = User.objects.get(
                email__iexact=email,
                status="Active"
            )
        except User.DoesNotExist:
            return Response(
                {"message": "Active user not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        otp = f"{secrets.randbelow(1000000):06d}"

        user.otp = otp
        user.is_otp_used = False
        user.otp_expires_at = (
            timezone.now() + timedelta(minutes=5)
        )

        user.save(
            update_fields=[
                "otp",
                "is_otp_used",
                "otp_expires_at"
            ]
        )

        send_mail(
            subject="Password Reset OTP",
            message=(
                f"Hello {user.first_name},\n\n"
                f"Your password reset OTP is {otp}.\n"
                "This OTP expires in 5 minutes.\n\n"
                "If you did not request a password reset, "
                "please ignore this email."
            ),
            from_email=None,
            recipient_list=[user.email],
            fail_silently=False,
        )

        return Response(
            {"message": "Password reset OTP sent successfully."},
            status=status.HTTP_200_OK
        )


# 7. Reset Password API
class ResetPasswordAPIView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        otp = serializer.validated_data["otp"]
        new_password = serializer.validated_data["new_password"]

        try:
            user = User.objects.get(
                email__iexact=email,
                status="Active"
            )
        except User.DoesNotExist:
            return Response(
                {"message": "Active user not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        if (
            user.otp != otp
            or user.is_otp_used
            or user.otp_expires_at is None
            or user.otp_expires_at <= timezone.now()
        ):
            return Response(
                {"message": "Invalid or expired password reset OTP."},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(new_password)
        user.is_otp_used = True
        user.otp = ""
        user.otp_expires_at = None

        user.save()

        return Response(
            {"message": "Password reset successfully."},
            status=status.HTTP_200_OK
        )


SYSTEM_PROFILES = [
    "Super Admin",
    "Admin",
    "Manager",
    "Team Leader",
    "Human Resources",
    "Developer",
]


def create_system_profiles():
    # Sabhi existing profiles ko pehle non-default karo
    Profile.objects.all().update(is_default=False)

    for role in SYSTEM_PROFILES:
        profile = Profile.objects.filter(
            role__iexact=role
        ).order_by('id').first()

        if profile:
            profile.role = role
            profile.is_default = True
            profile.is_active = True
            profile.save(
                update_fields=['role', 'is_default', 'is_active']
            )
        else:
            Profile.objects.create(
                role=role,
                is_default=True,
                is_active=True
            )

# 8. Profile List and Create API
class ProfileListCreateAPIView(ListCreateAPIView):
    queryset = Profile.objects.all().order_by("id")
    serializer_class = ProfileSerializer
    permission_classes = [AllowAny]

    def get(self, request):
        create_system_profiles()
        profiles = Profile.objects.all().order_by('id')
        serializer = ProfileSerializer(profiles, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ProfileSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(is_default=False)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )
    def perform_create(self, serializer):
     project = serializer.save(created_by=Self.request.user)

     client = project.clientproject
     manager = project.whoismanagerassigned

    # Client Email Notification
     if client and client.email_id:
        manager_details = (
            f"Name: {manager.get_full_name() or manager.username}\n"
            f"Email: {manager.email}"
            if manager else "No manager assigned"
        )

        send_mail(
            subject=f"New Project Assigned: {project.title}",
            message=(
                f"Hello {client.first_name},\n\n"
                f"A new project has been created for you.\n\n"
                f"Project Title: {project.title}\n"
                f"Status: {project.status}\n"
                f"Description: {project.description}\n\n"
                f"Assigned Manager:\n{manager_details}\n"
            ),
            from_email=None,
            recipient_list=[client.email_id],
            fail_silently=False,
        )

    # Manager Email Notification
     if manager and manager.email:
        client_details = (
            f"Name: {client.first_name} {client.last_name}\n"
            f"Email: {client.email_id}"
            if client else "No client assigned"
        )

        send_mail(
            subject=f"New Project Assigned: {project.title}",
            message=(
                f"Hello {manager.first_name},\n\n"
                f"A new project has been assigned to you.\n\n"
                f"Project Title: {project.title}\n"
                f"Status: {project.status}\n"
                f"Description: {project.description}\n\n"
                f"Associated Client:\n{client_details}\n"
            ),
            from_email=None,
            recipient_list=[manager.email],
            fail_silently=False,
        )



class ProfileDetailAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [AllowAny]

    def get_object(self, pk):
        return get_object_or_404(Profile, pk=pk)

    def get(self, request, pk):
        profile = self.get_object(pk)
        serializer = ProfileSerializer(profile)
        return Response(serializer.data)

    def put(self, request, pk):
        profile = self.get_object(pk)

        if profile.is_default:
            return Response(
                {"message": "Default profiles cannot be updated."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = ProfileSerializer(profile, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(is_default=False)

        return Response(serializer.data)

    def patch(self, request, pk):
        profile = self.get_object(pk)

        if profile.is_default:
            return Response(
                {"message": "Default profiles cannot be updated."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = ProfileSerializer(
            profile,
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(is_default=False)

        return Response(serializer.data)

    def delete(self, request, pk):
        profile = self.get_object(pk)

        if profile.is_default:
            return Response(
                {"message": "Default profiles cannot be deleted."},
                status=status.HTTP_403_FORBIDDEN
            )

        profile.delete()

        return Response(
            {"message": "Profile deleted successfully."},
            status=status.HTTP_200_OK
        )


# 10. Client List and Create API

# Client List and Create API

class ClientListCreateAPIView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        clients = Client.objects.filter(
            status="Active"
        ).select_related(
            "created_by",
            "modified_by"
        ).order_by("-id")

        # Global Search
        search = request.query_params.get(
            "search", ""
        ).strip()

        if search:
            for word in search.split():
                clients = clients.filter(
                    Q(first_name__icontains=word) |
                    Q(last_name__icontains=word) |
                    Q(address__icontains=word) |
                    Q(country__icontains=word) |
                    Q(contact_no__icontains=word) |
                    Q(email_id__icontains=word)
                )

        # Individual Filters

        first_name = request.query_params.get(
            "first_name", ""
        ).strip()

        last_name = request.query_params.get(
            "last_name", ""
        ).strip()

        address = request.query_params.get(
            "address", ""
        ).strip()

        country = request.query_params.get(
            "country", ""
        ).strip()

        contact_no = request.query_params.get(
            "contact_no", ""
        ).strip()

        email_id = request.query_params.get(
            "email_id", ""
        ).strip()

        # Apply Filters

        if first_name:
            clients = clients.filter(
                first_name__icontains=first_name
            )

        if last_name:
            clients = clients.filter(
                last_name__icontains=last_name
            )

        if address:
            clients = clients.filter(
                address__icontains=address
            )

        if country:
            clients = clients.filter(
                country__icontains=country
            )

        if contact_no:
            clients = clients.filter(
                contact_no__icontains=contact_no
            )

        if email_id:
            clients = clients.filter(
                email_id__icontains=email_id
            )

        clients = clients.order_by("-id")

        # Pagination

        paginator = Pagination()

        paginated_clients = paginator.paginate_queryset(
            clients, request
        )

        serializer = ClientSerializer(
            paginated_clients,
            many=True,
            context={"request": request}
        )

        return paginator.get_paginated_response(
            serializer.data
        )

    # CREATE CLIENT

    def post(self, request):

        serializer = ClientSerializer(
            data=request.data,
            context={"request": request}
        )

        serializer.is_valid(raise_exception=True)

        serializer.save(
            created_by=request.user,
            modified_by=request.user
        )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )



# 11. Client Detail API
class ClientDetailAPIView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):

        client = get_object_or_404(
            Client,
            pk=pk,
            status="Active"
        )

        serializer = ClientSerializer(
            client,
            context={"request": request}
        )

        return Response(serializer.data)

    def put(self, request, pk):

        client = get_object_or_404(Client, pk=pk)

        serializer = ClientSerializer(
            client,
            data=request.data,
            context={"request": request}
        )

        serializer.is_valid(raise_exception=True)

        serializer.save(modified_by=request.user)

        return Response(serializer.data)

    def patch(self, request, pk):

        client = get_object_or_404(Client, pk=pk)

        serializer = ClientSerializer(
            client,
            data=request.data,
            partial=True,
            context={"request": request}
        )

        serializer.is_valid(raise_exception=True)

        serializer.save(modified_by=request.user)

        return Response(serializer.data)

    def delete(self, request, pk):

        client = get_object_or_404(Client, pk=pk)

        client.status = "Inactive"
        client.save(update_fields=["status", "updated_at"])

        return Response(
            {"message": "Client deactivated successfully."},
            status=status.HTTP_200_OK
        )


# 12. Project List and Create API
class ProjectListCreateAPIView(ListCreateAPIView):
     pagination_class = None

     authentication_classes = [JWTAuthentication]
     permission_classes = [IsAuthenticated]

     serializer_class = ProjectSerializer
     pagination_class = Pagination

     def get_queryset(self):
        

        return Project.objects.filter(
            created_by=self.request.user
        ).select_related(
            "clientproject",
            "whoismanagerassigned",
            "created_by",
            "modify_by"
        ).order_by("-created_at")
    

     def perform_create(self, serializer):

        project = serializer.save(
            created_by=self.request.user
        )

        client = project.clientproject
        manager = project.whoismanagerassigned

       # Client Email
        if client and client.email_id:

            manager_details = (
                f"Name: {manager.get_full_name() or manager.username}\n"
                f"Email: {manager.email}"
                if manager else "No manager assigned"
            )

            result = send_mail(
                subject=f"New Project Created: {project.title}",
                message=(
                    f"Hello {client.first_name},\n\n"
                    f"A new project has been created for you.\n\n"
                    f"Project Title: {project.title}\n"
                    f"Status: {project.status}\n"
                    f"Description: {project.description}\n\n"
                    f"Assigned Manager:\n{manager_details}"
                ),
                from_email=None,
                recipient_list=[client.email_id],
                fail_silently=False,
            )

        # Manager Email
        if manager and manager.email:
            client_details = (
                f"Name: {client.first_name} {client.last_name}\n"
                f"Email: {client.email_id}"
                if client else "No client assigned"
            )

            send_mail(
                subject=f"New Project Assigned: {project.title}",
                message=(
                    f"Hello {manager.first_name},\n\n"
                    f"A new project has been assigned to you.\n\n"
                    f"Project Title: {project.title}\n"
                    f"Status: {project.status}\n"
                    f"Description: {project.description}\n\n"
                    f"Associated Client:\n{client_details}"
                ),
                from_email=None,
                recipient_list=[manager.email],
                fail_silently=False,
            )


# 13. Project Detail API
class ProjectDetailAPIView(RetrieveUpdateDestroyAPIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    serializer_class = ProjectSerializer

    def get_queryset(self):

        return Project.objects.filter(
            created_by=self.request.user
        )

    def perform_update(self, serializer):

        serializer.save(
            modify_by=self.request.user
        )

    def destroy(self, request, *args, **kwargs):

        project = self.get_object()

        project.status = "Inactive"

        project.save(
            update_fields=["status", "updated_at"]
        )

        return Response(
            {"message": "Project deactivated successfully."},
            status=status.HTTP_200_OK
        )


# 14. Managed Project Attachment List and Create API
class ManagedProjectAttachmentListCreateAPIView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    parser_classes = [MultiPartParser, FormParser]

    def get(self, request):

        attachments = ManagedProjectAttachment.objects.filter(
            managed_project__created_by=request.user
        ).select_related(
            "managed_project",
            "uploaded_by"
        ).order_by("-id")

        project_id = request.query_params.get(
            "managed_project"
        )

        if project_id:
            attachments = attachments.filter(
                managed_project_id=project_id
            )

        serializer = ManagedProjectAttachmentSerializer(
            attachments,
            many=True,
            context={"request": request}
        )

        return Response(serializer.data)

    def post(self, request):

        project_id = request.data.get("managed_project")

        files = request.FILES.getlist("files")

        if not project_id:
            return Response(
                {"managed_project": "This field is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not files:
            return Response(
                {"files": "Upload at least one file using the files field."},
                status=status.HTTP_400_BAD_REQUEST
            )

        project = get_object_or_404(
            Project,
            pk=project_id,
            created_by=request.user
        )

        attachments = []

        with transaction.atomic():

            for uploaded_file in files:

                attachment = ManagedProjectAttachment.objects.create(
                    managed_project=project,
                    file=uploaded_file,
                    uploaded_by=request.user
                )

                attachments.append(attachment)

        serializer = ManagedProjectAttachmentSerializer(
            attachments,
            many=True,
            context={"request": request}
        )

        return Response(
            {
                "message": "Files uploaded successfully.",
                "attachments": serializer.data
            },
            status=status.HTTP_201_CREATED
        )


# 15. Managed Project Attachment Hard Delete API
class ManagedProjectAttachmentHardDeleteAPIView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):

        attachment = get_object_or_404(
            ManagedProjectAttachment,
            pk=pk,
            managed_project__created_by=request.user
        )

        file_field = attachment.file

        with transaction.atomic():
            attachment.delete()

        if file_field:
            file_field.delete(save=False)

        return Response(
            {"message": "Attachment permanently deleted."},
            status=status.HTTP_200_OK
        )


# 16. User Restore API
class UserRestoreAPIView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):

        user = get_object_or_404(User, pk=pk)

        if user.status == "Active" and user.is_active:
            return Response(
                {"message": "User is already active."},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.status = "Active"
        user.is_active = True

        user.save(
            update_fields=["status", "is_active"]
        )

        return Response(
            {"message": "User restored successfully."},
            status=status.HTTP_200_OK
        )


# 17. Client Restore API
class ClientRestoreAPIView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):

        client = get_object_or_404(Client, pk=pk)

        if client.status == "Active":
            return Response(
                {"message": "Client is already active."},
                status=status.HTTP_400_BAD_REQUEST
            )

        client.status = "Active"

        client.save(
            update_fields=["status", "updated_at"]
        )

        return Response(
            {"message": "Client restored successfully."},
            status=status.HTTP_200_OK
        )


# 18. Managed Project Restore API
class ManagedProjectRestoreAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, pk):

        project = get_object_or_404(
            Project,
            pk=pk,
            created_by=request.user
        )

        if project.status != "Inactive":
            return Response(
                {"message": "Only inactive projects can be restored."},
                status=status.HTTP_400_BAD_REQUEST
            )

        project.status = "Active"

        project.save(
            update_fields=["status", "updated_at"]
        )

        return Response(
            {"message": "Managed project restored successfully."},
            status=status.HTTP_200_OK
        )
