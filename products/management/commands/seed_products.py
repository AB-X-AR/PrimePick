import os
import requests
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.conf import settings
from django.db import transaction
from django.utils.text import slugify
from products.models import Category, Products, ProductVariant


FASHION_PRODUCTS = [
    # Men ('M')
    {
        'title': "Men's Classic Crew-Neck T-Shirt",
        'gender': 'M',
        'price': Decimal('19.99'),
        'description': 'Soft combed cotton crew-neck t-shirt tailored for everyday wear.',
        'variant_stock': {'S': 15, 'M': 25, 'L': 20, 'XL': 12},
    },
    {
        'title': "Men's Slim Fit Oxford Shirt",
        'gender': 'M',
        'price': Decimal('34.99'),
        'description': 'Breathable woven Oxford button-down shirt with a tailored silhouette.',
        'variant_stock': {'S': 10, 'M': 18, 'L': 16, 'XL': 10},
    },
    {
        'title': "Men's Essential Chino Shorts",
        'gender': 'M',
        'price': Decimal('24.99'),
        'description': 'Stretch cotton-twill chino shorts for casual warm-weather comfort.',
        'variant_stock': {'S': 12, 'M': 20, 'L': 18, 'XL': 14},
    },
    # Women ('F')
    {
        'title': "Women's Floral Midi Wrap Dress",
        'gender': 'F',
        'price': Decimal('44.99'),
        'description': 'Lightweight wrap-front midi dress with a flattering tie waist.',
        'variant_stock': {'S': 14, 'M': 22, 'L': 16, 'XL': 10},
    },
    {
        'title': "Women's Ribbed Knit Cardigan",
        'gender': 'F',
        'price': Decimal('39.99'),
        'description': 'Cozy button-front ribbed knit cardigan ideal for layering.',
        'variant_stock': {'S': 12, 'M': 20, 'L': 15, 'XL': 11},
    },
    {
        'title': "Women's High-Rise Linen Blouse",
        'gender': 'F',
        'price': Decimal('29.99'),
        'description': 'Airy linen-blend relaxed blouse for effortless day-to-night styling.',
        'variant_stock': {'S': 16, 'M': 24, 'L': 18, 'XL': 12},
    },
    # Boys ('B')
    {
        'title': 'Boys Graphic Pullover Hoodie',
        'gender': 'B',
        'price': Decimal('22.99'),
        'description': 'Warm brushed-fleece pullover hoodie designed for active boys (ages 3-16).',
        'variant_stock': {'S': 18, 'M': 22, 'L': 16, 'XL': 10},
    },
    {
        'title': 'Boys Striped Polo T-Shirt',
        'gender': 'B',
        'price': Decimal('14.99'),
        'description': 'Classic pique-knit striped polo with ribbed collar and cuffs.',
        'variant_stock': {'S': 20, 'M': 25, 'L': 20, 'XL': 12},
    },
    {
        'title': 'Boys Twill Cargo Joggers',
        'gender': 'B',
        'price': Decimal('21.99'),
        'description': 'Durable cotton cargo joggers with elastic waistband and utility pockets.',
        'variant_stock': {'S': 14, 'M': 18, 'L': 15, 'XL': 9},
    },
    # Girls ('G')
    {
        'title': 'Girls Embroidered Cotton Sweatshirt',
        'gender': 'G',
        'price': Decimal('23.99'),
        'description': 'Soft French-terry sweatshirt with subtle floral embroidery (ages 3-16).',
        'variant_stock': {'S': 16, 'M': 20, 'L': 18, 'XL': 12},
    },
    {
        'title': 'Girls Flared Denim Skater Dress',
        'gender': 'G',
        'price': Decimal('26.99'),
        'description': 'Playful lightweight denim skater dress with side-seam pockets.',
        'variant_stock': {'S': 12, 'M': 18, 'L': 14, 'XL': 10},
    },
    {
        'title': 'Girls Pastel Knit Pullover',
        'gender': 'G',
        'price': Decimal('18.99'),
        'description': 'Comfortable pastel-toned knit pullover for everyday wear.',
        'variant_stock': {'S': 15, 'M': 22, 'L': 16, 'XL': 11},
    },
    # Unisex ('US')
    {
        'title': 'Unisex Oversized Fleece Hoodie',
        'gender': 'US',
        'price': Decimal('39.99'),
        'description': 'Relaxed-fit heavyweight fleece hoodie crafted for all genders.',
        'variant_stock': {'S': 20, 'M': 30, 'L': 25, 'XL': 15},
    },
    {
        'title': 'Unisex Heavyweight Drop-Shoulder Tee',
        'gender': 'US',
        'price': Decimal('9.49'),
        'description': 'Boxy-fit 240gsm cotton jersey t-shirt suitable for every wardrobe.',
        'variant_stock': {'S': 25, 'M': 35, 'L': 30, 'XL': 20},
    },
    {
        'title': 'Unisex All-Weather Windbreaker Jacket',
        'gender': 'US',
        'price': Decimal('49.99'),
        'description': 'Water-resistant packable windbreaker with adjustable drawcord hood.',
        'variant_stock': {'S': 10, 'M': 16, 'L': 14, 'XL': 10},
    },
]


