import os
import shutil
from decimal import Decimal, ROUND_HALF_UP

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from products.models import Category, Products, ProductVariant


CATEGORY_IMAGE_POOL = {
    'Beauty': [
        'products/stock/cat-4.jpg',
        'products/stock/product-8.jpg',
        'products/essence-mascara-lash-princess.webp',
        'products/eyeshadow-palette-with-mirror.webp',
        'products/powder-canister.webp',
        'products/red-lipstick.webp',
        'products/red-nail-polish.webp',
    ],
    'Fragrances': [
        'products/calvin-klein-ck-one.webp',
        'products/chanel-coco-noir-eau-de.webp',
        'products/dior-jadore.webp',
        'products/dolce-shine-eau-de.webp',
        'products/gucci-bloom-eau-de.webp',
    ],
    'Furniture': [
        'products/stock/product-9.jpg',
        'products/annibale-colombo-bed.webp',
        'products/annibale-colombo-sofa.webp',
        'products/bedside-table-african-cherry.webp',
        'products/knoll-saarinen-executive-conference-chair.webp',
        'products/wooden-bathroom-sink-with-mirror.webp',
    ],
    'Groceries': [
        'products/apple.webp',
        'products/beef-steak.webp',
        'products/chicken-meat.webp',
        'products/cooking-oil.webp',
        'products/cucumber.webp',
        'products/eggs.webp',
        'products/fish-steak.webp',
        'products/green-bell-pepper.webp',
        'products/honey-jar.webp',
        'products/ice-cream.webp',
        'products/juice.webp',
        'products/kiwi.webp',
        'products/lemon.webp',
        'products/milk.webp',
        'products/mulberry.webp',
        'products/nescafe-coffee.webp',
        'products/potatoes.webp',
        'products/protein-powder.webp',
        'products/red-onions.webp',
        'products/rice.webp',
        'products/soft-drinks.webp',
        'products/strawberry.webp',
        'products/water.webp',
    ],
    'Home Decoration': [
        'products/stock/product-3.jpg',
        'products/decoration-swing.webp',
        'products/family-tree-photo-frame.webp',
        'products/house-showpiece-plant.webp',
        'products/plant-pot.webp',
        'products/table-lamp.webp',
    ],
    'Kitchen Accessories': [
        'products/bamboo-spatula.webp',
        'products/black-aluminium-cup.webp',
        'products/black-whisk.webp',
    ],
}

FASHION_IMAGES_BY_GENDER = {
    'M': [
        'products/mens-classic-crew-neck-t-shirt.jpg',
        'products/mens-slim-fit-oxford-shirt.jpg',
        'products/mens-essential-chino-shorts.jpg',
        'products/stock/product-2.jpg',
    ],
    'F': [
        'products/womens-floral-midi-wrap-dress.jpg',
        'products/womens-ribbed-knit-cardigan.jpg',
        'products/womens-high-rise-linen-blouse.jpg',
        'products/stock/cat-1.jpg',
        'products/stock/product-7.jpg',
    ],
    'B': [
        'products/boys-graphic-pullover-hoodie.jpg',
        'products/boys-striped-polo-t-shirt.jpg',
        'products/boys-twill-cargo-joggers.jpg',
        'products/stock/product-4.jpg',
    ],
    'G': [
        'products/girls-embroidered-cotton-sweatshirt.jpg',
        'products/girls-flared-denim-skater-dress.jpg',
        'products/girls-pastel-knit-pullover.jpg',
        'products/stock/cat-1.jpg',
    ],
}

