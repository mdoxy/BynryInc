from decimal import Decimal, InvalidOperation
from flask import request, jsonify
from sqlalchemy.exc import IntegrityError

@app.route('/api/products', methods=['POST'])
def create_product():
    """
    Endpoint to create a new product with inventory details across multiple warehouses.
    
    Expects JSON with:
    - name (optional string)
    - sku (string, unique)
    - price (decimal as string or float)
    - inventories (list of {warehouse_id, quantity} dictionaries)

    Returns: JSON response with product ID or error message.
    """

    data = request.get_json()

    # Check for required fields
    required = ['sku', 'price', 'inventories']
    missing_fields = [field for field in required if field not in data]
    if missing_fields:
        return jsonify({"error": f"Missing fields: {', '.join(missing_fields)}"}), 400

    # Validate SKU uniqueness
    if Product.query.filter_by(sku=data['sku']).first():
        return jsonify({"error": "SKU must be unique"}), 400

    # Validate price is correctly formatted decimal
    try:
        price = Decimal(str(data['price']))
    except (InvalidOperation, ValueError):
        return jsonify({"error": "Invalid price format"}), 400

    try:
        # Create product (name is optional)
        product = Product(
            name=data.get('name'),
            sku=data['sku'],
            price=price
        )
        db.session.add(product)
        db.session.flush()  # To get product.id before adding inventory

        # Add inventory for all warehouses
        for inv in data['inventories']:
            inventory_record = Inventory(
                product_id=product.id,
                warehouse_id=inv['warehouse_id'],
                quantity=inv['quantity']
            )
            db.session.add(inventory_record)

        db.session.commit()  # Commit all at once for atomicity

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Database integrity error"}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Unexpected error: {str(e)}"}), 500

    return jsonify({"message": "Product created", "product_id": product.id}), 201
