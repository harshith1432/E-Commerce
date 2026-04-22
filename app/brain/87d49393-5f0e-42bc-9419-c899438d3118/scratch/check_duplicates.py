from app import create_app, db
from app.models import Product
import collections

app = create_app()

def check_duplicates():
    with app.app_context():
        products = Product.query.all()
        names = [p.name for p in products]
        duplicatesByCount = collections.Counter(names)
        duplicates = [item for item, count in duplicatesByCount.items() if count > 1]
        
        if duplicates:
            print(f"Found duplicates: {duplicates}")
            for name in duplicates:
                count = duplicatesByCount[name]
                print(f"  - {name}: {count} occurrences")
        else:
            print("No duplicate products found.")
            
        print(f"Total products: {len(products)}")

if __name__ == "__main__":
    check_duplicates()