CATEGORY_CATALOG_SPECS = {
    'Beauty': {
        'adjectives': ['Velvet', 'Radiant', 'Silk', 'Botanical', 'Luminous', 'Hydrating', 'Matte', 'Glow', 'Pure', 'Mineral'],
        'items': ['Lip Tint', 'Face Serum', 'Cleansing Balm', 'Nail Enamel', 'Compact Powder', 'Eye Liner', 'Blush Stick', 'Hydra Mist', 'Brow Gel', 'Night Cream', 'Sun Fluid', 'Mascara', 'Primer', 'Body Butter', 'Highlighter'],
        'base_price': Decimal('8.50'),
        'step': Decimal('1.25'),
    },
    'Fragrances': {
        'adjectives': ['Amber', 'Noir', 'Citrus', 'Oud', 'Rose', 'Cedar', 'Ocean', 'Velvet', 'Golden', 'Bloom'],
        'items': ['Eau de Parfum', 'Eau de Toilette', 'Body Mist', 'Cologne', 'Elixir', 'Perfume Oil', 'Fresh Spray', 'Reserve Blend', 'Essence', 'Travel Atomizer', 'Musk', 'Botanical Scent', 'Santal Mist', 'Night Parfum', 'Floral Mist'],
        'base_price': Decimal('18.00'),
        'step': Decimal('2.50'),
    },
    'Furniture': {
        'adjectives': ['Nordic', 'Oakwood', 'Minimalist', 'Heritage', 'Modern', 'Velvet', 'Walnut', 'Studio', 'Compact', 'Artisan'],
        'items': ['Accent Chair', 'Coffee Table', 'Bookshelf', 'Nightstand', 'Lounge Sofa', 'Writing Desk', 'Dining Bench', 'Side Cabinet', 'Bar Stool', 'TV Console', 'Bed Frame', 'Ottoman', 'Vanity Mirror', 'Shoe Rack', 'Reading Chair'],
        'base_price': Decimal('45.00'),
        'step': Decimal('5.50'),
    },
    'Groceries': {
        'adjectives': ['Organic', 'Farm Fresh', 'Artisan', 'Whole', 'Sun-Ripened', 'Pure', 'Select', 'Natural', 'Classic', 'Harvest'],
        'items': ['Extra Virgin Oil', 'Wildflower Honey', 'Arabica Coffee', 'Basmati Rice', 'Almond Milk', 'Berry Blend', 'Sea Salt Pack', 'Oat Granola', 'Green Tea', 'Spice Mix', 'Fruit Preserve', 'Dark Cocoa', 'Pasta Pack', 'Nut Butter', 'Citrus Juice'],
        'base_price': Decimal('3.99'),
        'step': Decimal('0.65'),
    },
    'Home Decoration': {
        'adjectives': ['Ceramic', 'Brass', 'Woven', 'Terracotta', 'Glass', 'Rustic', 'Sculpted', 'Ambient', 'Handcrafted', 'Boho'],
        'items': ['Table Lamp', 'Planter Pot', 'Photo Frame', 'Wall Mirror', 'Throw Cushion', 'Vase Set', 'Candle Holder', 'Faux Fern', 'Wall Clock', 'Table Runner', 'Lantern', 'Showpiece', 'Bookend Pair', 'Coaster Set', 'Tapestry'],
        'base_price': Decimal('9.00'),
        'step': Decimal('1.40'),
    },
    'Kitchen Accessories': {
        'adjectives': ['Bamboo', 'Stainless', 'Silicone', 'Cast Iron', 'Non-Stick', 'Chef', 'Ergonomic', 'Matte Black', 'Copper', 'Heavyweight'],
        'items': ['Spatula Set', 'Balloon Whisk', 'Mixing Bowl', 'Insulated Tumbler', 'Cutting Board', 'Measuring Cups', 'Colander', 'Garlic Press', 'Serving Spoon', 'Knife Sharpener', 'Spice Grinder', 'Baking Tray', 'Ladle', 'Peeler', 'Tongs'],
        'base_price': Decimal('6.50'),
        'step': Decimal('0.95'),
    },
}

