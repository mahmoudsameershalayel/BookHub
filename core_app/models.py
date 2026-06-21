from django.db import models
from accounts_app.models import User
import re


class ContactMessageManager(models.Manager):
    def basic_validator(self, postData, user=None):
        errors = {}

        EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9.+_-]+@[a-zA-Z0-9._-]+\.[a-zA-Z]+$')

        subject = postData.get('subject', '').strip()
        email = postData.get('email', '').strip()
        message = postData.get('message', '').strip()

        if len(subject) < 3:
            errors['subject'] = "Subject should be at least 3 characters"
        if not user and not EMAIL_REGEX.match(email):
            errors['email'] = "A valid email address is required"
        if len(message) < 10:
            errors['message'] = "Message should be at least 10 characters"
        return errors


# Create your models here.
class ContactMessage(models.Model):
    STATUS_CHOICES = [
        ('unread', 'Unread'),
        ('read', 'Read'),
        ('replied', 'Replied'),
    ]

    user = models.ForeignKey(User, related_name='messages', on_delete=models.SET_NULL, null=True, blank=True)
    email = models.EmailField(blank=True, default='')
    subject = models.CharField(max_length=255, blank=False, default='')
    message = models.TextField(blank=False)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='unread')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = ContactMessageManager()
