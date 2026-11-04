from .models import ManagedProjectAttachment
from importlib.metadata import files
import os

from rest_framework import serializers
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken

from .models import (
    User,
    Profile,
    Client,
    Project,
    ManagedProjectAttachment
)


# 1. Profile Serializer
class ProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = Profile
        fields = [
            "id",
            "role",
            "is_default"
        ]

    def validate_role(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Profile role cannot be empty."
            )

        queryset = Profile.objects.filter(role__iexact=value)

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "A profile with this role already exists."
            )

        return value


# 2. User Read Serializer
class UserSerializer(serializers.ModelSerializer):

    profiles = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "first_name",
            "last_name",
            "email",
            "username",
            "profiles",
            "date_of_birth",
            "gender",
            "nationality",
            "image",
            "blood_group",
            "phone",
            "permanent_address",
            "current_address",
            "emergency_contact_name",
            "emergency_contact_number",
            "emergency_contact_relationship",
            "status",
        ]



# 3. User Create Serializer
class UserCreateSerializer(serializers.ModelSerializer):

    # Email is required
    email = serializers.EmailField(
        required=True
    )

    # Username is optional
    username = serializers.CharField(
        required=False,
        allow_blank=True
    )

    # Password is optional
    password = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=False,
        trim_whitespace=False
    )

    # Profile is required
    profiles = serializers.PrimaryKeyRelatedField(
        queryset=Profile.objects.filter(is_active=True),
        required=True,
        allow_null=False
    )

    class Meta:
        model = User

        fields = [
            "first_name",
            "last_name",
            "email",
            "username",
            "password",
            "profiles",
            "date_of_birth",
            "gender",
            "nationality",
            "image",
            "blood_group",
            "phone",
            "permanent_address",
            "current_address",
            "emergency_contact_name",
            "emergency_contact_number",
            "emergency_contact_relationship",
            "status",
        ]

        extra_kwargs = {
            field: {"required": False}
            for field in [
                "first_name",
                "last_name",
                "date_of_birth",
                "gender",
                "nationality",
                "image",
                "blood_group",
                "phone",
                "permanent_address",
                "current_address",
                "emergency_contact_name",
                "emergency_contact_number",
                "emergency_contact_relationship",
                "status",
            ]
        }

    # Email validation
    def validate_email(self, value):

        if User.objects.filter(
            email__iexact=value
        ).exists():

            raise serializers.ValidationError(
                "A user with this email already exists."
            )

        return value

    # Create User
    def create(self, validated_data):

        email = validated_data["email"]

        # Generate password if not provided
        password = validated_data.pop(
            "password", None
        )

        if not password:
            password = f"{email.split('@')[0]}@123"

        # Generate unique username if not provided
        username = validated_data.get("username")

        if not username:

            base_username = email.split("@")[0]
            username = base_username
            counter = 1

            while User.objects.filter(
                username=username
            ).exists():

                username = f"{base_username}{counter}"
                counter += 1

        validated_data["username"] = username

        # Profile is required, so use the supplied profile.
        # Standard default is only a fallback when profile
        # is not supplied (if you later make it optional).

        user = User(**validated_data)

        user.set_password(password)

        user.save()

        return user



# 4. User Update Serializer
class UserUpdateSerializer(serializers.ModelSerializer):

    profiles = serializers.PrimaryKeyRelatedField(
        queryset=Profile.objects.filter(is_active=True),
        required=False,
        allow_null=True
    )

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "email",
            "username",
            "profiles",
            "date_of_birth",
            "gender",
            "nationality",
            "image",
            "blood_group",
            "phone",
            "permanent_address",
            "current_address",
            "emergency_contact_name",
            "emergency_contact_number",
            "emergency_contact_relationship",
            "status",
        ]

        extra_kwargs = {
            field: {"required": False}
            for field in [
                "first_name",
                "last_name",
                "email",
                "username",
                "date_of_birth",
                "gender",
                "nationality",
                "image",
                "blood_group",
                "phone",
                "permanent_address",
                "current_address",
                "emergency_contact_name",
                "emergency_contact_number",
                "emergency_contact_relationship",
                "status",
            ]
        }


# 5. Client Serializer
class ClientSerializer(serializers.ModelSerializer):

    created_by_name = serializers.ReadOnlyField(
        source='created_by.username'
    )

    modified_by_name = serializers.ReadOnlyField(
        source='modified_by.username'
    )

    class Meta:
        model = Client
        fields = [
            'id', 'first_name', 'last_name', 'address',
            'country', 'contact_no', 'email_id', 'status',
            'created_at', 'updated_at', 'created_by',
            'modified_by', 'created_by_name', 'modified_by_name',
        ]

        read_only_fields = [
            'id', 'created_by', 'modified_by',
            'created_at', 'updated_at',
            'created_by_name', 'modified_by_name',
        ]

    def validate_email_id(self, value):
        queryset = Client.objects.filter(email_id__iexact=value)

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                'A client with this email already exists.'
            )

        return value

class ProfileMiniSerializer(serializers.ModelSerializer):
    role = serializers.CharField(source="name", read_only=True)

    class Meta:
        model = Profile
        fields = [
            "id",
            "role",
            "is_default",
        ]


