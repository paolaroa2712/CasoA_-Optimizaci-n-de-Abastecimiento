"""
Módulo para la construcción de características.
"""
import pandas as pd

class FeatureBuilder:
    """Clase para construir características a partir de datos en bruto."""
    
    def __init__(self):
        self.features = {}
    
    def add_missing_indicator(self, df, column):
        """Añade un indicador de valores faltantes para una columna."""
        df[f'{column}_is_missing'] = df[column].isna().astype(int)
        return df
    
    def add_date_features(self, df, date_column):
        """Extrae características de fecha a partir de una columna de fecha."""
        df[date_column] = pd.to_datetime(df[date_column])
        df[f'{date_column}_year'] = df[date_column].dt.year
        df[f'{date_column}_month'] = df[date_column].dt.month
        df[f'{date_column}_day'] = df[date_column].dt.day
        df[f'{date_column}_weekday'] = df[date_column].dt.weekday
        return df
    
    def add_interaction_terms(self, df, col1, col2):
        """Añade términos de interacción entre dos columnas."""
        df[f'{col1}_x_{col2}'] = df[col1] * df[col2]
        return df


def normalize_data(df, columns=None):
    """
    Normaliza las columnas especificadas del DataFrame.
    
    Args:
        df (pd.DataFrame): DataFrame de entrada.
        columns (list): Lista de columnas a normalizar. Si es None, se normalizan todas las numéricas.
        
    Returns:
        pd.DataFrame: DataFrame con las columnas normalizadas.
    """
    if columns is None:
        columns = df.select_dtypes(include=['number']).columns
    
    for col in columns:
        if col in df.columns:
            df[col] = (df[col] - df[col].mean()) / df[col].std()
    
    return df
