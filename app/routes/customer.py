import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, session, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash
from app.models import db, Product, Order, OrderItem, User, ContactMessage

customer = Blueprint('customer', __name__)

@customer.route('/')
def index():
    featured_products = Product.query.filter_by(is_deleted=False, is_published=True).limit(4).all()
    return render_template('customer/index.html', featured_products=featured_products)

@customer.route('/shop')
def shop():
    search = request.args.get('search')
    category = request.args.get('category')
    query = Product.query.filter_by(is_deleted=False, is_published=True)
    
    if search:
        query = query.filter(Product.name.ilike(f'%{search}%'))
    if category:
        query = query.filter(Product.category == category)
        
    products = query.all()
    categories = db.session.query(Product.category).filter(Product.category != None, Product.is_deleted == False, Product.is_published == True).distinct().all()
    categories = [c[0] for c in categories]
    
    return render_template('customer/shop.html', products=products, categories=categories)

@customer.route('/product/<int:id>')
def product_detail(id):
    product = Product.query.filter_by(id=id, is_deleted=False, is_published=True).first_or_404()
    return render_template('customer/product_detail.html', product=product)

@customer.route('/add_to_cart/<int:id>')
def add_to_cart(id):
    if 'cart' not in session:
        session['cart'] = {}
    
    cart = session['cart']
    id_str = str(id)
    
    if id_str in cart:
        cart[id_str] += 1
    else:
        cart[id_str] = 1
    
    session['cart'] = cart
    session.modified = True
    flash('Product added to cart!', 'success')
    return redirect(url_for('customer.shop'))

@customer.route('/cart')
def view_cart():
    cart = session.get('cart', {})
    cart_items = []
    total = 0
    for product_id, quantity in cart.items():
        product = Product.query.get(int(product_id))
        if product:
            item_total = product.price * quantity
            total += item_total
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'total': item_total
            })
    return render_template('customer/cart.html', cart_items=cart_items, total=total)

@customer.route('/remove_from_cart/<int:id>')
def remove_from_cart(id):
    cart = session.get('cart', {})
    id_str = str(id)
    if id_str in cart:
        del cart[id_str]
        session['cart'] = cart
        session.modified = True
    return redirect(url_for('customer.view_cart'))

@customer.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    # Direct purchase logic
    product_id = request.args.get('product_id', type=int)
    direct_product = None
    if product_id:
        direct_product = Product.query.get_or_404(product_id)
        if direct_product.stock <= 0:
            flash(f'Sorry, {direct_product.name} is currently out of stock.', 'warning')
            return redirect(url_for('customer.product_detail', id=product_id))
    
    cart = session.get('cart', {})
    if not cart and not direct_product:
        flash('Your cart is empty!', 'warning')
        return redirect(url_for('customer.shop'))
    
    total = 0
    checkout_items = []
    
    if direct_product:
        total = direct_product.price
        checkout_items.append({'product': direct_product, 'quantity': 1})
    else:
        for p_id, quantity in cart.items():
            product = Product.query.get(int(p_id))
            if product:
                total += product.price * quantity
                checkout_items.append({'product': product, 'quantity': quantity})

    if request.method == 'POST':
        # Check stock again before finalizing
        for item in checkout_items:
            if item['product'].stock < item['quantity']:
                flash(f'Sorry, insufficient stock for {item['product'].name}', 'danger')
                return redirect(url_for('customer.view_cart'))

        # Create Order
        new_order = Order(
            user_id=current_user.id,
            total_price=total,
            status='Pending',
            name=request.form.get('name', ''),
            address=request.form.get('address', ''),
            city=request.form.get('city', ''),
            postal_code=request.form.get('postal_code', '')
        )
        db.session.add(new_order)
        db.session.flush() # Get order ID

        for item in checkout_items:
            order_item = OrderItem(
                order_id=new_order.id,
                product_id=item['product'].id,
                quantity=item['quantity'],
                unit_price=item['product'].price
            )
            # Update stock
            item['product'].stock -= item['quantity']
            db.session.add(order_item)
        
        db.session.commit()
        
        # Only clear cart if this was a cart purchase
        if not direct_product:
            session.pop('cart', None)
            
        flash('Order placed successfully! Thank you for shopping with Gravity Store.', 'success')
        return redirect(url_for('customer.order_history'))

    return render_template('customer/checkout.html', total=total, checkout_items=checkout_items, is_direct=bool(direct_product))

@customer.route('/orders')
@login_required
def order_history():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('customer/order_history.html', orders=orders)

@customer.route('/order/track/<int:id>')
@login_required
def track_order(id):
    order = Order.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    return render_template('customer/order_track.html', order=order)

@customer.route('/order/details/<int:id>')
@login_required
def order_details(id):
    order = Order.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    return render_template('customer/order_details.html', order=order)

@customer.route('/profile')
@login_required
def profile():
    return render_template('customer/profile.html')

@customer.route('/profile/update', methods=['POST'])
@login_required
def update_profile():
    name = request.form.get('name')
    email = request.form.get('email')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    if not name or not email:
        flash('Name and Email are required fields.', 'danger')
        return redirect(url_for('customer.profile'))
    
    # Check if email is already taken by another user
    existing_user = User.query.filter_by(email=email).first()
    if existing_user and existing_user.id != current_user.id:
        flash('Email address is already in use by another account.', 'warning')
        return redirect(url_for('customer.profile'))
    
    current_user.name = name
    current_user.email = email
    
    if new_password:
        if new_password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('customer.profile'))
        if len(new_password) < 6:
            flash('Password must be at least 6 characters long.', 'warning')
            return redirect(url_for('customer.profile'))
        current_user.password = generate_password_hash(new_password, method='pbkdf2:sha256')
    
    db.session.commit()
    flash('Your profile has been updated successfully!', 'success')
    return redirect(url_for('customer.profile'))

@customer.route('/profile/avatar', methods=['POST'])
@login_required
def update_avatar():
    avatar_file = request.files.get('avatar')
    if avatar_file:
        filename = secure_filename(f"user_{current_user.id}_{avatar_file.filename}")
        avatar_file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
        current_user.avatar = filename
        db.session.commit()
        flash('Profile picture updated!', 'success')
    return redirect(url_for('customer.profile'))

# Support Pages
@customer.route('/about')
def about():
    return render_template('customer/about.html')

@customer.route('/privacy')
def privacy():
    return render_template('customer/privacy.html')

@customer.route('/terms')
def terms():
    return render_template('customer/terms.html')

@customer.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        if not all([name, email, subject, message]):
            flash('All fields are required.', 'warning')
            return redirect(url_for('customer.contact'))
            
        new_msg = ContactMessage(
            name=name,
            email=email,
            subject=subject,
            message=message
        )
        db.session.add(new_msg)
        db.session.commit()
        
        flash('Thank you for your message! Our team will get back to you within 24 hours.', 'success')
        return redirect(url_for('customer.contact'))
    return render_template('customer/contact.html')

@customer.route('/shipping')
def shipping():
    return render_template('customer/shipping.html')

@customer.route('/returns')
def returns():
    return render_template('customer/returns.html')

@customer.route('/size-guide')
def size_guide():
    return render_template('customer/size_guide.html')
