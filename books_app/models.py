from django.db import models
from accounts_app.models import User


class AuthorManager(models.Manager):
    def basic_validator(self, postData):
        errors = {}

        name = postData.get('name', '').strip()
        bio = postData.get('bio', '').strip()

        if len(name) < 2:
            errors['name'] = "Author name should be at least 2 characters"
        if len(bio) < 10:
            errors['bio'] = "Bio should be at least 10 characters"
        return errors


class BookManager(models.Manager):
    def basic_validator(self, postData):
        errors = {}

        title = postData.get('title', '').strip()
        description = postData.get('description', '').strip()

        if len(title) < 2:
            errors['title'] = "Title should be at least 2 characters"
        if len(description) < 10:
            errors['description'] = "Description should be at least 10 characters"
        if not postData.get('author'):
            errors['author'] = "Please select an author"
        if not postData.get('category'):
            errors['category'] = "Please select a category"
        return errors


# Create your models here.
class Author(models.Model):
    name = models.CharField(max_length=255, blank=False)
    bio = models.TextField(blank=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = AuthorManager()


class Category(models.Model):
    name = models.CharField(max_length=255, blank=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Book(models.Model):
    title = models.CharField(max_length=255, blank=False)
    description = models.TextField(blank=False)
    cover_image = models.CharField(max_length=255, blank=True)
    published_date = models.DateField(null=True, blank=True)
    author = models.ForeignKey(Author, related_name='books', on_delete=models.CASCADE)
    category = models.ForeignKey(Category, related_name='books', on_delete=models.CASCADE)
    created_by = models.ForeignKey(User, related_name='added_books', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = BookManager()