class UserMiniSerializer(serializers.ModelSerializer):
    role = ProfileMiniSerializer(
        source="profiles",
        read_only=True
    )

    class Meta:
        model = User
        fields = [
            "id",
            "first_name",
            "last_name",
            "email",
            "role",
        ]
    created_by_name = serializers.ReadOnlyField(
        source="created_by.username"
    )

    modified_by_name = serializers.ReadOnlyField(
        source="modified_by.username"
    )

    class Meta:
        model = Client
        fields = [
            "id",
            "first_name",
            "last_name",
            "address",
            "country",
            "contact_no",
            "email_id",
            "status",
            "created_at",
            "updated_at",
            "created_by",
            "modified_by",
            "created_by_name",
            "modified_by_name",
        ]

        read_only_fields = [
            "created_by",
            "modified_by",
            "created_at",
            "updated_at",
        ]


# 6. Login Serializer
class LoginSerializer(serializers.Serializer):

    email = serializers.EmailField()

    password = serializers.CharField(write_only=True)

    def validate(self, data):

        email = data["email"]
        password = data["password"]

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            raise serializers.ValidationError(
                "Invalid email or password."
            )

        if user.status != "Active" or not user.is_active:
            raise serializers.ValidationError(
                "User account is inactive."
            )

        authenticated_user = authenticate(
            username=user.username,
            password=password
        )

        if authenticated_user is None:
            raise serializers.ValidationError(
                "Invalid email or password."
            )

        refresh = RefreshToken.for_user(authenticated_user)

        return {
            "message": "Login successful.",
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }


# 7. Send OTP Serializer
class SendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()


# 8. Verify OTP Serializer
class VerifyOTPSerializer(serializers.Serializer):

    email = serializers.EmailField()

    otp = serializers.CharField(
        min_length=6,
        max_length=6
    )


# 9. Forgot Password Serializer
class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()


# 10. Reset Password Serializer
class ResetPasswordSerializer(serializers.Serializer):

    email = serializers.EmailField()

    otp = serializers.CharField(
        min_length=6,
        max_length=6
    )

    new_password = serializers.CharField(
        write_only=True,
        min_length=8
    )

class ManagedProjectAttachmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = ManagedProjectAttachment
        fields = ["id", "file", "uploaded_at"]

class ProjectSerializer(serializers.ModelSerializer):

    client = serializers.SerializerMethodField()
    manager = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    updated_by = serializers.SerializerMethodField()

    clientproject = serializers.PrimaryKeyRelatedField(
        queryset=Client.objects.all(),
        write_only=True
    )

    whoismanagerassigned = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True
    )

    attachment_details = ManagedProjectAttachmentSerializer(
        source="attachments",
        many=True,
        read_only=True
    )

    attachments = serializers.ListField(
        child=serializers.FileField(),
        required=False,
        write_only=True
    )

    delete_attachment_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        write_only=True
    )

    class Meta:
        model = Project
        fields = [
            "id",
            "client",
            "manager",
            "created_by",
            "updated_by",
            "title",
            "type",
            "description",
            "date_of_completion",
            "status",
            "clientproject",
            "whoismanagerassigned",
            "created_at",
            "updated_at",
            "attachment_details",
            "attachments",
            "delete_attachment_ids",
        ]

        read_only_fields = [
            "id",
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
        ]

    # Client details
    def get_client(self, obj):
        client = obj.clientproject

        if not client:
            return None

        return {
            "id": client.id,
            "first_name": client.first_name,
            "last_name": client.last_name,
            "email": client.email_id
        }

    # Manager details
    def get_manager(self, obj):
        manager = obj.whoismanagerassigned

        if not manager:
            return None

        return {
            "id": manager.id,
            "first_name": manager.first_name,
            "last_name": manager.last_name,
            "email": manager.email,
            "profile_id": manager.profiles.id if manager.profiles else None
        }

    # Created by details
    def get_created_by(self, obj):
        user = obj.created_by

        if not user:
            return None

        return {
            "id": user.id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "role": user.profiles.role if user.profiles else None
        }

    # Updated by details
    def get_updated_by(self, obj):
        user = obj.modify_by

        if not user:
            return None

        return {
            "id": user.id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "role": user.profiles.role if user.profiles else None
        }

    # Validate attachments
    def validate_attachments(self, files):

        existing_names = set()

        if self.instance:
            existing_names = {
                os.path.basename(attachment.file.name).lower()
                for attachment in self.instance.attachments.all()
            }

        new_names = set()

        for file in files:
            filename = os.path.basename(file.name).lower()

            if filename in existing_names or filename in new_names:
                raise serializers.ValidationError(
                    f"File '{file.name}' already exists in this project."
                )

            new_names.add(filename)

        return files

    # Validate manager
    def validate_whoismanagerassigned(self, value):

        if value is None:
            return value

        profile = value.profiles

        if (
            profile is None
            or profile.role.strip().lower() != "manager"
            or not profile.is_active
        ):
            raise serializers.ValidationError(
                "Only active users with Manager role "
                "can be assigned as project manager."
            )

        return value

    # Create project
    def create(self, validated_data):

        files = validated_data.pop("attachments", [])
        validated_data.pop("delete_attachment_ids", [])

        project = super().create(validated_data)

        for file in files:
            ManagedProjectAttachment.objects.create(
                managed_project=project,
                file=file
            )

        return project

    # Update project
    def update(self, instance, validated_data):

        files = validated_data.pop("attachments", [])
        delete_ids = validated_data.pop(
            "delete_attachment_ids", []
        )

        project = super().update(instance, validated_data)

        attachments_to_delete = project.attachments.filter(
            id__in=delete_ids
        )

        for attachment in attachments_to_delete:
            attachment.file.delete(save=False)
            attachment.delete()

        for file in files:
            ManagedProjectAttachment.objects.create(
                managed_project=project,
                file=file
            )

        return project




