from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Book, CartItem, Order, OrderItem, Quote, QuoteItem
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
import qrcode
from io import BytesIO
from datetime import datetime, timedelta
import uuid
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bookstore.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def generate_qr_code(data):
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    img_byte_array = BytesIO()
    img.save(img_byte_array, format='PNG')
    img_byte_array.seek(0)
    return img_byte_array

def generate_pdf(document_type, document_data, document_number):
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Header
    p.setFont("Helvetica-Bold", 16)
    p.drawString(100, height - 100, f"BookStore {document_type.upper()}")
    p.setFont("Helvetica", 12)
    p.drawString(100, height - 120, f"{document_type.title()} Number: {document_number}")
    p.drawString(100, height - 140, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    # Customer Info
    p.drawString(100, height - 170, f"Customer: {current_user.username}")
    p.drawString(100, height - 190, f"Email: {current_user.email}")
    
    # Items
    y_position = height - 230
    p.setFont("Helvetica-Bold", 12)
    p.drawString(100, y_position, "Item")
    p.drawString(300, y_position, "Qty")
    p.drawString(350, y_position, "Price")
    p.drawString(420, y_position, "Total")
    
    y_position -= 30
    p.setFont("Helvetica", 10)
    
    for item in document_data['items']:
        p.drawString(100, y_position, item['title'])
        p.drawString(300, y_position, str(item['quantity']))
        p.drawString(350, y_position, f"R{item['price']:.2f}")
        p.drawString(420, y_position, f"R{item['total']:.2f}")
        y_position -= 20
        
        if y_position < 100:
            p.showPage()
            y_position = height - 100
    
    # Total
    y_position -= 30
    p.setFont("Helvetica-Bold", 12)
    p.drawString(350, y_position, "Total:")
    p.drawString(420, y_position, f"R{document_data['total_amount']:.2f}")
    
    # QR Code
    qr_data = f"{document_type.upper()}-{document_number}-{document_data['total_amount']}"
    qr_img = generate_qr_code(qr_data)
    p.drawImage(ImageReader(qr_img), 100, y_position - 150, width=100, height=100)
    
    p.showPage()
    p.save()
    buffer.seek(0)
    return buffer

@app.route('/')
def index():
    books = Book.query.filter(Book.stock > 0).limit(8).all()
    return render_template('index.html', books=books)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered')
            return redirect(url_for('register'))
        
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        remember = True if request.form.get('remember') else False
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid username or password')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/books')
def books():
    page = request.args.get('page', 1, type=int)
    books = Book.query.filter(Book.stock > 0).paginate(page=page, per_page=12)
    return render_template('books.html', books=books)

@app.route('/add_to_cart/<int:book_id>', methods=['POST'])
@login_required
def add_to_cart(book_id):
    book = Book.query.get_or_404(book_id)
    quantity = int(request.form.get('quantity', 1))
    
    if quantity > book.stock:
        flash('Not enough stock available')
        return redirect(url_for('books'))
    
    cart_item = CartItem.query.filter_by(user_id=current_user.id, book_id=book_id).first()
    
    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = CartItem(user_id=current_user.id, book_id=book_id, quantity=quantity)
        db.session.add(cart_item)
    
    db.session.commit()
    flash('Book added to cart!')
    return redirect(url_for('cart'))

@app.route('/cart')
@login_required
def cart():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    total = sum(item.quantity * item.book.price for item in cart_items)
    return render_template('cart.html', cart_items=cart_items, total=total)

@app.route('/update_cart/<int:item_id>', methods=['POST'])
@login_required
def update_cart(item_id):
    cart_item = CartItem.query.get_or_404(item_id)
    
    if cart_item.user_id != current_user.id:
        flash('Unauthorized action')
        return redirect(url_for('cart'))
    
    action = request.form.get('action')
    
    if action == 'update':
        quantity = int(request.form.get('quantity', 1))
        if quantity <= 0:
            db.session.delete(cart_item)
        else:
            cart_item.quantity = quantity
    elif action == 'remove':
        db.session.delete(cart_item)
    
    db.session.commit()
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    
    if not cart_items:
        flash('Your cart is empty')
        return redirect(url_for('cart'))
    
    total = sum(item.quantity * item.book.price for item in cart_items)
    
    if request.method == 'POST':
        # Create order
        order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        order = Order(order_number=order_number, user_id=current_user.id, total_amount=total)
        db.session.add(order)
        db.session.flush()  # Get order ID
        
        # Create order items and update stock
        for cart_item in cart_items:
            order_item = OrderItem(
                order_id=order.id,
                book_id=cart_item.book_id,
                quantity=cart_item.quantity,
                price=cart_item.book.price
            )
            db.session.add(order_item)
            
            # Update book stock
            cart_item.book.stock -= cart_item.quantity
        
        # Clear cart
        CartItem.query.filter_by(user_id=current_user.id).delete()
        
        db.session.commit()
        flash('Order placed successfully!')
        return redirect(url_for('order_confirmation', order_id=order.id))
    
    return render_template('checkout.html', cart_items=cart_items, total=total)

