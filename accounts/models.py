# accounts/models.py
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    """
    Custom User model with roles and unique related_names
    for groups and permissions to avoid clashes with auth.User.
    """
    location = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.location or 'No Location'})"
    last_updated = models.DateTimeField(auto_now=True)
    
    ROLE_CHOICES = (
        ('USER', 'User'),
        ('HO', 'Head Office'),
        ('MGMT', 'Management'),
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='USER',
        verbose_name=_("role"),
        help_text=_("Role assigned to the user."),
    )

    groups = models.ManyToManyField(
        Group,
        related_name="custom_user_set",  # unique reverse accessor
        blank=True,
        help_text=_(
            "The groups this user belongs to. A user will get all permissions "
            "granted to each of their groups."
        ),
        verbose_name=_("groups"),
    )

    user_permissions = models.ManyToManyField(
        Permission,
        related_name="custom_user_permissions_set",  # unique reverse accessor
        blank=True,
        help_text=_("Specific permissions for this user."),
        verbose_name=_("user permissions"),
    )

    def __str__(self):
        return self.username

    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")