class Command(BaseCommand):
    help = 'Seeds Fashion products (Men, Women, Boys, Girls, Unisex with sizes S, M, L, XL) and optional API products'

    def add_arguments(self, parser):
        parser.add_argument(
            '--skip-api',
            action='store_true',
            help='Skip fetching sample products from DummyJSON API',
        )

    @transaction.atomic
    def seed_fashion_products(self):
        fashion_category, _ = Category.objects.get_or_create(
            name='Fashion',
            defaults={
                'slug': 'fashion',
                'description': 'Clothing and apparel for Men, Women, Boys, Girls, and Unisex.',
                'is_active': True,
            },
        )

        created_products = 0
        created_variants = 0

        for item in FASHION_PRODUCTS:
            base_slug = slugify(item['title'])
            total_stock = sum(item['variant_stock'].values())
            product, created = Products.objects.get_or_create(
                slug=base_slug,
                defaults={
                    'category': fashion_category,
                    'title': item['title'],
                    'description': item['description'],
                    'price': item['price'],
                    'stock': total_stock,
                    'gender': item['gender'],
                    'is_active': True,
                },
            )
            if created:
                created_products += 1

            local_img_rel = f'products/{base_slug}.jpg'
            local_img_abs = os.path.join(settings.MEDIA_ROOT, local_img_rel)
            if not product.image and os.path.exists(local_img_abs):
                product.image = local_img_rel
                product.save(update_fields=['image'])

            for size_code, _ in ProductVariant.SIZE_CHOICES:
                _, variant_created = ProductVariant.objects.get_or_create(
                    product=product,
                    size=size_code,
                    defaults={'stock': item['variant_stock'].get(size_code, 10)},
                )
                if variant_created:
                    created_variants += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Fashion seeding complete: {created_products} products created, {created_variants} variants created."
            )
        )

    def handle(self, *args, **kwargs):
        self.seed_fashion_products()

        if kwargs.get('skip_api'):
            return

        self.stdout.write("Fetching product data from API...")
        api_url = "https://dummyjson.com" + "/products?limit=50"
        try:
            response = requests.get(api_url, timeout=10)
        except requests.RequestException as e:
            self.stdout.write(self.style.WARNING(f"Skipping API seed (network unavailable): {e}"))
            return

        
        if response.status_code != 200:
            self.stdout.write(self.style.ERROR("Failed to fetch data from API"))
            return

        data = response.json().get('products', [])
        created_count = 0

        for item in data:
            # 1. Create or get the Category (even though Products doesn't have a ForeignKey yet)
            cat_name = item.get('category', 'General').replace('-', ' ').title()
            Category.objects.get_or_create(
                name=cat_name,
                defaults={
                    'description': f'All products related to {cat_name}',
                    'is_active': True
                }
            )

            # 2. Prevent duplicate slugs if script is run multiple times
            title = item.get('title')
            base_slug = slugify(title)
            if Products.objects.filter(slug=base_slug).exists():
                self.stdout.write(f"Skipping duplicate: {title}")
                continue

            # 3. Initialize the Product instance
            product = Products(
                title=title,
                slug=base_slug,
                description=item.get('description', ''),
                price=Decimal(str(item.get('price', 0.00))),
                stock=item.get('stock', 0),
                is_active=True
            )

            # 4. Download the image and save it to the ImageField
            image_url = item.get('thumbnail')
            if image_url:
                try:
                    img_response = requests.get(image_url, timeout=10)
                    if img_response.status_code == 200:
                        # Extract file extension (fallback to .jpg)
                        ext = os.path.splitext(image_url)[1].split('?')[0] or '.jpg'
                        file_name = f"{base_slug}{ext}"
                        
                        # save=False prevents saving the model before all fields are ready
                        product.image.save(
                            file_name, 
                            ContentFile(img_response.content), 
                            save=False
                        )
                except requests.RequestException as e:
                    self.stdout.write(self.style.WARNING(f"Could not download image for {title}: {e}"))

            # 5. Save the complete record to SQL
            product.save()
            created_count += 1
            self.stdout.write(self.style.SUCCESS(f"[{created_count}/50] Saved: {title}"))

        self.stdout.write(self.style.SUCCESS(f"\nDone! Successfully imported {created_count} products."))
