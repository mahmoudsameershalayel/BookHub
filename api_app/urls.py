from django.urls import path
from . import views

urlpatterns = [
    path('books/search/', views.book_search, name='api_book_search'),
    path('books/detail/', views.book_detail, name='api_book_detail'),
    path('books/trending/', views.book_trending, name='api_book_trending'),
]
