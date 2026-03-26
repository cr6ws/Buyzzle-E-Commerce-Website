import os
import requests
from django.core.files import File
from django.core.files.temp import NamedTemporaryFile
from shop.models import Product

# Define new categories and products with image URLs
new_categories = {
    'Toys': [
        {'name': 'Lego Classic Set', 'brand': 'Lego', 'price': 1500.00, 'description': 'Creative building blocks for kids.', 'image_url': 'https://m.media-amazon.com/images/I/81e0+8b5QPL._AC_SL1500_.jpg'},
        {'name': 'Barbie Doll', 'brand': 'Mattel', 'price': 1200.00, 'description': 'Classic Barbie doll with accessories.', 'image_url': 'https://m.media-amazon.com/images/I/71z1x+Q5HkL._AC_SL1500_.jpg'},
        {'name': 'Hot Wheels Track Set', 'brand': 'Hot Wheels', 'price': 2000.00, 'description': 'Exciting track set for racing cars.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'NERF Blaster', 'brand': 'NERF', 'price': 2500.00, 'description': 'Foam dart blaster for action-packed fun.', 'image_url': 'https://m.media-amazon.com/images/I/81X4k6J4PPL._AC_SL1500_.jpg'},
        {'name': 'Play-Doh Set', 'brand': 'Play-Doh', 'price': 800.00, 'description': 'Colorful modeling clay for creativity.', 'image_url': 'https://m.media-amazon.com/images/I/81z7c2VZl-L._AC_SL1500_.jpg'},
        {'name': 'RC Car', 'brand': 'Traxxas', 'price': 5000.00, 'description': 'Remote-controlled car for outdoor fun.', 'image_url': 'https://m.media-amazon.com/images/I/81z8+9b5QPL._AC_SL1500_.jpg'},
        {'name': 'Puzzle Set', 'brand': 'Ravensburger', 'price': 1000.00, 'description': 'Challenging puzzle for all ages.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Stuffed Animal', 'brand': 'Gund', 'price': 600.00, 'description': 'Soft and cuddly stuffed animal.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Board Game', 'brand': 'Hasbro', 'price': 1500.00, 'description': 'Fun board game for family nights.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Action Figure', 'brand': 'Marvel', 'price': 1200.00, 'description': 'Detailed action figure for collectors.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
    ],
    'Home Decor': [
        {'name': 'Wall Clock', 'brand': 'Seiko', 'price': 3000.00, 'description': 'Elegant wall clock for your home.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Table Lamp', 'brand': 'Philips', 'price': 2500.00, 'description': 'Stylish table lamp for lighting.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Vase', 'brand': 'Ikea', 'price': 1200.00, 'description': 'Decorative vase for flowers.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Cushion Cover', 'brand': 'H&M Home', 'price': 800.00, 'description': 'Soft cushion cover for comfort.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Wall Art', 'brand': 'DecoArt', 'price': 5000.00, 'description': 'Beautiful wall art for decoration.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Rug', 'brand': 'Home Depot', 'price': 7000.00, 'description': 'Soft and durable rug.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Curtains', 'brand': 'Target', 'price': 4000.00, 'description': 'Elegant curtains for your windows.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Mirror', 'brand': 'Wayfair', 'price': 6000.00, 'description': 'Decorative mirror for your home.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Candles', 'brand': 'Yankee Candle', 'price': 1500.00, 'description': 'Scented candles for ambiance.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Photo Frame', 'brand': 'Amazon Basics', 'price': 1000.00, 'description': 'Stylish photo frame for memories.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
    ],
    'Sports': [
        {'name': 'Football', 'brand': 'Nike', 'price': 1500.00, 'description': 'Durable football for outdoor play.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Basketball', 'brand': 'Spalding', 'price': 2000.00, 'description': 'Professional-grade basketball.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Tennis Racket', 'brand': 'Wilson', 'price': 5000.00, 'description': 'Lightweight tennis racket for all levels.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Yoga Mat', 'brand': 'Liforme', 'price': 3000.00, 'description': 'Non-slip yoga mat for workouts.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Cricket Bat', 'brand': 'SG', 'price': 4000.00, 'description': 'Premium cricket bat for players.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Dumbbell Set', 'brand': 'Bowflex', 'price': 10000.00, 'description': 'Adjustable dumbbell set for strength training.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Running Shoes', 'brand': 'Adidas', 'price': 6000.00, 'description': 'Comfortable running shoes for athletes.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Cycling Helmet', 'brand': 'Giro', 'price': 2500.00, 'description': 'Protective helmet for cycling.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Golf Club Set', 'brand': 'Callaway', 'price': 20000.00, 'description': 'Complete golf club set for enthusiasts.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Boxing Gloves', 'brand': 'Everlast', 'price': 3000.00, 'description': 'Durable boxing gloves for training.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
    ],
    'Accessories': [
        {'name': 'Wristwatch', 'brand': 'Casio', 'price': 5000.00, 'description': 'Stylish wristwatch for daily wear.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Sunglasses', 'brand': 'Ray-Ban', 'price': 7000.00, 'description': 'Trendy sunglasses for sunny days.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Handbag', 'brand': 'Michael Kors', 'price': 15000.00, 'description': 'Elegant handbag for women.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Wallet', 'brand': 'Tommy Hilfiger', 'price': 3000.00, 'description': 'Compact wallet for men.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Scarf', 'brand': 'Gucci', 'price': 8000.00, 'description': 'Luxurious scarf for all seasons.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Belt', 'brand': 'Hugo Boss', 'price': 4000.00, 'description': 'High-quality leather belt.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Earrings', 'brand': 'Tiffany & Co.', 'price': 12000.00, 'description': 'Elegant earrings for special occasions.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Backpack', 'brand': 'North Face', 'price': 6000.00, 'description': 'Durable backpack for travel.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Hat', 'brand': 'New Era', 'price': 2000.00, 'description': 'Stylish hat for casual wear.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Necklace', 'brand': 'Pandora', 'price': 10000.00, 'description': 'Beautiful necklace for gifting.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
    ],
    'Automotive': [
        {'name': 'Car Cover', 'brand': 'Covercraft', 'price': 5000.00, 'description': 'Protective car cover for all weather.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Car Vacuum Cleaner', 'brand': 'Black+Decker', 'price': 3000.00, 'description': 'Portable vacuum cleaner for cars.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Seat Covers', 'brand': 'FH Group', 'price': 7000.00, 'description': 'Comfortable seat covers for cars.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Car Air Freshener', 'brand': 'Little Trees', 'price': 500.00, 'description': 'Refreshing air freshener for cars.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'GPS Navigator', 'brand': 'Garmin', 'price': 15000.00, 'description': 'Reliable GPS navigation system.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Dash Cam', 'brand': 'Nextbase', 'price': 10000.00, 'description': 'High-definition dash camera for safety.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Tire Inflator', 'brand': 'Slime', 'price': 4000.00, 'description': 'Portable tire inflator for emergencies.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Car Battery Charger', 'brand': 'NOCO', 'price': 8000.00, 'description': 'Efficient car battery charger.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Steering Wheel Cover', 'brand': 'SEG Direct', 'price': 2000.00, 'description': 'Comfortable steering wheel cover.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
        {'name': 'Car Organizer', 'brand': 'Drive Auto Products', 'price': 3000.00, 'description': 'Convenient organizer for car storage.', 'image_url': 'https://m.media-amazon.com/images/I/81Xz3m5pYFL._AC_SL1500_.jpg'},
    ],
}

# Function to download image from URL
def download_image(url):
    img_temp = NamedTemporaryFile()
    img_temp.write(requests.get(url).content)
    img_temp.flush()
    return img_temp

# Create and save product instances
for category, products in new_categories.items():
    for product_data in products:
        product = Product(
            name=product_data['name'],
            brand=product_data['brand'],
            price=product_data['price'],
            category=category,
            stock=10,  # Default stock value
            description=product_data['description']
        )
        img_temp = download_image(product_data['image_url'])
        product.image.save(f"{product_data['name'].replace(' ', '_').lower()}.jpg", File(img_temp))
        product.save()