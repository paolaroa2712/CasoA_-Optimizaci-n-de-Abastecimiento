"""
Demand forecasting module for supply chain optimization.
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, Tuple
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.exponential_smoothing import ExponentialSmoothing as ExpSmoothing
import warnings
from datetime import datetime, timedelta

# Suppress warnings
warnings.filterwarnings('ignore')

class DemandForecaster:
    """
    A class for forecasting demand using time series analysis.
    
    This class provides methods to train forecasting models and generate
    demand predictions with confidence intervals.
    """
    
    def __init__(self, model_params: Optional[Dict[str, Any]] = None):
        """
        Initialize the DemandForecaster with optional model parameters.
        
        Args:
            model_params: Dictionary of parameters for the forecasting model.
        """
        self.model_params = model_params or {
            'trend': 'add',
            'seasonal': 'add',
            'seasonal_periods': 7,  # Weekly seasonality
            'damped_trend': True,
            'initialization_method': 'estimated'
        }
        self.models = {}  # Store trained models by (store_id, product_id)
    
    def _prepare_time_series(self, df: pd.DataFrame) -> pd.Series:
        """Convert sales data to a regular time series with daily frequency."""
        # Ensure we have a complete date range
        date_range = pd.date_range(
            start=df['fecha'].min(), 
            end=df['fecha'].max(),
            freq='D'
        )
        
        # Create a complete time series with all dates
        ts = df.set_index('fecha')['unidades_vendidas']\
               .reindex(date_range)
        
        # Forward fill missing values (assume no sales on those days)
        ts = ts.fillna(0)
        
        return ts
    
    def _fit_forecast_model(self, ts: pd.Series) -> Tuple[Any, pd.DataFrame]:
        """Fit a forecasting model and generate predictions."""
        try:
            # Use a simpler model if we have limited data
            if len(ts) < 28:  # Less than 4 weeks of data
                model = ExponentialSmoothing(
                    ts,
                    trend='add',
                    seasonal=None,
                    initialization_method='estimated'
                ).fit()
            else:
                model = ExponentialSmoothing(
                    ts,
                    **self.model_params
                ).fit()
            
            # Generate forecast with confidence intervals
            forecast_steps = 7  # Forecast 1 week ahead
            forecast = model.get_forecast(steps=forecast_steps)
            pred_mean = forecast.predicted_mean
            pred_ci = forecast.conf_int()
            
            return model, pd.DataFrame({
                'forecast': pred_mean,
                'lower': pred_ci.iloc[:, 0],
                'upper': pred_ci.iloc[:, 1]
            })
            
        except Exception as e:
            # Fallback to simple moving average if model fails
            window = min(7, len(ts) // 2 or 1)
            forecast = ts.rolling(window=window, min_periods=1).mean().iloc[-1]
            
            return None, pd.DataFrame({
                'forecast': [forecast] * 7,
                'lower': [max(0, forecast * 0.7)] * 7,
                'upper': [forecast * 1.3] * 7
            })
    
    def train_and_forecast(
        self,
        sales_data: pd.DataFrame,
        forecast_horizon: int = 7
    ) -> pd.DataFrame:
        """
        Train forecasting models and generate predictions with confidence intervals.
        
        Args:
            sales_data: DataFrame containing historical sales data with columns:
                       ['fecha', 'id_tienda', 'id_producto', 'unidades_vendidas']
            forecast_horizon: Number of days to forecast ahead (default: 7)
            
        Returns:
            DataFrame with forecasted demand and confidence intervals
        """
        results = []
        
        # Ensure date is in datetime format
        sales_data['fecha'] = pd.to_datetime(sales_data['fecha'])
        
        # Get unique store-product combinations
        store_products = sales_data[['id_tienda', 'id_producto']].drop_duplicates()
        total_combinations = len(store_products)
        
        print(f"Generating forecasts for {total_combinations} store-product combinations...")
        
        for idx, (_, row) in enumerate(store_products.iterrows(), 1):
            store_id = row['id_tienda']
            product_id = row['id_producto']
            
            # Filter data for this store-product combination
            mask = (
                (sales_data['id_tienda'] == store_id) & 
                (sales_data['id_producto'] == product_id)
            )
            product_sales = sales_data[mask].copy()
            
            # Skip if no sales data
            if product_sales.empty:
                continue
                
            # Prepare time series
            try:
                ts = self._prepare_time_series(product_sales)
                
                # Skip if not enough data
                if len(ts) < 7:  # At least one week of data needed
                    continue
                
                # Fit model and get forecast
                model, forecast_df = self._fit_forecast_model(ts)
                
                # Store results
                forecast_dates = pd.date_range(
                    start=ts.index.max() + timedelta(days=1),
                    periods=forecast_horizon,
                    freq='D'
                )
                
                for i, date in enumerate(forecast_dates):
                    if i >= len(forecast_df):
                        break
                        
                    results.append({
                        'id_tienda': store_id,
                        'id_producto': product_id,
                        'fecha_forecast': date.strftime('%Y-%m-%d'),
                        'demand_forecast': max(0, forecast_df['forecast'].iloc[i]),
                        'demand_lower': max(0, forecast_df['lower'].iloc[i]),
                        'demand_upper': max(0, forecast_df['upper'].iloc[i]),
                        'std_error': (forecast_df['upper'].iloc[i] - forecast_df['lower'].iloc[i]) / (2 * 1.96)
                    })
                
                # Store the model for potential future use
                if model is not None:
                    self.models[(store_id, product_id)] = model
                
                # Print progress
                if idx % 10 == 0 or idx == total_combinations:
                    print(f"  Processed {idx}/{total_combinations} combinations")
                    
            except Exception as e:
                print(f"  Error processing store {store_id}, product {product_id}: {str(e)}")
                continue
        
        if not results:
            raise ValueError("No forecasts were generated. Check your input data.")
            
        return pd.DataFrame(results)
