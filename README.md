# 🛒 Sistema de Recomendación E-Commerce con Algoritmo A* (A-Estrella)

[![Streamlit App](https://streamlit.io)](https://recomendador-astar-ecommerce.streamlit.app/)
![Python](https://shields.io)
![Pandas](https://shields.io)
![Plotly](https://shields.io)

> 🚀 **Demo en vivo:** [Explorar la aplicación interactiva en Streamlit](https://recomendador-astar-ecommerce.streamlit.app/)

---

## 📋 Descripción del Proyecto
Este proyecto implementa un **motor de recomendación inteligente para comercio electrónico** basado en el algoritmo de búsqueda heurística **A* (A-Estrella)**. A diferencia de los sistemas tradicionales basados únicamente en similitud estática, este modelo representa el catálogo de productos como un **grafo ponderado** y encuentra la ruta de navegación óptima entre un producto inicial (carrito o vista actual) y un producto objetivo, maximizando la **probabilidad de conversión**.

El desarrollo abarca el ciclo completo de ciencia de datos: desde la ingeniería de datos (ETL) sobre un dataset transaccional masivo hasta el despliegue en la nube de una interfaz visual interactiva.

---

## 🧠 Arquitectura y Lógica del Modelo

1. **Pipeline ETL (`src/procesar_datos.py`):**
   * Procesa el dataset transaccional crudo (`e_commerce_amazon.csv`, >100 MB), agrupando las interacciones por `product_id`.
   * Calcula métricas agregadas (precio promedio, descuento, calificación y tasa de no devolución) para sintetizar una **probabilidad de conversión normalizada** entre `0.10` y `0.98`.
   * Genera un catálogo optimizado (`data/processed/catalogo_productos.csv`) listo para producción.

2. **Grafo de Productos y Algoritmo A* (`src/motor_astar.py`):**
   * **Nodos:** Productos únicos del catálogo con sus atributos comerciales.
   * **Aristas (Costos de transición `g`):**
     * Productos de la **misma subcategoría**: costo bajo (`0.5`), facilitando recomendaciones directas.
     * Productos de la **misma categoría** (distinta subcategoría): costo medio (`1.2`), habilitando ventas cruzadas (*cross-selling*).
   * **Función Heurística (`h`):** Evalúa el atractivo comercial mediante `h(n) = -probabilidad_conversion(n)`, guiando la búsqueda hacia productos con mayor probabilidad de compra.

3. **Interfaz y Visualización (`app.py`):**
   * Desarrollada en **Streamlit** con filtros dinámicos por categoría y selección de productos.
   * Renderizado interactivo de la red de productos y resaltado de la ruta óptima mediante **NetworkX** y **Plotly**.

---

## 📁 Estructura del Repositorio
```text
recomendador-astar-ecommerce/
│
├── data/
│   ├── raw/                        # Dataset original (ignorado en Git por tamaño)
│   └── processed/
│       └── catalogo_productos.csv  # Catálogo limpio utilizado por la app
│
├── src/
│   ├── __init__.py
│   ├── procesar_datos.py           # Script de limpieza y cálculo de probabilidades
│   └── motor_astar.py              # Implementación de Producto y RecomendacionAStar
│
├── app.py                          # Aplicación web interactiva en Streamlit
├── .gitignore                      # Exclusión de entorno virtual y datos crudos
├── requirements.txt                # Dependencias del proyecto
└── README.md                       # Documentación del proyecto
```

---

## 🛠️ Tecnologías Utilizadas
* **Lenguaje:** Python 3.10+
* **Manipulación de Datos:** Pandas
* **Algoritmos y Grafos:** `heapq` (cola de prioridad), NetworkX
* **Visualización e Interfaz Web:** Streamlit, Plotly
* **Despliegue:** Streamlit Community Cloud

---

## 💻 Instalación y Ejecución Local
Si deseas clonar y ejecutar este proyecto en tu entorno local:

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/rauldelfingallardo-afk/recomendador-astar-ecommerce.git
   cd recomendador-astar-ecommerce
   ```

2. **Crear y activar el entorno virtual:**
   ```bash
   python -m venv venv
   # En Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   # En Linux/Mac:
   source venv/bin/activate
   ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar la aplicación:**
   ```bash
   streamlit run app.py
   ```
   *(Opcional)* Si descargas el dataset crudo de Kaggle en `data/raw/e_commerce_amazon.csv`, puedes regenerar el catálogo ejecutando `python src/procesar_datos.py`.

---

## 📈 Próximas Mejoras
* Incorporar un modelo de Machine Learning supervisado (XGBoost / Logistic Regression) para predecir la probabilidad de conversión según el perfil del usuario.
* Añadir restricciones de presupuesto máximo dentro de la función de costo del algoritmo A*.
