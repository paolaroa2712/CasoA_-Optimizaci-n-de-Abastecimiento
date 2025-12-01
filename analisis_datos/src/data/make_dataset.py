"""
Módulo para cargar y preparar conjuntos de datos.
"""
import pandas as pd

def load_data(file_path):
    """
    Carga un archivo de datos en un DataFrame de pandas.
    
    Args:
        file_path (str): Ruta al archivo de datos.
        
    Returns:
        pd.DataFrame: DataFrame con los datos cargados.
    """
    # Implementación básica que soporta CSV por defecto
    if file_path.endswith('.csv'):
        return pd.read_csv(file_path)
    elif file_path.endswith(('.xls', '.xlsx')):
        return pd.read_excel(file_path)
    else:
        raise ValueError("Formato de archivo no soportado. Use .csv o .xls(x)")

def save_data(data, file_path, **kwargs):
    """
    Guarda un DataFrame en un archivo.
    
    Args:
        data (pd.DataFrame): Datos a guardar.
        file_path (str): Ruta donde guardar el archivo.
        **kwargs: Argumentos adicionales para la función de guardado.
    """
    if file_path.endswith('.csv'):
        data.to_csv(file_path, index=False, **kwargs)
    elif file_path.endswith(('.xls', '.xlsx')):
        data.to_excel(file_path, index=False, **kwargs)
    else:
        raise ValueError("Formato de archivo no soportado. Use .csv o .xls(x)")