@app.route('/generate_quote', methods=['POST'])
@login_required
def generate_quote():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    
    if not cart_items:
        flash('Your cart is empty')
        return redirect(url_for('cart'))
    
    total = sum(item.quantity * item.book.price for item in cart_items)
    quote_number = f"QUO-{uuid.uuid4().hex[:8].upper()}"
    valid_until = datetime.now() + timedelta(days=30)
    
    quote = Quote(quote_number=quote_number, user_id=current_user.id, 
                 total_amount=total, valid_until=valid_until)
    db.session.add(quote)
    db.session.flush()
    
    for cart_item in cart_items:
        quote_item = QuoteItem(
            quote_id=quote.id,
            book_id=cart_item.book_id,
            quantity=cart_item.quantity,
            price=cart_item.book.price
        )
        db.session.add(quote_item)
    
    db.session.commit()
    flash('Quote generated successfully!')
    return redirect(url_for('view_quote', quote_id=quote.id))

@app.route('/quote/<int:quote_id>')
@login_required
def view_quote(quote_id):
    quote = Quote.query.get_or_404(quote_id)
    
    if quote.user_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized access')
        return redirect(url_for('index'))
    
    return render_template('quote.html', quote=quote)

@app.route('/quote/<int:quote_id>/pdf')
@login_required
def download_quote_pdf(quote_id):
    quote = Quote.query.get_or_404(quote_id)
    
    if quote.user_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized access')
        return redirect(url_for('index'))
    
    document_data = {
        'items': [{
            'title': item.book.title,
            'quantity': item.quantity,
            'price': item.price,
            'total': item.quantity * item.price
        } for item in quote.items],
        'total_amount': quote.total_amount
    }
    
    pdf_buffer = generate_pdf('quote', document_data, quote.quote_number)
    return send_file(pdf_buffer, as_attachment=True, 
                    download_name=f'quote_{quote.quote_number}.pdf', 
                    mimetype='application/pdf')

@app.route('/order/<int:order_id>')
@login_required
def order_confirmation(order_id):
    order = Order.query.get_or_404(order_id)
    
    if order.user_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized access')
        return redirect(url_for('index'))
    
    return render_template('order.html', order=order)

@app.route('/order/<int:order_id>/invoice')
@login_required
def download_invoice_pdf(order_id):
    order = Order.query.get_or_404(order_id)
    
    if order.user_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized access')
        return redirect(url_for('index'))
    
    document_data = {
        'items': [{
            'title': item.book.title,
            'quantity': item.quantity,
            'price': item.price,
            'total': item.quantity * item.price
        } for item in order.items],
        'total_amount': order.total_amount
    }
    
    pdf_buffer = generate_pdf('invoice', document_data, order.order_number)
    return send_file(pdf_buffer, as_attachment=True, 
                    download_name=f'invoice_{order.order_number}.pdf', 
                    mimetype='application/pdf')

@app.route('/orders')
@login_required
def orders():
    user_orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('orders.html', orders=user_orders)

@app.route('/quotes')
@login_required
def quotes():
    user_quotes = Quote.query.filter_by(user_id=current_user.id).order_by(Quote.created_at.desc()).all()
    return render_template('quotes.html', quotes=user_quotes)

# Admin routes
@app.route('/admin')
@login_required
def admin():
    if not current_user.is_admin:
        flash('Access denied')
        return redirect(url_for('index'))
    
    books = Book.query.all()
    orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    return render_template('admin.html', books=books, orders=orders)

@app.route('/admin/add_book', methods=['POST'])
@login_required
def add_book():
    if not current_user.is_admin:
        flash('Access denied')
        return redirect(url_for('index'))
    
    title = request.form['title']
    author = request.form['author']
    isbn = request.form['isbn']
    price = float(request.form['price'])
    stock = int(request.form['stock'])
    description = request.form['description']
    
    book = Book(title=title, author=author, isbn=isbn, price=price, 
                stock=stock, description=description)
    db.session.add(book)
    db.session.commit()
    
    flash('Book added successfully!')
    return redirect(url_for('admin'))

@app.route('/admin/update_stock/<int:book_id>', methods=['POST'])
@login_required
def update_stock(book_id):
    if not current_user.is_admin:
        flash('Access denied')
        return redirect(url_for('index'))
    
    book = Book.query.get_or_404(book_id)
    stock_change = int(request.form['stock_change'])
    book.stock += stock_change
    db.session.commit()
    
    flash('Stock updated successfully!')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create admin user if not exists
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', email='admin@bookstore.com', is_admin=True)
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
        
        # Add sample books if none exist
        if not Book.query.first():
            sample_books = [
                Book(title='The Great Gatsby', author='F. Scott Fitzgerald', 
                     isbn='9780743273565', price=12.99, stock=50,
                     description='A classic novel of the Jazz Age'),
                Book(title='To Kill a Mockingbird', author='Harper Lee', 
                     isbn='9780061120084', price=14.99, stock=30,
                     description='A gripping story of racial injustice'),
                Book(title='1984', author='George Orwell', 
                     isbn='9780451524935', price=10.99, stock=25,
                     description='Dystopian social science fiction novel'),
            ]
            db.session.add_all(sample_books)
            db.session.commit()
    
    app.run(debug=True, host='0.0.0.0')

