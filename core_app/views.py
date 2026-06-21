import urllib.request
from django.core.files.base import ContentFile
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from core_app.models import ContactMessage
from accounts_app.models import User
from books_app.models import Book, Author, Category
from review_app.models import Review

# Create your views here.
def index(request):
    q           = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '').strip()

    books_qs = Book.objects.select_related('author', 'category').order_by('-created_at')
    if q:
        books_qs = books_qs.filter(Q(title__icontains=q) | Q(author__name__icontains=q))
    if category_id:
        books_qs = books_qs.filter(category_id=category_id)

    paginator = Paginator(books_qs, 8)
    page_obj  = paginator.get_page(request.GET.get('page', 1))

    ctx = {
        'success': request.session.pop('contact_success', False),
        'error_subject': request.session.pop('error_subject', ''),
        'error_email': request.session.pop('error_email', ''),
        'error_message': request.session.pop('error_message', ''),
        'form_subject': request.session.pop('form_subject', ''),
        'form_email': request.session.pop('form_email', ''),
        'form_message': request.session.pop('form_message', ''),
        'page_obj':       page_obj,
        'categories':     Category.objects.order_by('name'),
        'search_q':       q,
        'search_category': category_id,
        'active_tab':     request.GET.get('tab', 'ours'),
    }
    return render(request, 'core_app/index.html', ctx)

def contact(request):
    if request.method == 'POST':
        user_id = request.session.get('userid')
        user = User.objects.filter(id=user_id).first() if user_id else None
        errors = ContactMessage.objects.basic_validator(request.POST, user=user)
        if errors:
            for key, val in errors.items():
                request.session[f'error_{key}'] = val
            request.session['form_subject'] = request.POST.get('subject', '')
            request.session['form_email'] = request.POST.get('email', '')
            request.session['form_message'] = request.POST.get('message', '')
            return redirect('/#contact')
        ContactMessage.objects.create(
            user=user,
            email=request.POST.get('email', '') if not user else user.email,
            subject=request.POST['subject'],
            message=request.POST['message'],
        )
        request.session['contact_success'] = True
    return redirect('/#contact')

def book_reviews(request, book_id):
    book    = get_object_or_404(Book, id=book_id)
    reviews = Review.objects.filter(book=book).select_related('user').order_by('-created_at')
    total   = reviews.count()
    avg     = round(sum(r.rating for r in reviews) / total, 1) if total else 0
    return JsonResponse({
        'book': {
            'title':       book.title,
            'author':      book.author.name,
            'category':    book.category.name,
            'year':        book.published_year or '',
            'cover_url':   book.cover_image.url if book.cover_image else '',
            'description': book.description,
        },
        'avg_rating': avg,
        'total':      total,
        'reviews': [
            {
                'user':    f"{r.user.first_name} {r.user.last_name}",
                'rating':  r.rating,
                'comment': r.comment,
                'date':    r.created_at.strftime('%b %d, %Y'),
            }
            for r in reviews
        ],
    })


def rate_book(request, book_id):
    if request.method != 'POST':
        return JsonResponse({'ok': False}, status=405)
    user_id = request.session.get('userid')
    if not user_id:
        return JsonResponse({'ok': False, 'error': 'login_required'}, status=401)
    user = get_object_or_404(User, id=user_id)
    book = get_object_or_404(Book, id=book_id)
    errors = Review.objects.basic_validator(request.POST)
    if errors:
        return JsonResponse({'ok': False, 'errors': errors}, status=400)
    Review.objects.update_or_create(
        user=user, book=book,
        defaults={
            'rating': int(request.POST['rating']),
            'comment': request.POST['comment'],
        }
    )
    return JsonResponse({'ok': True})


def _admin_required(request):
    return request.session.get('role') != 'admin'

# ── Dashboard ──────────────────────────────────────────────
def admin_dashboard(request):
    if _admin_required(request):
        return redirect('login_page')
    ctx = {
        'active': 'dashboard',
        'books_count': Book.objects.count(),
        'users_count': User.objects.filter(role='user').count(),
        'reviews_count': Review.objects.count(),
        'messages_count': ContactMessage.objects.count(),
    }
    return render(request, 'core_app/admin_dashboard.html', ctx)

# ── Books ──────────────────────────────────────────────────
def admin_books(request):
    if _admin_required(request):
        return redirect('login_page')
    ctx = {
        'active': 'books',
        'books': Book.objects.select_related('author', 'category').order_by('-created_at'),
    }
    return render(request, 'core_app/admin_books.html', ctx)

def admin_add_book(request):
    if _admin_required(request):
        return redirect('login_page')
    if request.method == 'POST':
        errors = Book.objects.basic_validator(request.POST)
        if errors:
            ctx = {
                'active': 'books',
                'errors': errors,
                'authors': Author.objects.order_by('name'),
                'categories': Category.objects.order_by('name'),
                'form': request.POST,
            }
            return render(request, 'core_app/admin_add_book.html', ctx)
        book = Book.objects.create(
            title=request.POST['title'],
            description=request.POST['description'],
            published_year=request.POST.get('published_year') or None,
            author=Author.objects.get(id=request.POST['author']),
            category=Category.objects.get(id=request.POST['category']),
        )
        if request.FILES.get('cover_image'):
            book.cover_image = request.FILES['cover_image']
            book.save()
        elif request.POST.get('cover_image_url'):
            try:
                cover_url = request.POST['cover_image_url']
                req = urllib.request.Request(cover_url, headers={'User-Agent': 'BookHub/1.0'})
                with urllib.request.urlopen(req, timeout=6) as resp:
                    image_data = resp.read()
                filename = cover_url.split('/')[-1].split('?')[0] or 'cover.jpg'
                book.cover_image.save(filename, ContentFile(image_data), save=True)
            except Exception:
                pass
        if request.FILES.get('pdf_file'):
            book.pdf_file = request.FILES['pdf_file']
            book.save()
        return redirect('admin_books')
    ctx = {
        'active': 'books',
        'authors': Author.objects.order_by('name'),
        'categories': Category.objects.order_by('name'),
    }
    return render(request, 'core_app/admin_add_book.html', ctx)

