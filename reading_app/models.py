from django.db import models
from accounts_app.models import User
from books_app.models import Book


class ReadingListManager(models.Manager):
    def basic_validator(self, postData):
        errors = {}

        if not postData.get('book'):
            errors['book'] = "Please select a book"
        if not postData.get('status'):
            errors['status'] = "Please select a reading status"
        return errors


# Create your models here.
class ReadingList(models.Model):
    STATUS_CHOICES = [
        ('want_to_read', 'Want to Read'),
        ('currently_reading', 'Currently Reading'),
        ('finished', 'Finished'),
    ]

    user = models.ForeignKey(User, related_name='reading_list', on_delete=models.CASCADE)
    book = models.ForeignKey(Book, related_name='reading_list', on_delete=models.CASCADE)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='want_to_read')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = ReadingListManager()
