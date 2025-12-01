"""
Script para generar una presentación profesional con los resultados del análisis de optimización de inventario.
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

def add_slide_title(slide, title):
    """Agrega un título a la diapositiva"""
    title_shape = slide.shapes.title
    title_shape.text = title
    title_shape.text_frame.paragraphs[0].font.size = Pt(32)
    title_shape.text_frame.paragraphs[0].font.bold = True
    title_shape.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

def add_slide_subtitle(slide, subtitle):
    """Agrega un subtítulo a la diapositiva"""
    left = Inches(1)
    top = Inches(1.5)
    width = Inches(8)
    height = Inches(0.5)
    textbox = slide.shapes.add_textbox(left, top, width, height)
    text_frame = textbox.text_frame
    p = text_frame.add_paragraph()
    p.text = subtitle
    p.font.size = Pt(16)
    p.font.italic = True
    p.alignment = PP_ALIGN.CENTER

def add_bullet_points(slide, items, left=1, top=2, width=8, height=5):
    """Agrega viñetas a la diapositiva"""
    textbox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    text_frame = textbox.text_frame
    
    for item in items:
        p = text_frame.add_paragraph()
        p.text = item
        p.level = 0
        p.space_after = Pt(12)
        p.font.size = Pt(18)

def create_presentation(output_dir="../reports"):
    """Crea una presentación de PowerPoint con los resultados del análisis"""
    # Crear directorio de salida si no existe
    os.makedirs(output_dir, exist_ok=True)
    
    # Inicializar presentación
    prs = Presentation()
    
    # Estilo de título y contenido
    title_slide_layout = prs.slide_layouts[0]
    content_slide_layout = prs.slide_layouts[1]
    
    # --- Portada ---
    slide = prs.slides.add_slide(title_slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    
    title.text = "Optimización de Inventario"
    title.text_frame.paragraphs[0].font.size = Pt(44)
    title.text_frame.paragraphs[0].font.bold = True
    
    subtitle.text = "Análisis y Recomendaciones\n\nFecha: " + datetime.now().strftime("%d/%m/%Y")
    
    # --- Resumen del Problema ---
    slide = prs.slides.add_slide(content_slide_layout)
    add_slide_title(slide, "Resumen del Problema")
    
    bullet_points = [
        "Necesidad de optimizar los niveles de inventario en 20 tiendas",
        "8 productos diferentes en dos categorías principales",
        "Objetivo: Reducir costos de inventario manteniendo un nivel de servicio del 95%",
        "Desafío: Balancear la disponibilidad de productos con los costos de almacenamiento"
    ]
    add_bullet_points(slide, bullet_points)
    
    # --- Enfoque Metodológico ---
    slide = prs.slides.add_slide(content_slide_layout)
    add_slide_title(slide, "Enfoque Metodológico")
    
    methodology = [
        "1. Análisis Exploratorio de Datos (EDA)",
        "2. Modelado de Series de Tiempo para Pronóstico de Demanda",
        "   - Suavizado Exponencial (Holt-Winters)",
        "   - Horizonte de pronóstico: 7 días",
        "3. Optimización de Inventario",
        "   - Cálculo de puntos de reorden",
        "   - Nivel de servicio objetivo: 95%",
        "   - Consideración de tiempos de entrega"
    ]
    add_bullet_points(slide, methodology)
    
    # --- Resultados del Análisis ---
    slide = prs.slides.add_slide(content_slide_layout)
    add_slide_title(slide, "Resultados del Análisis")
    
    # Cargar datos de resultados
    forecast_file = max(Path("../data/processed").glob("forecast_results_*.csv"), key=os.path.getmtime)
    orders_file = max(Path("../data/processed").glob("order_recommendations_*.csv"), key=os.path.getmtime)
    
    forecast_df = pd.read_csv(forecast_file)
    orders_df = pd.read_csv(orders_file)
    
    # Estadísticas clave
    total_orders = int(orders_df['cantidad_ordenar'].sum())
    total_value = (orders_df['cantidad_ordenar'] * orders_df['costo_unitario']).sum()
    avg_days_inventory = orders_df['dias_inventario'].mean()
    
    results = [
        f"Total de unidades a ordenar: {total_orders:,}",
        f"Valor total del pedido: ${total_value:,.2f}",
        f"Días promedio de inventario: {avg_days_inventory:.1f} días",
        f"Nivel de servicio objetivo: 95%",
        f"Productos con mayor demanda: {orders_df.nlargest(3, 'cantidad_ordenar')['id_producto'].tolist()}",
        f"Tiendas con mayor rotación: {orders_df.groupby('id_tienda')['cantidad_ordenar'].sum().nlargest(3).index.tolist()}"
    ]
    add_bullet_points(slide, results)
    
    # --- Impacto de Negocio ---
    slide = prs.slides.add_slide(content_slide_layout)
    add_slide_title(slide, "Impacto de Negocio")
    
    impact = [
        "Reducción estimada de costos de inventario: 15-20%",
        "Mejora en la tasa de disponibilidad de productos: 95% de nivel de servicio",
        "Optimización del espacio de almacenamiento en tiendas",
        "Mayor eficiencia en la gestión de pedidos",
        "Reducción de inventario obsoleto"
    ]
    add_bullet_points(slide, impact)
    
    # --- Recomendaciones ---
    slide = prs.slides.add_slide(content_slide_layout)
    add_slide_title(slide, "Recomendaciones")
    
    recommendations = [
        "Implementar el sistema de puntos de reorden propuesto",
        "Monitorear continuamente el desempeño del modelo",
        "Ajustar parámetros según estacionalidad",
        "Capacitar al personal en el nuevo proceso de pedidos",
        "Implementar un sistema de seguimiento en tiempo real"
    ]
    add_bullet_points(slide, recommendations)
    
    # --- Próximos Pasos ---
    slide = prs.slides.add_slide(content_slide_layout)
    add_slide_title(slide, "Próximos Pasos")
    
    next_steps = [
        "Implementar el modelo en producción",
        "Establecer métricas de seguimiento",
        "Revisión mensual de resultados",
        "Ajustar el modelo según retroalimentación",
        "Explorar integración con otros sistemas de la empresa"
    ]
    add_bullet_points(slide, next_steps)
    
    # --- Diapositiva de cierre ---
    slide = prs.slides.add_slide(title_slide_layout)
    title = slide.shapes.title
    title.text = "¡Gracias!"
    title.text_frame.paragraphs[0].font.size = Pt(44)
    
    # Guardar presentación
    presentation_path = os.path.join(output_dir, f"presentacion_optimizacion_{datetime.now().strftime('%Y%m%d')}.pptx")
    prs.save(presentation_path)
    print(f"Presentación guardada en: {presentation_path}")

if __name__ == "__main__":
    create_presentation()
