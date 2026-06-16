from django.db import models
import re


class ContactMessageManager(models.Manager):
    def basic_validator(self, postData):
        errors = {}

        EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9.+_-]+@[a-zA-Z0-9._-]+\.[a-zA-Z]+$')

        name = postData.get('name', '').strip()
        email = postData.get('email', '').strip()
        message = postData.get('message', '').strip()

        if len(name) < 2:
            errors['name'] = "Name should be at least 2 characters"
        if not EMAIL_REGEX.match(email):
            errors['email'] = "Invalid email address!"
        if len(message) < 10:
            errors['message'] = "Message should be at least 10 characters"
        return errors


# Create your models here.
class ContactMessage(models.Model):
    name = models.CharField(max_length=255, blank=False)
    email = models.EmailField(blank=False)
    message = models.TextField(blank=False)
    created_at = models.DateTimeField(auto_now_add=True)
    objects = ContactMessageManager()
