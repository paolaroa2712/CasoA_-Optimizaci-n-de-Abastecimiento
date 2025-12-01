"""
Main script for running the supply chain optimization pipeline.

This script loads the data, trains forecasting models, optimizes inventory levels,
and generates order recommendations.
"""
import os
import sys
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta

# Add the project root to the Python path
project_root = str(Path(__file__).parent.parent)
if project_root not in sys.path:
    sys.path.append(project_root)

from src.models.forecasting import DemandForecaster
from src.models.optimization import InventoryOptimizer
from src.data.load_data import load_and_preprocess_data

def run_pipeline(
    data_dir: str = "../data/raw",
    output_dir: str = "../data/processed",
    forecast_horizon: int = 7,
    service_level: float = 0.95,
    lead_time_days: int = 1,
    review_period_days: int = 1
) -> None:
    """
    Run the complete supply chain optimization pipeline.
    
    Args:
        data_dir: Directory containing input data files
        output_dir: Directory to save output files
        forecast_horizon: Number of days to forecast ahead
        service_level: Desired service level (0-1)
        lead_time_days: Supplier lead time in days
        review_period_days: Time between inventory reviews in days
    """
    start_time = datetime.now()
    print(f"Starting supply chain optimization pipeline at {start_time}")
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    print("\n" + "="*80)
    print("1. Loading and preprocessing data...")
    print("="*80)
    
    try:
        # Load and preprocess data
        data = load_and_preprocess_data(
            sales_path='ventas_historicas.csv',
            inventory_path='inventario_actual.csv',
            products_path='catalogo_productos.csv',
            stores_path='maestro_tiendas.csv',
            data_dir=data_dir
        )
        
        sales = data['sales']
        inventory = data['inventory']
        products = data['products']
        stores = data['stores']
        
        print(f"\nData Summary:")
        print(f"- Sales records: {len(sales):,}")
        print(f"- Products: {len(products):,}")
        print(f"- Stores: {len(stores):,}")
        print(f"- Inventory items: {len(inventory):,}")
        
        # Save processed data
        sales.to_csv(f"{output_dir}/processed_sales.csv", index=False)
        print(f"\nSaved processed data to {output_dir}/processed_sales.csv")
        
    except Exception as e:
        print(f"\nError loading or preprocessing data: {str(e)}")
        raise

    print("\n" + "="*80)
    print("2. Training forecasting models and generating predictions...")
    print("="*80)
    
    try:
        # Initialize and train demand forecaster
        forecaster = DemandForecaster()
        forecast_results = forecaster.train_and_forecast(
            sales_data=sales,
            forecast_horizon=forecast_horizon
        )
        
        # Save forecast results
        forecast_file = f"{output_dir}/forecast_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        forecast_results.to_csv(forecast_file, index=False)
        print(f"\nSaved forecast results to {forecast_file}")
        
    except Exception as e:
        print(f"\nError during forecasting: {str(e)}")
        raise

    print("\n" + "="*80)
    print("3. Calculating optimal order quantities...")
    print("="*80)
    
    try:
        # Initialize inventory optimizer
        optimizer = InventoryOptimizer(
            forecast_results=forecast_results,
            current_inventory=inventory,
            product_info=products,
            store_info=stores,
            service_level=service_level,
            lead_time_days=lead_time_days,
            review_period_days=review_period_days
        )
        
        # Calculate optimal order quantities
        order_recommendations = optimizer.calculate_optimal_order_quantities()
        
        # Save order recommendations
        orders_file = f"{output_dir}/order_recommendations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        order_recommendations.to_csv(orders_file, index=False)
        print(f"\nSaved order recommendations to {orders_file}")
        
        # Print summary statistics
        total_orders = order_recommendations['cantidad_ordenar'].sum()
        total_value = (order_recommendations['cantidad_ordenar'] * 
                      order_recommendations['costo_unitario']).sum()
        
        print("\n" + "="*80)
        print("Optimization Complete - Summary")
        print("="*80)
        print(f"Total items to order: {int(total_orders):,}")
        print(f"Total order value: ${total_value:,.2f}")
        print(f"Average days of inventory: {order_recommendations['dias_inventario'].mean():.1f} days")
        print(f"Service level target: {service_level*100:.1f}%")
        
    except Exception as e:
        print(f"\nError during optimization: {str(e)}")
        raise
    
    # Calculate and print total runtime
    end_time = datetime.now()
    runtime = end_time - start_time
    print(f"\nPipeline completed in {runtime.total_seconds():.1f} seconds")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Run supply chain optimization pipeline')
    parser.add_argument('--data-dir', type=str, default="../data/raw",
                        help='Directory containing input data files')
    parser.add_argument('--output-dir', type=str, default="../data/processed",
                        help='Directory to save output files')
    parser.add_argument('--forecast-horizon', type=int, default=7,
                        help='Number of days to forecast ahead')
    parser.add_argument('--service-level', type=float, default=0.95,
                        help='Desired service level (0-1)')
    parser.add_argument('--lead-time-days', type=int, default=1,
                        help='Supplier lead time in days')
    parser.add_argument('--review-period-days', type=int, default=1,
                        help='Time between inventory reviews in days')
    
    args = parser.parse_args()
    
    run_pipeline(
        data_dir=args.data_dir,
        output_dir=args.output_dir,
        forecast_horizon=args.forecast_horizon,
        service_level=args.service_level,
        lead_time_days=args.lead_time_days,
        review_period_days=args.review_period_days
    )