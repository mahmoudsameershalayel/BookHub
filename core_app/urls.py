from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('contact/', views.contact, name='contact'),
    path('books/<int:book_id>/reviews/', views.book_reviews, name='book_reviews'),
    path('books/<int:book_id>/rate/', views.rate_book, name='rate_book'),

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # Books
    path('admin-dashboard/books/', views.admin_books, name='admin_books'),
    path('admin-dashboard/books/add/', views.admin_add_book, name='admin_add_book'),
    path('admin-dashboard/books/<int:book_id>/edit/', views.admin_edit_book, name='admin_edit_book'),
    path('admin-dashboard/books/<int:book_id>/delete/', views.admin_delete_book, name='admin_delete_book'),

    # Authors
    path('admin-dashboard/authors/', views.admin_authors, name='admin_authors'),
    path('admin-dashboard/authors/add/', views.admin_add_author, name='admin_add_author'),
    path('admin-dashboard/authors/<int:author_id>/edit/', views.admin_edit_author, name='admin_edit_author'),
    path('admin-dashboard/authors/<int:author_id>/delete/', views.admin_delete_author, name='admin_delete_author'),

    # Categories
    path('admin-dashboard/categories/', views.admin_categories, name='admin_categories'),
    path('admin-dashboard/categories/add/', views.admin_add_category, name='admin_add_category'),
    path('admin-dashboard/categories/<int:cat_id>/edit/', views.admin_edit_category, name='admin_edit_category'),
    path('admin-dashboard/categories/<int:cat_id>/delete/', views.admin_delete_category, name='admin_delete_category'),

    # Users
    path('admin-dashboard/users/', views.admin_users, name='admin_users'),
    path('admin-dashboard/reviews/', views.admin_reviews, name='admin_reviews'),
    path('admin-dashboard/messages/', views.admin_messages, name='admin_messages'),
]
