"""
Módulo para visualización de datos.
"""
import matplotlib.pyplot as plt
import seaborn as sns

def plot_distribution(data, column, bins=30, figsize=(10, 6)):
    """
    Grafica la distribución de una columna numérica.
    
    Args:
        data (pd.DataFrame): DataFrame con los datos.
        column (str): Nombre de la columna a graficar.
        bins (int): Número de bins para el histograma.
        figsize (tuple): Tamaño de la figura.
    """
    plt.figure(figsize=figsize)
    sns.histplot(data[column], bins=bins, kde=True)
    plt.title(f'Distribución de {column}')
    plt.xlabel(column)
    plt.ylabel('Frecuencia')
    plt.show()

def plot_correlation_matrix(data, figsize=(12, 10)):
    """
    Grafica una matriz de correlación para las columnas numéricas.
    
    Args:
        data (pd.DataFrame): DataFrame con los datos.
        figsize (tuple): Tamaño de la figura.
    """
    plt.figure(figsize=figsize)
    numeric_cols = data.select_dtypes(include=['number']).columns
    corr = data[numeric_cols].corr()
    sns.heatmap(corr, annot=True, cmap='coolwarm', center=0, fmt=".2f")
    plt.title('Matriz de Correlación')
    plt.show()

def plot_time_series(data, x, y, figsize=(14, 7)):
    """
    Grafica una serie temporal.
    
    Args:
        data (pd.DataFrame): DataFrame con los datos.
        x (str): Columna para el eje x (debe ser fecha/hora).
        y (str): Columna para el eje y.
        figsize (tuple): Tamaño de la figura.
    """
    plt.figure(figsize=figsize)
    plt.plot(data[x], data[y])
    plt.title(f'{y} a lo largo del tiempo')
    plt.xlabel(x)
    plt.ylabel(y)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()
