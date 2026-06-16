from django.db import models
from accounts_app.models import User
from books_app.models import Book


class ReviewManager(models.Manager):
    def basic_validator(self, postData):
        errors = {}

        comment = postData.get('comment', '').strip()
        rating = postData.get('rating')

        if len(comment) < 10:
            errors['comment'] = "Comment should be at least 10 characters"
        if not rating:
            errors['rating'] = "Please provide a rating"
        elif int(rating) < 1 or int(rating) > 5:
            errors['rating'] = "Rating must be between 1 and 5"
        return errors


# Create your models here.
class Review(models.Model):
    comment = models.TextField(blank=False)
    rating = models.IntegerField()
    user = models.ForeignKey(User, related_name='reviews', on_delete=models.CASCADE)
    book = models.ForeignKey(Book, related_name='reviews', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = ReviewManager()
