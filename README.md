# PrimePick — E-Commerce Django Web Application

**PrimePick** is a modular, full-featured E-Commerce platform built with Python and Django. Designed for general retail across multiple categories, it covers the complete shopping lifecycle from product discovery and wishlist management to cart operations, checkout, and payment integration.

---

## Features

- **User Authentication (`accounts`)**: Registration, login, logout, and customer profile management.
- **Product Catalog (`products`)**: Category browsing, product listings, detailed product views, search, and stock inventory tracking.
- **Shopping Cart (`cart`)**: Add items, update quantities, remove items, and calculate dynamic totals.
- **Wishlist (`wishlist`)**: Save and manage favorite products.
- **Checkout & Orders (`orders`)**: Shipping address capture, order summaries, order placement, and order history.
- **Payments (`payments`)**: Payment gateway integration (Stripe/Razorpay test environment) and payment status tracking.
- **Reviews & Ratings (`reviews`)**: Verified customer product ratings and comments.

---

## Tech Stack

- **Backend**: Python 3, Django
- **Database**: SQLite (Development) / PostgreSQL (Production)
- **Frontend**: HTML5, CSS3, Bootstrap (MultiShop Template), JavaScript, jQuery
- **Media Handling**: Pillow
- **Version Control**: Git & GitHub

---

## Project Architecture

```text
primepick/
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── primepick/          # Main project configuration (settings.py, urls.py)
├── accounts/           # User authentication & profiles
├── products/           # Products, categories, search & inventory
├── cart/               # Shopping cart logic
├── orders/             # Checkout & order management
├── payments/           # Payment gateway integration
├── reviews/            # Product ratings & reviews
├── wishlist/           # Saved favorite products
│
├── templates/          # Modular Django HTML templates
│   ├── base.html
│   ├── includes/       # Reusable navbar & footer components
│   ├── accounts/
│   ├── products/
│   ├── cart/
│   ├── orders/
│   ├── payments/
│   ├── reviews/
│   └── wishlist/
│
├── static/             # CSS, JS, images & vendor libraries
└── media/              # User & admin uploaded product images
```

---

## Local Setup & Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/AB-X-AR/PrimePick.git
   cd PrimePick
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create an admin superuser**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```
   Visit `http://127.0.0` in your browser.
