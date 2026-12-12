import os
import requests
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.utils.text import slugify
from products.models import Category, Products


class Command(BaseCommand):
    help = 'Fetches 50 e-commerce products, downloads images, and dumps them into the DB'

    def handle(self, *args, **kwargs):
        self.stdout.write("Fetching product data from API...")
        api_url = "https://dummyjson.com" + "/products?limit=50"
        response = requests.get(api_url)

        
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
