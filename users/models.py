
from django.db import models, transaction
from django.conf import settings
from django.contrib.auth.models import AbstractUser


SYSTEM_PROFILE_NAMES = [
    "Administrator",
    "Standard",
    "Developer",
    "Client",
    "Human Resource",
]


# Profile Model
class Profile(models.Model):
    role = models.CharField(
        max_length=50,
        unique=False
    )

    is_default = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)
    def save(self, *args, **kwargs):
        self.role = self.role.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.role


# User Model
class User(AbstractUser):

    profiles = models.ForeignKey(
        Profile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users_profile"
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True
    )

    gender = models.CharField(
        max_length=10,
        choices=[
            ("Male", "Male"),
            ("Female", "Female"),
            ("Other", "Other"),
        ],
        null=True,
        blank=True
    )

    nationality = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    image = models.ImageField(
        upload_to="profile_images/",
        null=True,
        blank=True
    )

    blood_group = models.CharField(
        max_length=3,
        choices=[
            ("A+", "A+"),
            ("A-", "A-"),
            ("B+", "B+"),
            ("B-", "B-"),
            ("AB+", "AB+"),
            ("AB-", "AB-"),
            ("O+", "O+"),
            ("O-", "O-"),
        ],
        null=True,
        blank=True
    )

    phone = models.CharField(
        max_length=15,
        null=True,
        blank=True
    )

    permanent_address = models.TextField(
        null=True,
        blank=True
    )

    current_address = models.TextField(
        null=True,
        blank=True
    )

    emergency_contact_name = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    emergency_contact_number = models.CharField(
        max_length=15,
        null=True,
        blank=True
    )

    emergency_contact_relationship = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=10,
        choices=[
            ("Active", "Active"),
            ("Inactive", "Inactive"),
        ],
        default="Active",
        null=True,
        blank=True
    )

    email = models.EmailField(unique=True)

    otp = models.CharField(
        max_length=6,
        null=True,
        blank=True,
        default=""
    )

    is_otp_used = models.BooleanField(default=False)

    otp_expires_at = models.DateTimeField(
        null=True,
        blank=True
    )

    otp_request_count = models.PositiveSmallIntegerField(
        default=0
    )

    otp_window_started_at = models.DateTimeField(
        null=True,
        blank=True
    )

    otp_blocked_until = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return self.email


# Client Model
class Client(models.Model):

    first_name = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    last_name = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    address = models.TextField(
        null=True,
        blank=True
    )

    country = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    contact_no = models.CharField(
        max_length=15,
        null=True,
        blank=True
    )

    email_id = models.EmailField(
        unique=True,
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=10,
        choices=[
            ("Active", "Active"),
            ("Inactive", "Inactive"),
        ],
        default="Active",
        null=True,
        blank=True
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_clients"
    )

    modified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="modified_clients"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.first_name or ''} {self.last_name or ''}".strip()


# Project Model
class Project(models.Model):

    title = models.CharField(max_length=200)

    type = models.CharField(max_length=100)

    description = models.TextField(
        null=True,
        blank=True
    )

    date_of_completion = models.DateField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=50,
        default="Pending"
    )

    clientproject = models.ForeignKey(
        Client,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="projects"
    )

    whoismanagerassigned = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_projects"
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_projects"
    )

    modify_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="modified_projects"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

# attachments model

# Managed Project Attachment Model
class ManagedProjectAttachment(models.Model):

    managed_project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="attachments"
    )

    file = models.FileField(upload_to="project+attachments/")
    uploaded_at=models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.file.name