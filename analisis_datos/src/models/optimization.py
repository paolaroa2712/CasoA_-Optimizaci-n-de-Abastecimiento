"""
Inventory optimization module for supply chain management.
"""
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, List
from scipy.stats import norm
import warnings

# Suppress warnings
warnings.filterwarnings('ignore')

class InventoryOptimizer:
    """
    A class for optimizing inventory levels based on demand forecasts.
    
    This class provides methods to calculate optimal order quantities
    considering demand uncertainty and business constraints.
    """
    
    def __init__(
        self,
        forecast_results: pd.DataFrame,
        current_inventory: pd.DataFrame,
        product_info: pd.DataFrame,
        store_info: pd.DataFrame,
        service_level: float = 0.95,  # Desired service level
        lead_time_days: int = 1,      # Lead time in days
        review_period_days: int = 1,  # Review period in days
    ):
        """
        Initialize the InventoryOptimizer with relevant data.
        
        Args:
            forecast_results: DataFrame with demand forecasts
            current_inventory: DataFrame with current inventory levels
            product_info: DataFrame with product information
            store_info: DataFrame with store information
            service_level: Desired service level (0-1)
            lead_time_days: Supplier lead time in days
            review_period_days: Time between inventory reviews in days
        """
        self.forecast = forecast_results.copy()
        self.inventory = current_inventory.copy()
        self.products = product_info.set_index('id_producto')
        self.stores = store_info.set_index('id_tienda')
        self.service_level = service_level
        self.lead_time_days = lead_time_days
        self.review_period_days = review_period_days
        
        # Calculate z-score for desired service level
        try:
            self.z_score = norm.ppf(service_level)
        except:
            self.z_score = 1.96  # Default to 95% confidence if calculation fails
        
        if not 0 < service_level < 1:
            raise ValueError("Service level must be between 0 and 1")
    
    def _calculate_safety_stock(
        self, 
        demand_std: float, 
        lead_time: int, 
        review_period: int = 1
    ) -> float:
        """Calculate safety stock based on demand variability and lead time."""
        return self.z_score * demand_std * np.sqrt(lead_time + review_period)
    
    def _calculate_eoq(
        self, 
        demand: float, 
        order_cost: float, 
        holding_cost: float
    ) -> float:
        """Calculate Economic Order Quantity (EOQ)."""
        if holding_cost <= 0:
            return demand  # Fallback to demand if holding cost is zero or negative
        return np.sqrt((2 * demand * order_cost) / holding_cost)
    
    def _calculate_order_quantity(
        self, 
        forecast: float,
        current_stock: float,
        safety_stock: float,
        min_order_qty: int = 1,
        order_multiple: int = 1
    ) -> int:
        """Calculate order quantity considering current stock and safety stock."""
        # Calculate reorder point
        reorder_point = forecast + safety_stock
        
        # Calculate order quantity
        order_qty = max(0, reorder_point - current_stock)
        
        # Apply minimum order quantity and order multiple
        order_qty = max(min_order_qty, order_qty)
        if order_multiple > 1:
            remainder = order_qty % order_multiple
            if remainder > 0:
                order_qty += (order_multiple - remainder)
        
        return int(order_qty)
    
    def calculate_optimal_order_quantities(self) -> pd.DataFrame:
        """
        Calculate optimal order quantities for each store-product combination.
        
        Returns:
            DataFrame with order recommendations
        """
        print("\nCalculating optimal order quantities...")
        
        # Ensure we have the required columns
        required_forecast_cols = {
            'id_tienda', 'id_producto', 'fecha_forecast', 
            'demand_forecast', 'demand_lower', 'demand_upper', 'std_error'
        }
        missing_cols = required_forecast_cols - set(self.forecast.columns)
        if missing_cols:
            raise ValueError(f"Missing required columns in forecast data: {missing_cols}")
        
        # Group by store and product to get daily forecasts
        daily_forecasts = self.forecast.groupby(
            ['id_tienda', 'id_producto', 'fecha_forecast']
        ).agg({
            'demand_forecast': 'mean',
            'std_error': 'mean'
        }).reset_index()
        
        # Calculate weekly forecasts by summing daily forecasts for the next 7 days
        weekly_forecasts = daily_forecasts.groupby(
            ['id_tienda', 'id_producto']
        ).agg({
            'demand_forecast': 'sum',
            'std_error': lambda x: np.sqrt((x**2).sum())  # Combine std errors
        }).reset_index()
        
        # Merge with current inventory
        merged = weekly_forecasts.merge(
            self.inventory,
            on=['id_tienda', 'id_producto'],
            how='left'
        )
        
        # Fill missing inventory with 0 (assume out of stock)
        merged['stock_actual'] = merged['stock_actual'].fillna(0).astype(int)
        
        # Add product information
        merged = merged.merge(
            self.products[['nombre', 'categoria', 'costo_unitario', 'precio_venta', 'costo_almacenamiento_semanal']],
            left_on='id_producto',
            right_index=True,
            how='left'
        )
        
        # Add store information
        merged = merged.merge(
            self.stores[['ciudad', 'tamaño_m2']],
            left_on='id_tienda',
            right_index=True,
            how='left'
        )
        
        # Calculate safety stock
        merged['safety_stock'] = self._calculate_safety_stock(
            merged['std_error'],
            lead_time=self.lead_time_days,
            review_period=self.review_period_days
        )
        
        # Calculate reorder point
        merged['reorder_point'] = merged['demand_forecast'] + merged['safety_stock']
        
        # Calculate profit margin and other metrics
        merged['costo_total'] = merged['costo_unitario'] * merged['demand_forecast']
        merged['ingresos_esperados'] = merged['precio_venta'] * merged['demand_forecast']
        merged['margen_bruto'] = merged['ingresos_esperados'] - merged['costo_total']
        
        # Calculate optimal order quantity
        merged['cantidad_ordenar'] = merged.apply(
            lambda x: self._calculate_order_quantity(
                forecast=x['demand_forecast'],
                current_stock=x['stock_actual'],
                safety_stock=x['safety_stock'],
                min_order_qty=1,  # Minimum order quantity
                order_multiple=1   # Order multiple (e.g., cases of 12)
            ),
            axis=1
        )
        
        # Calculate inventory metrics
        merged['nivel_inventario_objetivo'] = merged['demand_forecast'] + merged['safety_stock']
        merged['dias_inventario'] = (merged['stock_actual'] / merged['demand_forecast'].replace(0, 1)).clip(0, 365)
        
        # Calculate inventory value and costs
        merged['valor_inventario_actual'] = merged['stock_actual'] * merged['costo_unitario']
        merged['costo_almacenamiento_anual'] = merged['valor_inventario_actual'] * 0.2  # 20% annual holding cost
        
        # Calculate service level metrics
        merged['nivel_servicio_objetivo'] = self.service_level
        
        # Define the output columns in a logical order
        output_columns = [
            # Identifiers
            'id_tienda', 'id_producto', 'nombre', 'categoria',
            'ciudad', 'tamaño_m2',
            
            # Forecast information
            'fecha_forecast', 'demand_forecast', 'std_error',
            'safety_stock', 'reorder_point',
            
            # Current inventory
            'stock_actual', 'dias_inventario', 'valor_inventario_actual',
            
            # Order recommendations
            'cantidad_ordenar', 'nivel_inventario_objetivo',
            
            # Financial metrics
            'costo_unitario', 'precio_venta', 'margen_bruto',
            'costo_almacenamiento_semanal', 'costo_almacenamiento_anual',
            
            # Service level
            'nivel_servicio_objetivo'
        ]
        
        # Select and reorder columns
        result = merged[[col for col in output_columns if col in merged.columns]]
        
        # Sort the results
        result = result.sort_values(['id_tienda', 'id_producto'])
        
        print(f"Calculated order quantities for {len(result)} store-product combinations")
        
        return result
