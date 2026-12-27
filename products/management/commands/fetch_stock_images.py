import os
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from django.conf import settings
from django.core.management.base import BaseCommand

from products.models import Category, Products


HEADERS = {
    'User-Agent': 'PrimePickECom/1.0 (https://localhost; dev@primepick.local)'
}

DUMMYJSON_CATEGORY_MAP = {
    'beauty': ('Beauty', None),
    'skin-care': ('Beauty', None),
    'fragrances': ('Fragrances', None),
    'furniture': ('Furniture', None),
    'groceries': ('Groceries', None),
    'home-decoration': ('Home Decoration', None),
    'kitchen-accessories': ('Kitchen Accessories', None),
    'mens-shirts': ('Fashion', 'M'),
    'mens-shoes': ('Fashion', 'M'),
    'mens-watches': ('Fashion', 'M'),
    'womens-dresses': ('Fashion', 'F'),
    'womens-bags': ('Fashion', 'F'),
    'womens-shoes': ('Fashion', 'F'),
    'womens-watches': ('Fashion', 'F'),
    'womens-jewellery': ('Fashion', 'F'),
    'tops': ('Fashion', 'F'),
    'sunglasses': ('Fashion', 'M'),
    'sports-accessories': ('Fashion', 'B'),
}

WIKIMEDIA_QUERIES = {
    ('Beauty', None): [
        'lipstick', 'mascara', 'eyeshadow', 'cosmetics', 'nail polish',
        'skincare', 'makeup brush', 'face cream', 'perfume cream', 'blush',
    ],
    ('Fragrances', None): [
        'perfume', 'cologne', 'eau de parfum', 'flacon', 'fragrance', 'aftershave',
    ],
    ('Furniture', None): [
        'armchair', 'wooden chair', 'sofa', 'coffee table', 'bookshelf',
        'nightstand', 'dining table', 'wooden desk', 'cabinet', 'stool',
    ],
    ('Groceries', None): [
        'apple fruit', 'vegetables', 'bread loaf', 'cheese', 'coffee beans',
        'olive oil', 'pasta', 'strawberry', 'orange fruit', 'honey jar', 'chocolate',
    ],
    ('Home Decoration', None): [
        'table lamp', 'ceramic vase', 'flower pot', 'wall clock', 'candle holder',
        'photo frame', 'lantern', 'cushion', 'houseplant', 'mirror frame',
    ],
    ('Kitchen Accessories', None): [
        'frying pan', 'teapot', 'coffee mug', 'kitchen knife', 'cutting board',
        'whisk', 'spatula', 'mixing bowl', 'saucepan', 'kettle', 'ceramic plate',
    ],
    ('Fashion', 'M'): [
        't-shirt', 'necktie', 'leather jacket', 'polo shirt', 'suit jacket',
        'denim jeans', 'sneakers', 'leather shoes', 'wrist watch',
    ],
    ('Fashion', 'F'): [
        'evening dress', 'handbag', 'high heels', 'blouse', 'skirt',
        'cardigan', 'silk scarf', 'sun hat', 'coat',
    ],
    ('Fashion', 'B'): [
        'hoodie', 'sneakers', 'baseball cap', 'backpack', 'denim jacket',
        'shorts', 'sweatshirt', 't-shirt',
    ],
    ('Fashion', 'G'): [
        'dress', 'sweater', 'cardigan', 'skirt', 'ballet shoes',
        'sun hat', 'pink dress', 'backpack',
    ],
}


def fetch_dummyjson_urls():
    pools = {}
    try:
        r = requests.get('https://dummyjson.com/products?limit=200', headers=HEADERS, timeout=15)
        if r.status_code != 200:
            return pools
        for item in r.json().get('products', []):
            mapped = DUMMYJSON_CATEGORY_MAP.get(item.get('category'))
            if not mapped:
                continue
            urls = []
            if item.get('thumbnail'):
                urls.append(item['thumbnail'])
            for img in item.get('images', []):
                if img and img not in urls:
                    urls.append(img)
            pools.setdefault(mapped, []).extend(urls)
    except requests.RequestException:
        pass
    return pools


