from setuptools import find_packages, setup

setup(
    name="analisis_datos",
    version="0.1.0",
    description="Análisis de datos con Python",
    author="Tu Nombre",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
    install_requires=[
        "numpy>=1.21.0",
        "pandas>=1.3.0",
        "scikit-learn>=0.24.2",
        "matplotlib>=3.4.2",
    ],
)
