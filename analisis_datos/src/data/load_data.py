"""
Data loading and preprocessing utilities for the supply chain optimization project.
"""
import pandas as pd
from typing import Dict, Any, Optional
from pathlib import Path


def load_and_preprocess_data(
    sales_path: str,
    inventory_path: str,
    products_path: str,
    stores_path: str,
    data_dir: Optional[str] = None
) -> Dict[str, pd.DataFrame]:
    """
    Load and preprocess all required data sources.
    
    Args:
        sales_path: Path to sales data CSV file
        inventory_path: Path to inventory data CSV file
        products_path: Path to products catalog CSV file
        stores_path: Path to stores data CSV file
        data_dir: Optional base directory for relative paths
        
    Returns:
        Dictionary containing preprocessed DataFrames:
        - 'sales': Historical sales data
        - 'inventory': Current inventory levels
        - 'products': Product catalog
        - 'stores': Store information
    """
    # Handle relative paths
    if data_dir:
        data_path = Path(data_dir)
        sales_path = data_path / sales_path
        inventory_path = data_path / inventory_path
        products_path = data_path / products_path
        stores_path = data_path / stores_path
    
    print(f"Loading data from: {sales_path}")
    
    # Load data with appropriate data types
    sales = pd.read_csv(
        sales_path,
        parse_dates=['fecha'],
        dtype={
            'id_tienda': str,
            'id_producto': str,
            'unidades_vendidas': int
        }
    )
    
    inventory = pd.read_csv(
        inventory_path,
        dtype={
            'id_tienda': str,
            'id_producto': str,
            'stock_actual': int
        }
    )
    
    products = pd.read_csv(
        products_path,
        dtype={
            'id_producto': str,
            'nombre': str,
            'categoria': str,
            'costo_unitario': float,
            'precio_venta': float,
            'costo_almacenamiento_semanal': float
        }
    )
    
    stores = pd.read_csv(
        stores_path,
        dtype={
            'id_tienda': str,
            'ciudad': str,
            'tamaño_m2': float
        }
    )
    
    # Basic data validation
    _validate_sales_data(sales)
    _validate_inventory_data(inventory)
    _validate_products_data(products)
    _validate_stores_data(stores)
    
    # Preprocess sales data
    sales = sales.sort_values(['fecha', 'id_tienda', 'id_producto'])
    
    # Ensure all product IDs in inventory exist in products
    missing_products = set(inventory['id_producto']) - set(products['id_producto'])
    if missing_products:
        print(f"Warning: {len(missing_products)} product IDs in inventory not found in products catalog")
    
    # Ensure all store IDs in inventory exist in stores
    missing_stores = set(inventory['id_tienda']) - set(stores['id_tienda'])
    if missing_stores:
        print(f"Warning: {len(missing_stores)} store IDs in inventory not found in stores")
    
    # Add category information to sales data for analysis
    sales = sales.merge(
        products[['id_producto', 'categoria']],
        on='id_producto',
        how='left'
    )
    
    # Add city information to sales data for analysis
    sales = sales.merge(
        stores[['id_tienda', 'ciudad']],
        on='id_tienda',
        how='left'
    )
    
    # Add day of week and month for time series analysis
    sales['dia_semana'] = sales['fecha'].dt.day_name()
    sales['mes'] = sales['fecha'].dt.month_name()
    
    print("\nData Summary:")
    print(f"- Sales data: {len(sales):,} records from {sales['fecha'].min().date()} to {sales['fecha'].max().date()}")
    print(f"- Stores: {len(stores)}")
    print(f"- Products: {len(products)} across {products['categoria'].nunique()} categories")
    print(f"- Inventory items: {len(inventory)}")
    
    return {
        'sales': sales,
        'inventory': inventory,
        'products': products,
        'stores': stores
    }


def _validate_sales_data(df: pd.DataFrame) -> None:
    """Validate sales data structure and content."""
    required_columns = {'fecha', 'id_tienda', 'id_producto', 'unidades_vendidas'}
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns in sales data: {missing}")
    
    if df['unidades_vendidas'].min() < 0:
        raise ValueError("Sales quantities cannot be negative")


def _validate_inventory_data(df: pd.DataFrame) -> None:
    """Validate inventory data structure and content."""
    required_columns = {'id_tienda', 'id_producto', 'stock_actual'}
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns in inventory data: {missing}")
    
    if df['stock_actual'].min() < 0:
        raise ValueError("Inventory levels cannot be negative")


def _validate_products_data(df: pd.DataFrame) -> None:
    """Validate products data structure and content."""
    required_columns = {
        'id_producto', 'nombre', 'categoria', 'costo_unitario', 
        'precio_venta', 'costo_almacenamiento_semanal'
    }
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns in products data: {missing}")
    
    if (df['costo_unitario'] <= 0).any():
        raise ValueError("Product costs must be positive")
    
    if (df['precio_venta'] <= 0).any():
        raise ValueError("Product prices must be positive")
    
    if (df['precio_venta'] <= df['costo_unitario']).any():
        raise ValueError("Sale price must be greater than cost")


def _validate_stores_data(df: pd.DataFrame) -> None:
    """Validate stores data structure and content."""
    required_columns = {'id_tienda', 'ciudad', 'tamaño_m2'}
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns in stores data: {missing}")
    
    if (df['tamaño_m2'] <= 0).any():
        raise ValueError("Store size must be positive")