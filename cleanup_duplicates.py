from app import create_app
from app.models import db, Product, OrderItem

def cleanup():
    app = create_app()
    with app.app_context():
        print("Starting database cleanup...")
        
        # Get all products
        products = Product.query.order_by(Product.id).all()
        
        seen_names = {}
        duplicates_to_remove = []
        items_reassigned_count = 0
        
        for product in products:
            normalized_name = product.name.strip().lower()
            
            if normalized_name in seen_names:
                # This is a duplicate
                kept_product = seen_names[normalized_name]
                
                # Find any order items pointing to this duplicate and point them to the kept one
                order_items = OrderItem.query.filter_by(product_id=product.id).all()
                for item in order_items:
                    item.product_id = kept_product.id
                    items_reassigned_count += 1
                
                duplicates_to_remove.append(product)
            else:
                # First time seeing this product name
                seen_names[normalized_name] = product
        
        # Remove the duplicates
        for dup in duplicates_to_remove:
            db.session.delete(dup)
        
        db.session.commit()
        
        print(f"Cleanup finished successfully!")
        print(f"- Unique products kept: {len(seen_names)}")
        print(f"- Duplicate products removed: {len(duplicates_to_remove)}")
        print(f"- Order items reassigned: {items_reassigned_count}")

if __name__ == "__main__":
    cleanup()
