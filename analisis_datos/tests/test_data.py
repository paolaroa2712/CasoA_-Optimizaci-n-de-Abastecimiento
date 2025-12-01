"""
Pruebas unitarias para el módulo de datos.
"""
import os
import tempfile
import pandas as pd
import pytest
from src.data.make_dataset import load_data, save_data

# Datos de prueba
test_data = pd.DataFrame({
    'id': [1, 2, 3],
    'name': ['Alice', 'Bob', 'Charlie'],
    'age': [25, 30, 35]
})


def test_load_data_csv():
    """Prueba la carga de datos desde un archivo CSV."""
    # Crear un archivo CSV temporal
    with tempfile.NamedTemporaryFile(suffix='.csv', delete=False) as tmp:
        test_data.to_csv(tmp.name, index=False)
        tmp_path = tmp.name
    
    try:
        # Cargar los datos
        loaded_data = load_data(tmp_path)
        
        # Verificar que los datos cargados son correctos
        pd.testing.assert_frame_equal(loaded_data, test_data)
    finally:
        # Limpiar el archivo temporal
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


def test_save_data():
    """Prueba el guardado de datos a un archivo CSV."""
    # Crear un archivo temporal para guardar
    with tempfile.NamedTemporaryFile(suffix='.csv', delete=False) as tmp:
        tmp_path = tmp.name
    
    try:
        # Guardar los datos
        save_data(test_data, tmp_path)
        
        # Verificar que el archivo existe
        assert os.path.exists(tmp_path)
        
        # Cargar los datos guardados y verificar que son correctos
        loaded_data = pd.read_csv(tmp_path)
        pd.testing.assert_frame_equal(loaded_data, test_data)
    finally:
        # Limpiar el archivo temporal
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