FASHION_SPECS_BY_GENDER = {
    'M': {
        'prefix': "Men's",
        'adjectives': ['Classic', 'Slim Fit', 'Relaxed', 'Tailored', 'Essential', 'Heritage', 'Stretch', 'Everyday', 'Urban', 'Athletic'],
        'items': ['Crew T-Shirt', 'Oxford Shirt', 'Chino Shorts', 'Denim Jacket', 'Polo Shirt', 'Hoodie', 'Cargo Pants', 'Linen Shirt', 'Track Top', 'Sweater'],
    },
    'F': {
        'prefix': "Women's",
        'adjectives': ['Floral', 'Ribbed', 'Breezy', 'Tailored', 'Cropped', 'Pleated', 'Satin', 'Relaxed', 'Chic', 'Soft Knit'],
        'items': ['Midi Dress', 'Cardigan', 'Linen Blouse', 'Wide Trousers', 'Wrap Top', 'Skater Skirt', 'Trench Coat', 'Pullover', 'Cotton Tee', 'Blazer'],
    },
    'B': {
        'prefix': 'Boys',
        'adjectives': ['Active', 'Graphic', 'Striped', 'Durable', 'Playtime', 'Campus', 'Varsity', 'Cozy', 'Sport', 'Everyday'],
        'items': ['Pullover Hoodie', 'Polo Tee', 'Cargo Joggers', 'Denim Shorts', 'Zip Jacket', 'Cotton Tee', 'Track Pants', 'Sweatshirt', 'Check Shirt', 'Chinos'],
    },
    'G': {
        'prefix': 'Girls',
        'adjectives': ['Embroidered', 'Flared', 'Pastel', 'Sparkle', 'Cotton', 'Ruffled', 'Cozy', 'Floral', 'Breezy', 'Playful'],
        'items': ['Sweatshirt', 'Skater Dress', 'Knit Pullover', 'Denim Jacket', 'Pleated Skirt', 'Cotton Tee', 'Leggings Set', 'Cardigan', 'Sun Frock', 'Hoodie'],
    },
}

EXISTING_CATEGORY_RULES = [
    ('Beauty', ['mascara', 'eyeshadow', 'powder canister', 'lipstick', 'nail polish']),
    ('Fragrances', ['calvin klein', 'chanel', 'dior', 'dolce', 'gucci', 'eau de']),
    ('Furniture', ['bed', 'sofa', 'table', 'chair', 'sink']),
    ('Home Decoration', ['decoration', 'photo frame', 'showpiece', 'plant pot', 'table lamp']),
    ('Kitchen Accessories', ['spatula', 'aluminium cup', 'whisk']),
]


