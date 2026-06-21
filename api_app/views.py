import json
import urllib.request
import urllib.parse
from django.http import JsonResponse


def book_search(request):
    q = request.GET.get('q', '').strip()
    if len(q) < 2:
        return JsonResponse({'results': []})

    url = (
        'https://openlibrary.org/search.json?'
        + urllib.parse.urlencode({'q': q, 'limit': 8,
                                  'fields': 'title,author_name,first_publish_year,key,cover_i'})
    )
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'BookHub/1.0'})
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read().decode())
    except Exception:
        return JsonResponse({'results': []})

    results = []
    for doc in data.get('docs', []):
        cover_id = doc.get('cover_i')
        results.append({
            'title': doc.get('title', ''),
            'author': (doc.get('author_name') or [''])[0],
            'year': doc.get('first_publish_year', ''),
            'cover_url': f'https://covers.openlibrary.org/b/id/{cover_id}-M.jpg' if cover_id else '',
            'key': doc.get('key', ''),
        })

    return JsonResponse({'results': results})


def book_trending(request):
    url = 'https://openlibrary.org/trending/now.json?limit=12'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'BookHub/1.0'})
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read().decode())
    except Exception:
        return JsonResponse({'results': []})

    results = []
    for doc in data.get('works', []):
        cover_id = doc.get('cover_i')
        results.append({
            'title': doc.get('title', ''),
            'author': (doc.get('author_name') or [''])[0],
            'year': doc.get('first_publish_year', ''),
            'cover_url': f'https://covers.openlibrary.org/b/id/{cover_id}-M.jpg' if cover_id else '',
            'subject': (doc.get('subject') or [''])[0],
            'key': doc.get('key', ''),
        })

    return JsonResponse({'results': results})


def book_detail(request):
    key = request.GET.get('key', '').strip()
    if not key:
        return JsonResponse({'description': ''})

    url = f'https://openlibrary.org{key}.json'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'BookHub/1.0'})
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read().decode())
    except Exception:
        return JsonResponse({'description': ''})

    desc = data.get('description', '')
    if isinstance(desc, dict):
        desc = desc.get('value', '')

    return JsonResponse({'description': desc})