def fetch_wikimedia_urls(terms, needed, seen_urls):
    urls = []
    session = requests.Session()
    session.headers.update(HEADERS)

    for term in terms:
        if len(urls) >= needed:
            break
        for offset in (0, 50):
            if len(urls) >= needed:
                break
            try:
                r1 = session.get(
                    'https://commons.wikimedia.org/w/api.php',
                    params={
                        'action': 'query',
                        'list': 'search',
                        'srsearch': f'intitle:{term}',
                        'srnamespace': 6,
                        'srlimit': 50,
                        'sroffset': offset,
                        'format': 'json',
                    },
                    timeout=12,
                )
                if r1.status_code != 200:
                    continue
                hits = r1.json().get('query', {}).get('search', [])
                if not hits:
                    break
                titles = [h['title'] for h in hits if h['title'].lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]
                for i in range(0, len(titles), 25):
                    if len(urls) >= needed:
                        break
                    chunk = titles[i:i + 25]
                    r2 = session.get(
                        'https://commons.wikimedia.org/w/api.php',
                        params={
                            'action': 'query',
                            'titles': '|'.join(chunk),
                            'prop': 'imageinfo',
                            'iiprop': 'url|mime',
                            'iiurlwidth': 480,
                            'format': 'json',
                        },
                        timeout=12,
                    )
                    if r2.status_code != 200:
                        continue
                    pages = r2.json().get('query', {}).get('pages', {}).values()
                    for p in pages:
                        ii = (p.get('imageinfo') or [{}])[0]
                        mime = ii.get('mime', '')
                        if mime not in ('image/jpeg', 'image/png', 'image/webp'):
                            continue
                        u = ii.get('thumburl') or ii.get('url')
                        if u and u not in seen_urls:
                            seen_urls.add(u)
                            urls.append(u)
            except requests.RequestException:
                continue
    return urls


def download_one(url, dest_path):
    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        ctype = r.headers.get('Content-Type', '').lower()
        if r.status_code == 200 and ctype.startswith('image/') and len(r.content) >= 4000:
            with open(dest_path, 'wb') as f:
                f.write(r.content)
            return True
    except requests.RequestException:
        pass
    return False


class Command(BaseCommand):
    help = 'Downloads unique real stock images per product for seeded catalog items (id > 65).'

    def handle(self, *args, **kwargs):
        base_dir = os.path.join(settings.MEDIA_ROOT, 'products', 'catalog')
        os.makedirs(base_dir, exist_ok=True)

        self.stdout.write('Collecting image URLs from DummyJSON and Wikimedia Commons...')
        dummy_pools = fetch_dummyjson_urls()
        seen_urls = set()

        # Group target products (newly seeded items id > 65) by (category_name, gender_or_None)
        groups = {}
        for p in Products.objects.filter(id__gt=65).select_related('category').order_by('id'):
            key = (p.category.name, p.gender if p.category.name == 'Fashion' else None)
            groups.setdefault(key, []).append(p)

        for key, products in groups.items():
            cat_name, gender = key
            cat_folder = cat_name.lower().replace(' ', '-')
            if gender:
                cat_folder = f'{cat_folder}-{gender.lower()}'
            target_dir = os.path.join(base_dir, cat_folder)
            os.makedirs(target_dir, exist_ok=True)

            # Gather enough candidate URLs (buffer 1.6x to absorb any failed downloads)
            candidates = []
            for u in dummy_pools.get(key, []):
                if u not in seen_urls:
                    seen_urls.add(u)
                    candidates.append(u)

            needed_candidates = int(len(products) * 1.6) + 10
            if len(candidates) < needed_candidates:
                wiki_urls = fetch_wikimedia_urls(
                    WIKIMEDIA_QUERIES[key],
                    needed_candidates - len(candidates),
                    seen_urls,
                )
                candidates.extend(wiki_urls)

            self.stdout.write(f'{key}: {len(products)} products, {len(candidates)} candidate URLs fetched. Downloading...')

            downloaded_rel_paths = []
            cand_iter = iter(candidates)

            def submit_next(executor, futures_map):
                try:
                    u = next(cand_iter)
                except StopIteration:
                    return False
                idx = len(futures_map) + len(downloaded_rel_paths) + 1
                ext = '.webp' if '.webp' in u.lower() else ('.png' if '.png' in u.lower() else '.jpg')
                fname = f'item_{idx}{ext}'
                abs_path = os.path.join(target_dir, fname)
                rel_path = f'products/catalog/{cat_folder}/{fname}'
                fut = executor.submit(download_one, u, abs_path)
                futures_map[fut] = rel_path
                return True

            with ThreadPoolExecutor(max_workers=10) as executor:
                futures = {}
                for _ in range(min(len(products) + 10, len(candidates))):
                    submit_next(executor, futures)

                while futures and len(downloaded_rel_paths) < len(products):
                    done = next(as_completed(list(futures.keys())))
                    rel_path = futures.pop(done)
                    if done.result():
                        downloaded_rel_paths.append(rel_path)
                    elif len(downloaded_rel_paths) + len(futures) < len(products):
                        submit_next(executor, futures)

            for idx, p in enumerate(products):
                if idx < len(downloaded_rel_paths):
                    p.image = downloaded_rel_paths[idx]
                elif downloaded_rel_paths:
                    p.image = downloaded_rel_paths[idx % len(downloaded_rel_paths)]

            Products.objects.bulk_update(products, ['image'])
            self.stdout.write(
                self.style.SUCCESS(
                    f'Updated {len(products)} products for {key} ({len(downloaded_rel_paths)} unique images downloaded).'
                )
            )