def admin_edit_book(request, book_id):
    if _admin_required(request):
        return redirect('login_page')
    book = get_object_or_404(Book, id=book_id)
    if request.method == 'POST':
        errors = Book.objects.basic_validator(request.POST)
        if errors:
            ctx = {
                'active': 'books',
                'errors': errors,
                'book': book,
                'authors': Author.objects.order_by('name'),
                'categories': Category.objects.order_by('name'),
            }
            return render(request, 'core_app/admin_edit_book.html', ctx)
        book.title = request.POST['title']
        book.description = request.POST['description']
        book.published_year = request.POST.get('published_year') or None
        book.author = Author.objects.get(id=request.POST['author'])
        book.category = Category.objects.get(id=request.POST['category'])
        if request.FILES.get('cover_image'):
            book.cover_image = request.FILES['cover_image']
        if request.FILES.get('pdf_file'):
            book.pdf_file = request.FILES['pdf_file']
        book.save()
        return redirect('admin_books')
    ctx = {
        'active': 'books',
        'book': book,
        'authors': Author.objects.order_by('name'),
        'categories': Category.objects.order_by('name'),
    }
    return render(request, 'core_app/admin_edit_book.html', ctx)

def admin_delete_book(request, book_id):
    if _admin_required(request):
        return redirect('login_page')
    if request.method == 'POST':
        get_object_or_404(Book, id=book_id).delete()
    return redirect('admin_books')

# ── Authors ────────────────────────────────────────────────
def admin_authors(request):
    if _admin_required(request):
        return redirect('login_page')
    ctx = {
        'active': 'authors',
        'authors': Author.objects.order_by('name'),
    }
    return render(request, 'core_app/admin_authors.html', ctx)

def admin_add_author(request):
    if _admin_required(request):
        return redirect('login_page')
    if request.method == 'POST':
        errors = Author.objects.basic_validator(request.POST)
        if errors:
            ctx = {'active': 'authors', 'errors': errors, 'form': request.POST}
            return render(request, 'core_app/admin_add_author.html', ctx)
        Author.objects.create(
            name=request.POST['name'],
            bio=request.POST['bio'],
        )
        return redirect('admin_authors')
    return render(request, 'core_app/admin_add_author.html', {'active': 'authors'})

def admin_edit_author(request, author_id):
    if _admin_required(request):
        return redirect('login_page')
    author = get_object_or_404(Author, id=author_id)
    if request.method == 'POST':
        errors = Author.objects.basic_validator(request.POST)
        if errors:
            ctx = {'active': 'authors', 'errors': errors, 'author': author}
            return render(request, 'core_app/admin_edit_author.html', ctx)
        author.name = request.POST['name']
        author.bio = request.POST['bio']
        author.save()
        return redirect('admin_authors')
    return render(request, 'core_app/admin_edit_author.html', {'active': 'authors', 'author': author})

def admin_delete_author(request, author_id):
    if _admin_required(request):
        return redirect('login_page')
    if request.method == 'POST':
        get_object_or_404(Author, id=author_id).delete()
    return redirect('admin_authors')

# ── Categories ─────────────────────────────────────────────
def admin_categories(request):
    if _admin_required(request):
        return redirect('login_page')
    ctx = {
        'active': 'categories',
        'categories': Category.objects.order_by('name'),
    }
    return render(request, 'core_app/admin_categories.html', ctx)

def admin_add_category(request):
    if _admin_required(request):
        return redirect('login_page')
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if len(name) < 2:
            ctx = {'active': 'categories', 'errors': {'name': 'Category name should be at least 2 characters'}, 'form': request.POST}
            return render(request, 'core_app/admin_add_category.html', ctx)
        Category.objects.create(name=name)
        return redirect('admin_categories')
    return render(request, 'core_app/admin_add_category.html', {'active': 'categories'})

def admin_edit_category(request, cat_id):
    if _admin_required(request):
        return redirect('login_page')
    category = get_object_or_404(Category, id=cat_id)
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if len(name) < 2:
            ctx = {'active': 'categories', 'errors': {'name': 'Category name should be at least 2 characters'}, 'category': category}
            return render(request, 'core_app/admin_edit_category.html', ctx)
        category.name = name
        category.save()
        return redirect('admin_categories')
    return render(request, 'core_app/admin_edit_category.html', {'active': 'categories', 'category': category})

def admin_delete_category(request, cat_id):
    if _admin_required(request):
        return redirect('login_page')
    if request.method == 'POST':
        get_object_or_404(Category, id=cat_id).delete()
    return redirect('admin_categories')

# ── Users / Reviews / Messages ─────────────────────────────
def admin_users(request):
    if _admin_required(request):
        return redirect('login_page')
    ctx = {'active': 'users', 'users': User.objects.order_by('-created_at')}
    return render(request, 'core_app/admin_users.html', ctx)

def admin_reviews(request):
    if _admin_required(request):
        return redirect('login_page')
    ctx = {'active': 'reviews', 'reviews': Review.objects.select_related('user', 'book').order_by('-created_at')}
    return render(request, 'core_app/admin_reviews.html', ctx)

def admin_messages(request):
    if _admin_required(request):
        return redirect('login_page')
    ctx = {'active': 'messages', 'messages': ContactMessage.objects.select_related('user').order_by('-created_at')}
    return render(request, 'core_app/admin_messages.html', ctx)
