from flask import Flask, jsonify, request
from datetime import datetime, timedelta
from sqlalchemy import func

app = Flask(__name__)

@app.route('/api/companies/<int:company_id>/alerts/low-stock', methods=['GET'])
def low_stock_alerts(company_id):
    # Define recent sales window
    days_window = 30
    recent_date = datetime.utcnow() - timedelta(days=days_window)

    # Query all inventory for products in the company warehouses
    # Assuming relationships: company->warehouses->inventory->products
    # Also joining sales and supplier info; pseudocode-like for brevity

    results = db.session.query(
        Product.id.label('product_id'),
        Product.name.label('product_name'),
        Product.sku,
        Warehouse.id.label('warehouse_id'),
        Warehouse.name.label('warehouse_name'),
        Inventory.quantity.label('current_stock'),
        Product.low_stock_threshold.label('threshold'),
        Supplier.id.label('supplier_id'),
        Supplier.name.label('supplier_name'),
        Supplier.contact_email.label('supplier_email'),
        func.count(Sale.id).label('sales_count'),
        (func.count(Sale.id) / days_window).label('avg_daily_sales')
    ).join(Inventory, Inventory.product_id == Product.id
    ).join(Warehouse, Warehouse.id == Inventory.warehouse_id
    ).join(Sale, (Sale.product_id == Product.id) & (Sale.warehouse_id == Warehouse.id) & (Sale.timestamp >= recent_date)
    ).join(SupplierProduct, SupplierProduct.product_id == Product.id
    ).join(Supplier, Supplier.id == SupplierProduct.supplier_id
    ).filter(Warehouse.company_id == company_id
    ).group_by(Product.id, Warehouse.id, Supplier.id).all()

    alerts = []
    for row in results:
        # Skip products without recent sales (sales_count == 0)
        if row.sales_count == 0:
            continue
        # Check stock against threshold
        if row.current_stock < row.threshold:
            days_until_stockout = (row.current_stock / row.avg_daily_sales) if row.avg_daily_sales > 0 else None
            alerts.append({
                "product_id": row.product_id,
                "product_name": row.product_name,
                "sku": row.sku,
                "warehouse_id": row.warehouse_id,
                "warehouse_name": row.warehouse_name,
                "current_stock": row.current_stock,
                "threshold": row.threshold,
                "days_until_stockout": round(days_until_stockout, 1) if days_until_stockout else None,
                "supplier": {
                    "id": row.supplier_id,
                    "name": row.supplier_name,
                    "contact_email": row.supplier_email
                }
            })

    return jsonify({
        "alerts": alerts,
        "total_alerts": len(alerts)
    })
