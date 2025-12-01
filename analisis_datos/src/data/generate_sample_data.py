""
Sample data generator for supply chain optimization.

This script generates synthetic data that matches the expected format
for testing the supply chain optimization pipeline.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

def generate_sample_data(output_dir: str = "../data/raw") -> None:
    """
    Generate sample data for testing the supply chain optimization pipeline.
    
    Args:
        output_dir: Directory to save the generated data files
    """
    # Create output directory if it doesn't exist
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Create processed directory if it doesn't exist
    (output_path.parent / "processed").mkdir(exist_ok=True)
    
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Generate sample stores
    stores = pd.DataFrame({
        'id_tienda': [f'STORE_{i:03d}' for i in range(1, 6)],
        'ciudad': ['Bogota', 'Medellin', 'Cali', 'Barranquilla', 'Cartagena'],
        'tamaño_m2': np.random.randint(100, 500, size=5)
    })
    
    # Generate sample products
    products = pd.DataFrame({
        'id_producto': [f'PROD_{i:03d}' for i in range(1, 21)],
        'nombre': [f'Product {i}' for i in range(1, 21)],
        'costo_unitario': np.round(np.random.uniform(5, 100, 20), 2),
        'precio_venta': lambda x: np.round(x['costo_unitario'] * np.random.uniform(1.2, 2.0, 20), 2),
        'costo_almacenamiento_semanal': lambda x: np.round(x['costo_unitario'] * 0.01, 2)
    })
    
    # Generate historical sales data (last 180 days)
    end_date = datetime.today()
    start_date = end_date - timedelta(days=180)
    date_range = pd.date_range(start_date, end_date, freq='D')
    
    sales_data = []
    for date in date_range:
        for _, store in stores.iterrows():
            for _, product in products.iterrows():
                # Base sales with some seasonality and randomness
                base_sales = np.random.poisson(5)  # Base sales rate
                day_of_week = date.weekday()  # 0=Monday, 6=Sunday
                weekend_boost = 1.5 if day_of_week >= 5 else 1.0
                monthly_trend = 1 + (date.month % 12) * 0.05  # Slight monthly trend
                
                # Generate sales with some noise
                sales = int(max(0, base_sales * weekend_boost * monthly_trend * np.random.lognormal(0, 0.2)))
                
                if sales > 0:  # Only include days with sales
                    sales_data.append({
                        'fecha': date.strftime('%Y-%m-%d'),
                        'id_tienda': store['id_tienda'],
                        'id_producto': product['id_producto'],
                        'unidades_vendidas': sales
                    })
    
    sales = pd.DataFrame(sales_data)
    
    # Generate current inventory (random but related to sales patterns)
    inventory = []
    for _, store in stores.iterrows():
        for _, product in products.iterrows():
            # Get recent sales for this store-product combination
            recent_sales = sales[
                (sales['id_tienda'] == store['id_tienda']) & 
                (sales['id_producto'] == product['id_producto'])
            ]['unidades_vendidas'].tail(7)  # Last 7 days
            
            avg_daily_sales = recent_sales.mean() if not recent_sales.empty else 0
            current_stock = int(np.random.poisson(avg_daily_sales * 3))  # ~3 days of inventory
            
            inventory.append({
                'id_tienda': store['id_tienda'],
                'id_producto': product['id_producto'],
                'stock_actual': current_stock
            })
    
    inventory = pd.DataFrame(inventory)
    
    # Save the generated data
    stores.to_csv(output_path / 'maestro_tiendas.csv', index=False)
    products.to_csv(output_path / 'catalogo_productos.csv', index=False)
    sales.to_csv(output_path / 'ventas_historicas.csv', index=False)
    inventory.to_csv(output_path / 'inventario_actual.csv', index=False)
    
    print(f"Sample data generated in {output_dir}/")
    print(f"- Stores: {len(stores)}")
    print(f"- Products: {len(products)}")
    print(f"- Sales records: {len(sales):,}")
    print(f"- Inventory items: {len(inventory)}")

if __name__ == "__main__":
    generate_sample_data()