class Command(BaseCommand):
    help = 'Assign categories to existing uncategorized products and seed 150 products per category with stock images and 20 discounted items each.'

    def copy_stock_images(self):
        stock_dir = os.path.join(settings.MEDIA_ROOT, 'products', 'stock')
        os.makedirs(stock_dir, exist_ok=True)
        for fname in ['cat-1.jpg', 'cat-3.jpg', 'cat-4.jpg', 'product-2.jpg', 'product-3.jpg', 'product-4.jpg', 'product-7.jpg', 'product-8.jpg', 'product-9.jpg']:
            src = os.path.join(settings.BASE_DIR, 'static', 'img', fname)
            dst = os.path.join(stock_dir, fname)
            if os.path.exists(src) and not os.path.exists(dst):
                shutil.copy2(src, dst)

    def assign_existing_categories(self, categories):
        updated = 0
        for p in Products.objects.filter(category__isnull=True):
            lower_title = p.title.lower()
            target_name = 'Groceries'
            for cat_name, keywords in EXISTING_CATEGORY_RULES:
                if any(kw in lower_title for kw in keywords):
                    target_name = cat_name
                    break
            p.category = categories[target_name]
            p.save(update_fields=['category'])
            updated += 1

        # Fill any missing product image using a category-matched stock image
        fixed_images = 0
        for p in Products.objects.filter(image='') | Products.objects.filter(image__isnull=True):
            cat_name = p.category.name if p.category else 'Fashion'
            if cat_name == 'Fashion':
                img_path = FASHION_IMAGES_BY_GENDER.get(p.gender or 'M', FASHION_IMAGES_BY_GENDER['M'])[0]
            else:
                img_path = CATEGORY_IMAGE_POOL.get(cat_name, ['products/stock/product-2.jpg'])[0]
            p.image = img_path
            p.save(update_fields=['image'])
            fixed_images += 1

        return updated, fixed_images

    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.copy_stock_images()

        categories = {c.name: c for c in Category.objects.all()}
        updated_cats, fixed_imgs = self.assign_existing_categories(categories)
        self.stdout.write(f'Assigned categories to {updated_cats} existing products; filled {fixed_imgs} missing images.')

        existing_slugs = set(Products.objects.values_list('slug', flat=True))
        fashion_genders = ['M', 'F', 'B', 'G']
        total_created = 0
        total_variants = 0

        for cat_name, category in categories.items():
            products_to_create = []
            fashion_genders_for_batch = []

            if cat_name == 'Fashion':
                for idx in range(150):
                    gender = fashion_genders[idx % len(fashion_genders)]
                    spec = FASHION_SPECS_BY_GENDER[gender]
                    adj = spec['adjectives'][idx % len(spec['adjectives'])]
                    item = spec['items'][(idx // len(spec['adjectives'])) % len(spec['items'])]
                    title = f"{spec['prefix']} {adj} {item} Series {idx + 1}"
                    slug = slugify(title)
                    if slug in existing_slugs:
                        continue
                    existing_slugs.add(slug)

                    price = (Decimal('12.99') + Decimal(idx % 35) * Decimal('1.50')).quantize(Decimal('0.01'))
                    discount_price = (price * Decimal('0.80')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP) if idx < 20 else None
                    imgs = FASHION_IMAGES_BY_GENDER[gender]
                    img_path = imgs[idx % len(imgs)]
                    total_stock = 40 + (idx % 5) * 8

                    products_to_create.append(
                        Products(
                            category=category,
                            title=title,
                            slug=slug,
                            description=f'{title} crafted for comfort and durability under PrimePick Fashion.',
                            image=img_path,
                            price=price,
                            stock=total_stock,
                            discount_price=discount_price,
                            gender=gender,
                            is_active=True,
                        )
                    )
                    fashion_genders_for_batch.append(total_stock)
            else:
                spec = CATEGORY_CATALOG_SPECS[cat_name]
                imgs = CATEGORY_IMAGE_POOL[cat_name]
                for idx in range(150):
                    adj = spec['adjectives'][idx % len(spec['adjectives'])]
                    item = spec['items'][(idx // len(spec['adjectives'])) % len(spec['items'])]
                    title = f"{adj} {item} Edition {idx + 1}"
                    slug = slugify(title)
                    if slug in existing_slugs:
                        continue
                    existing_slugs.add(slug)

                    price = (spec['base_price'] + Decimal(idx % 30) * spec['step']).quantize(Decimal('0.01'))
                    discount_price = (price * Decimal('0.80')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP) if idx < 20 else None
                    img_path = imgs[idx % len(imgs)]

                    products_to_create.append(
                        Products(
                            category=category,
                            title=title,
                            slug=slug,
                            description=f'Quality {cat_name.lower()} item: {title}.',
                            image=img_path,
                            price=price,
                            stock=15 + (idx % 60),
                            discount_price=discount_price,
                            gender=None,
                            is_active=True,
                        )
                    )

            created_objs = Products.objects.bulk_create(products_to_create)
            total_created += len(created_objs)

            if cat_name == 'Fashion':
                variants_to_create = []
                for p, tot in zip(created_objs, fashion_genders_for_batch):
                    per_size = tot // 4
                    for size_code, _ in ProductVariant.SIZE_CHOICES:
                        variants_to_create.append(
                            ProductVariant(product=p, size=size_code, stock=per_size)
                        )
                ProductVariant.objects.bulk_create(variants_to_create)
                total_variants += len(variants_to_create)

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully seeded {total_created} products and {total_variants} Fashion variants across {len(categories)} categories.'
            )
        )
