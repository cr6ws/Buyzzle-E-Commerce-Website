import os
import requests
from django.core.files import File
from django.core.files.temp import NamedTemporaryFile
from shop.models import Product

# Define categories and products with Unsplash image URLs
categories = {
    'Musical Instrument': [
        {'name': 'Yamaha Acoustic Guitar', 'brand': 'Yamaha', 'price': 12000.00, 'description': 'High-quality acoustic guitar from Yamaha.', 'image_url': 'https://www.yupangco.com/storage/product-photos/WwBlg4L8wPKoBGSNuBHeEyqPgatn1igWfQTT74An.jpeg'},
        {'name': 'Casio Keyboard', 'brand': 'Casio', 'price': 10000.00, 'description': 'Portable keyboard with multiple functions.', 'image_url': 'https://crescendo.com.ph/cdn/shop/products/CT-X700_1_2048x.jpg?v=1636964060'},
        {'name': 'Fender Electric Guitar', 'brand': 'Fender', 'price': 12000.00, 'description': 'Electric guitar with a classic design.', 'image_url': 'https://www.jbmusic.com.ph/__resources/webdata/images/product-gallery/18219_6709.jpg'},
        {'name': 'Roland Drum Set', 'brand': 'Roland', 'price': 30000.00, 'description': 'Electronic drum set for professional use.', 'image_url': 'https://www.yupangco.com/storage/product-photos/bC2a9GSTdKAGSUiAbI7FAelruHkS3PxDBhppux8c.jpeg'},
        {'name': 'Yamaha Flute', 'brand': 'Yamaha', 'price': 10000.00, 'description': 'Silver-plated flute with excellent sound quality.', 'image_url': 'https://www.yupangco.com/storage/product-photos/YFL-212.jpg'},
    ],
    'Gadgets': [
        {'name': 'Apple iPhone 13', 'brand': 'Apple', 'price': 70000.00, 'description': 'Latest iPhone with advanced features.', 'image_url': 'https://powermaccenter.com/cdn/shop/files/iPhone_13_Midnight_PDP_Image_Position-1A__en-US.jpg?v=1722936725&width=1445'},
        {'name': 'Samsung Galaxy S21', 'brand': 'Samsung', 'price': 80000.00, 'description': 'High-end smartphone with a sleek design.', 'image_url': 'https://www.greentelcom.ph/wp-content/uploads/2022/05/SAMSUNG-G996B-DS-S21-PLUS-5G-8GB-256GB-PHANTOM-BLACK.jpg'},
        {'name': 'Sony WH-1000XM4', 'brand': 'Sony', 'price': 20000.00, 'description': 'Noise-canceling wireless headphones.', 'image_url': 'https://www.sony.com.ph/image/5d02da5df552836db894cead8a68f5f3?fmt=pjpeg&wid=330&bgcolor=FFFFFF&bgc=FFFFFF'},
        {'name': 'Apple Watch Series 7', 'brand': 'Apple', 'price': 25000.00, 'description': 'Smartwatch with health tracking features.', 'image_url': 'https://switch.com.ph/cdn/shop/products/Apple_Watch_Series_7_GPS_41mm_Midnight_Aluminum_Midnight_Sport_Band_PDP_Image_Position-1__PH.jpg?v=1635395948&width=4000'},
        {'name': 'Amazon Echo Dot', 'brand': 'Amazon', 'price': 30000.99, 'description': 'Smart speaker with Alexa.', 'image_url': 'https://ecommerce.datablitz.com.ph/cdn/shop/products/71xoR4A6q-L._AC_SL1000_800x.jpg?v=1677652250'},
    ],
    'Clothing': [
        {'name': 'Levi\'s Jeans', 'brand': 'Levi\'s', 'price': 5000.99, 'description': 'Classic denim jeans.', 'image_url': 'https://i5.walmartimages.com/seo/Signature-by-Levi-Strauss-Co-Men-s-Slim-Fit-Jeans_9165fe32-d537-4b7a-b9a4-92c9659aa3d0.8b653993926d1a593cd240591701f3c7.jpeg'},
        {'name': 'Nike Air Max', 'brand': 'Nike', 'price': 6000.00, 'description': 'Comfortable and stylish sneakers.', 'image_url': 'https://www.urbanathletics.com.ph/cdn/shop/files/AURORA_FZ5486-100_PHSRH000-2000.png?v=1732672750'},
        {'name': 'Adidas T-Shirt', 'brand': 'Adidas', 'price': 3000.00, 'description': 'Breathable sports t-shirt.', 'image_url': 'https://assets.adidas.com/images/w_600,f_auto,q_auto/5a01bce5a1c34033921fae610145dbdd_9366/Adicolor_3-Stripes_Tee_White_HK2912_01_laydown.jpg'},
        {'name': 'North Face Jacket', 'brand': 'North Face', 'price': 12000.00, 'description': 'Warm and durable jacket.', 'image_url': 'https://cdn-images.farfetch-contents.com/17/20/48/22/17204822_36051257_1000.jpg'},
        {'name': 'Ray-Ban Sunglasses', 'brand': 'Ray-Ban', 'price': 5000.00, 'description': 'Stylish and protective sunglasses.', 'image_url': 'https://images-cdn.ubuy.com.sa/67357481c942cb0f426e3cf8-ray-ban-meta-smart-glasses-wayfarer.jpg'},
    ],
    'Jewelry': [
        {'name': 'Tiffany & Co. Necklace', 'brand': 'Tiffany & Co.', 'price': 2000.00, 'description': 'Elegant silver necklace.', 'image_url': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSnAE00xlDFXICSjAMUVbhx-pTIpMi5cXj2lA&s'},
        {'name': 'Cartier Bracelet', 'brand': 'Cartier', 'price': 1000.00, 'description': 'Luxurious gold bracelet.', 'image_url': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSK8qtGU9bdphB8MOnQz2qZV6R4QGK0O073Zw&s'},
        {'name': 'Pandora Charm', 'brand': 'Pandora', 'price': 4000.00, 'description': 'Beautiful charm for bracelets.', 'image_url': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSyJ2sok64gzYF1TXJ5r-cyWoqTQ-qayU8-xw&s'},
        {'name': 'Swarovski Earrings', 'brand': 'Swarovski', 'price': 7500.00, 'description': 'Sparkling crystal earrings.', 'image_url': 'https://m.media-amazon.com/images/I/81JJd1sT0WL._AC_SL1500_.jpg'},
        {'name': 'Rolex Watch', 'brand': 'Rolex', 'price': 1000000.00, 'description': 'Luxury watch with precision engineering.', 'image_url': 'https://m.media-amazon.com/images/I/61DiSLhxIcS._AC_SL1000_.jpg'},
    ],
    'Books': [
        {'name': 'The Great Gatsby', 'brand': 'Penguin', 'price': 800.00, 'description': 'Classic novel by F. Scott Fitzgerald.', 'image_url': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSKi5lknrw7SIwZ01RQRqyvtXz2bFxrUsGVpA&s'},
        {'name': '1984', 'brand': 'Penguin', 'price': 905.00, 'description': 'Dystopian novel by George Orwell.', 'image_url': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSLjWBV589kP4-Y_DA8NL-p2HGoaY45Q0xiNw&s'},
        {'name': 'To Kill a Mockingbird', 'brand': 'HarperCollins', 'price': 1200.00, 'description': 'Novel by Harper Lee.', 'image_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/4/4f/To_Kill_a_Mockingbird_%28first_edition_cover%29.jpg/1200px-To_Kill_a_Mockingbird_%28first_edition_cover%29.jpg'},
        {'name': 'The Catcher in the Rye', 'brand': 'Little, Brown and Company', 'price': 500.00, 'description': 'Novel by J.D. Salinger.', 'image_url': 'https://images-na.ssl-images-amazon.com/images/S/compressed.photo.goodreads.com/books/1398034300i/5107.jpg'},
        {'name': 'Moby-Dick', 'brand': 'Penguin', 'price': 699.00, 'description': 'Novel by Herman Melville.', 'image_url': 'https://cdn.kobo.com/book-images/c6b00a81-d493-4d69-94ce-2ca407365797/1200/1200/False/moby-dick-618.jpg'},
    ],
}

# Function to download image from URL
def download_image(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        img_temp = NamedTemporaryFile()
        img_temp.write(response.content)
        img_temp.flush()
        return img_temp
    except Exception as e:
        print(f"Warning: Could not download image from {url}. Reason: {e}")
        return None

# Create and save product instances
for category, products in categories.items():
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
        if img_temp:
            product.image.save(f"{product_data['name'].replace(' ', '_').lower()}.jpg", File(img_temp))
            product.save()
        else:
            print(f"Skipped product '{product_data['name']}' due to image download failure.")