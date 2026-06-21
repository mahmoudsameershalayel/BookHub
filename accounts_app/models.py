from django.db import models
import re


class UserManager(models.Manager):
    def basic_validator(self, postData):
        errors = {}

        EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9.+_-]+@[a-zA-Z0-9._-]+\.[a-zA-Z]+$')

        first_name = postData.get('first_name', '').strip()
        last_name = postData.get('last_name', '').strip()
        email = postData.get('email', '').strip()
        password = postData.get('password', '').strip()
        confirm_pw = postData.get('confirm_pw', '').strip()

        if len(first_name) < 2:
            errors['first_name'] = "First name should be at least 2 characters"
        if len(last_name) < 2:
            errors['last_name'] = "Last name should be at least 2 characters"
        if not EMAIL_REGEX.match(email):
            errors['email'] = "Invalid email address!"
        if User.objects.filter(email__iexact=email).exists():
            errors['email'] = "Email is already registered."
        if len(password) < 8:
            errors['password'] = "Password should be at least 8 characters"
        if password != confirm_pw:
            errors['confirm_pw'] = "Passwords do not match."
        return errors


# Create your models here.
class User(models.Model):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('admin', 'Admin'),
    ]

    first_name = models.CharField(max_length=45, blank=False)
    last_name = models.CharField(max_length=45, blank=False)
    email = models.CharField(max_length=45, unique=True)
    password = models.CharField(max_length=45)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = UserManager()
