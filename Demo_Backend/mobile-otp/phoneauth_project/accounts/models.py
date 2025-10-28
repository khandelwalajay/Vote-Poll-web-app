import random
from datetime import timedelta
from django.utils import timezone
from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser, BaseUserManager, PermissionsMixin
)


# ---------------- USER MANAGER -----------------
class UserManager(BaseUserManager):
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError('Phone number required')
        phone_number = str(phone_number)
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        if not password:
            raise ValueError('Superuser must have a password.')
        return self.create_user(phone_number, password, **extra_fields)


# ---------------- USER MODEL -----------------
class User(AbstractBaseUser, PermissionsMixin):
    phone_number = models.CharField(max_length=20, unique=True)
    email = models.EmailField(blank=True, null=True)
    first_name = models.CharField(max_length=30, blank=True)
    last_name = models.CharField(max_length=30, blank=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = []  # email optional

    def __str__(self):
        return self.phone_number


# ---------------- OTP MODEL -----------------
class OTP(models.Model):
    phone_number = models.CharField(max_length=20)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid(self):
        """OTP valid only for 5 minutes"""
        return timezone.now() - self.created_at < timedelta(minutes=5)

    def __str__(self):
        return f"{self.phone_number} - {self.code}"

    @staticmethod
    def generate_otp(phone_number):
        """Generate and save a 6-digit OTP"""
        otp_code = str(random.randint(100000, 999999))
        OTP.objects.filter(phone_number=phone_number).delete()  # remove old OTPs
        otp_obj = OTP.objects.create(phone_number=phone_number, code=otp_code)
        return otp_code
