import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.models import db, Product, ProductImage, Order, User, OrderItem, ContactMessage
from app.utils.decorators import admin_required

admin = Blueprint('admin', __name__)

@admin.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_users = User.query.count()
    total_orders = Order.query.count()
    total_revenue = db.session.query(db.func.sum(Order.total_price)).scalar() or 0
    unread_messages = ContactMessage.query.filter_by(is_read=False).count()
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()
    return render_template('admin/dashboard.html', 
                           total_users=total_users, 
                           total_orders=total_orders, 
                           total_revenue=total_revenue,
                           unread_messages=unread_messages,
                           recent_orders=recent_orders)

@admin.route('/products')
@login_required
@admin_required
def manage_products():
    products = Product.query.filter_by(is_deleted=False).all()
    return render_template('admin/products.html', products=products)

@admin.route('/product/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_product():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        price = float(request.form.get('price'))
        stock = int(request.form.get('stock'))
        category = request.form.get('category')
        
        # New detailed fields
        brand = request.form.get('brand')
        model_number = request.form.get('model_number')
        material = request.form.get('material')
        usage_instructions = request.form.get('usage_instructions')
        video_url = request.form.get('video_url')
        specifications = request.form.get('specifications')
        is_published = True if request.form.get('is_published') else False
        if request.form.get('submit_action') == 'draft':
            is_published = False
        
        # Handle main image
        image_file = request.files.get('image')
        main_filename = None
        if image_file:
            main_filename = secure_filename(image_file.filename)
            image_file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], main_filename))
        
        new_product = Product(
            name=name,
            description=description,
            price=price,
            stock=stock,
            category=category,
            brand=brand,
            model_number=model_number,
            material=material,
            usage_instructions=usage_instructions,
            video_url=video_url,
            is_published=is_published,
            specifications=specifications,
            image=main_filename
        )
        db.session.add(new_product)
        db.session.flush() # To get the product ID for gallery images
        
        # Handle gallery images
        gallery_images = request.files.getlist('gallery')
        for g_file in gallery_images:
            if g_file and g_file.filename:
                g_filename = f"gallery_{new_product.id}_{secure_filename(g_file.filename)}"
                g_file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], g_filename))
                new_image = ProductImage(product_id=new_product.id, image_url=g_filename)
                db.session.add(new_image)
        
        db.session.commit()
        flash('Product added successfully with all details!', 'success')
        return redirect(url_for('admin.manage_products'))
    return render_template('admin/add_product.html')

@admin.route('/product/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_product(id):
    product = Product.query.get_or_404(id)
    if request.method == 'POST':
        product.name = request.form.get('name')
        product.description = request.form.get('description')
        product.price = float(request.form.get('price'))
        product.stock = int(request.form.get('stock'))
        product.category = request.form.get('category')
        
        # Update new detailed fields
        product.brand = request.form.get('brand')
        product.model_number = request.form.get('model_number')
        product.material = request.form.get('material')
        product.usage_instructions = request.form.get('usage_instructions')
        product.video_url = request.form.get('video_url')
        product.specifications = request.form.get('specifications')
        product.is_published = True if request.form.get('is_published') else False
        
        # Update main image
        image_file = request.files.get('image')
        if image_file:
            filename = secure_filename(image_file.filename)
            image_file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            product.image = filename
        
        # Handle new gallery images
        gallery_images = request.files.getlist('gallery')
        for g_file in gallery_images:
            if g_file and g_file.filename:
                g_filename = f"gallery_{product.id}_{secure_filename(g_file.filename)}"
                g_file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], g_filename))
                new_image = ProductImage(product_id=product.id, image_url=g_filename)
                db.session.add(new_image)
        
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin.manage_products'))
    return render_template('admin/edit_product.html', product=product)

@admin.route('/product/delete/<int:id>')
@login_required
@admin_required
def delete_product(id):
    product = Product.query.get_or_404(id)
    product.is_deleted = True
    db.session.commit()
    flash('Product moved to trash!', 'info')
    return redirect(url_for('admin.manage_products'))

@admin.route('/orders')
@login_required
@admin_required
def manage_orders():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('admin/orders.html', orders=orders)

@admin.route('/order/status/<int:id>', methods=['POST'])
@login_required
@admin_required
def update_order_status(id):
    order = Order.query.get_or_404(id)
    order.status = request.form.get('status')
    db.session.commit()
    flash('Order status updated!', 'success')
    return redirect(url_for('admin.manage_orders'))

@admin.route('/users')
@login_required
@admin_required
def manage_users():
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@admin.route('/messages')
@login_required
@admin_required
def messages():
    messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    return render_template('admin/messages.html', messages=messages)

@admin.route('/message/update/<int:id>', methods=['POST'])
@login_required
@admin_required
def update_message(id):
    message = ContactMessage.query.get_or_404(id)
    message.status = request.form.get('status')
    message.admin_note = request.form.get('admin_note')
    if message.status in ['Resolved', 'Closed']:
        message.is_read = True
    db.session.commit()
    flash('Message ticket updated!', 'success')
    return redirect(url_for('admin.messages'))

@admin.route('/message/delete/<int:id>')
@login_required
@admin_required
def delete_message(id):
    message = ContactMessage.query.get_or_404(id)
    db.session.delete(message)
    db.session.commit()
    flash('Message deleted.', 'info')
    return redirect(url_for('admin.messages'))
