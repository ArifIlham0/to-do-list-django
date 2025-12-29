import os
import binascii
from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from datetime import timedelta

class CustomUser(AbstractUser):

    def __str__(self):
        return self.username
    
class UserToken(models.Model):
    key = models.CharField(max_length=40, primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='user_tokens', on_delete=models.CASCADE)
    last_used = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.key:
            self.key = self.generate_key()
        if not self.expires_at:
            days = getattr(settings, "REFRESH_TOKEN_EXPIRY")
            self.expires_at = timezone.now() + timedelta(days=days)
        return super().save(*args, **kwargs)

    def generate_key(self):
        return binascii.hexlify(os.urandom(20)).decode()

    def is_expired(self):
        return timezone.now() > self.expires_at if self.expires_at else False
    
    class Meta:
        pass

class RefreshToken(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='refresh_tokens', on_delete=models.CASCADE)
    is_revoked = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    created = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.key:
            self.key = binascii.hexlify(os.urandom(32)).decode()
        if not self.expires_at:
            days = getattr(settings, "REFRESH_TOKEN_EXPIRY")
            self.expires_at = timezone.now() + timedelta(days=days)
        return super().save(*args, **kwargs)

    def is_expired(self):
        return timezone.now() > self.expires_at

class PasswordResetToken(models.Model):
    custom_user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='password_reset_tokens', on_delete=models.CASCADE)
    token = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.token:
            self.token = binascii.hexlify(os.urandom(32)).decode()
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(hours=1)
        return super().save(*args, **kwargs)

    def is_valid(self):
        return (not self.is_used) and timezone.now() <= self.expires_at
    
class ToDo(models.Model):
    custom_user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='to_dos', on_delete=models.CASCADE)
    title = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    due_date = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    
class Experiment(models.Model):
    CATEGORY_CHOICES = (
        ("weights", "Free Weights"),
        ("machines", "Resistance Machines"),
        ("bodyweight", "Bodyweight"),
    )

    name = models.CharField(max_length=255, null=True, blank=True)
    category = models.CharField(max_length=255, choices=CATEGORY_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
        
class ExperimentImage(models.Model):
    experiment = models.OneToOneField(Experiment, related_name="experiment_images", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="images/", null=True, blank=True)
    name = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.experiment.name} - {self.name}"