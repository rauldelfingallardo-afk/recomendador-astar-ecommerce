import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go
from src.motor_astar import Producto, RecomendacionAStar, heuristica

# Configuración de página
st.set_page_config(page_title="Recomendador A* E-Commerce", layout="wide")

st.title("🛒 Sistema de Recomendación E-Commerce con Algoritmo A*")
st.markdown(
    "Explora la **ruta óptima de recomendación** entre productos de una misma categoría, "
    "maximizando la probabilidad de conversión mediante búsqueda heurística **A\***."
)

# ==================== CARGA DE DATOS CON CACHÉ ====================
@st.cache_data
def cargar_datos():
    return pd.read_csv("data/processed/catalogo_productos.csv")

try:
    df = cargar_datos()
except FileNotFoundError:
    st.error("No se encontró 'data/processed/catalogo_productos.csv'. Ejecuta primero `python src/procesar_datos.py`.")
    st.stop()

# ==================== BARRA LATERAL (FILTROS) ====================
st.sidebar.header("⚙️ Configuración de Búsqueda")

categorias = sorted(df["category"].unique())
categoria_seleccionada = st.sidebar.selectbox("1. Selecciona una Categoría:", categorias)

# Filtramos el catálogo por la categoría elegida para que exista conexión en el grafo
df_filtrado = df[df["category"] == categoria_seleccionada].reset_index(drop=True)

productos = [
    Producto(
        row["product_id"],
        row["nombre"],
        row["category"],
        row["subcategory"],
        row["precio_promedio"],
        row["probabilidad_conversion"],
    )
    for _, row in df_filtrado.iterrows()
]

mapa_productos = {p.nombre: p for p in productos}
nombres_productos = list(mapa_productos.keys())

inicio_nombre = st.sidebar.selectbox("2. Producto Inicial (Carrito / Vista actual):", nombres_productos, index=0)
objetivo_nombre = st.sidebar.selectbox(
    "3. Producto Objetivo (Meta de recomendación):",
    nombres_productos,
    index=min(1, len(nombres_productos) - 1),
)

producto_inicio = mapa_productos[inicio_nombre]
producto_objetivo = mapa_productos[objetivo_nombre]

# ==================== EJECUCIÓN DEL ALGORITMO A* ====================
recomendador = RecomendacionAStar(productos, heuristica)
ruta = recomendador.a_star(producto_inicio, producto_objetivo)

# ==================== VISUALIZACIÓN DE MÉTRICAS Y RUTA ====================
col1, col2, col3 = st.columns(3)
col1.metric("Productos en Categoría", len(productos))
col2.metric("Pasos en Ruta Óptima", max(0, len(ruta) - 1))

if ruta:
    prob_promedio = sum(p.probabilidad_conversion for p in ruta) / len(ruta)
    col3.metric("Conversión Promedio Ruta", f"{prob_promedio:.1%}")
else:
    col3.metric("Conversión Promedio Ruta", "N/A")

st.subheader("📍 Secuencia de Recomendación Encontrada")

if producto_inicio == producto_objetivo:
    st.info("El producto inicial y el objetivo son el mismo. Selecciona dos productos distintos en la barra lateral.")
elif not ruta:
    st.warning("No se encontró una ruta conectada entre estos dos productos.")
else:
    cols_ruta = st.columns(len(ruta))
    for idx, prod in enumerate(ruta):
        with cols_ruta[idx]:
            etiqueta = "🟢 Inicio" if idx == 0 else ("🎯 Objetivo" if idx == len(ruta) - 1 else f"➡️ Paso {idx}")
            st.info(
                f"**{etiqueta}**\n\n"
                f"**{prod.nombre}**\n\n"
                f"Subcategoría: `{prod.subcategoria}`\n\n"
                f"Conversión: **{prod.probabilidad_conversion:.1%}**\n\n"
                f"Precio prom.: ${prod.precio:,.2f}"
            )

# ==================== FUNCIÓN PARA DIBUJAR EL GRAFO INTERACTIVO ====================
def construir_grafico_grafo(recomendador, ruta_optima):
    G = nx.Graph()
    for p in recomendador.productos:
        G.add_node(p.nombre, subcategoria=p.subcategoria, conv=p.probabilidad_conversion)

    # Limitamos conexiones visuales por nodo para mantener el gráfico limpio y legible
    for p, vecinos in recomendador.grafo.items():
        vecinos_ordenados = sorted(vecinos, key=lambda x: x[1])[:4]
        for v, costo in vecinos_ordenados:
            G.add_edge(p.nombre, v.nombre, weight=costo)

    # Aseguramos que las aristas de la ruta óptima siempre estén dibujadas
    aristas_ruta = set()
    for i in range(len(ruta_optima) - 1):
        u, v = ruta_optima[i].nombre, ruta_optima[i + 1].nombre
        G.add_edge(u, v)
        aristas_ruta.add((u, v))
        aristas_ruta.add((v, u))

    pos = nx.spring_layout(G, seed=42, k=0.6)

    # 1. Aristas normales (gris claro)
    edge_x, edge_y = [], []
    for u, v in G.edges():
        if (u, v) not in aristas_ruta:
            x0, y0 = pos[u]
            x1, y1 = pos[v]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

    trace_aristas = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=0.7, color="#CCCCCC"),
        hoverinfo="none",
        mode="lines",
        name="Conexiones de categoría"
    )

    # 2. Aristas de la ruta A* (rojo/naranja destacado)
    ruta_x, ruta_y = [], []
    for i in range(len(ruta_optima) - 1):
        x0, y0 = pos[ruta_optima[i].nombre]
        x1, y1 = pos[ruta_optima[i + 1].nombre]
        ruta_x.extend([x0, x1, None])
        ruta_y.extend([y0, y1, None])

    trace_ruta = go.Scatter(
        x=ruta_x, y=ruta_y,
        line=dict(width=4, color="#FF4B4B"),
        hoverinfo="none",
        mode="lines",
        name="Ruta Óptima A*"
    )

    # 3. Nodos
    nombres_ruta = {p.nombre for p in ruta_optima}
    node_x, node_y, node_color, node_size, node_text = [], [], [], [], []

    for nodo in G.nodes():
        x, y = pos[nodo]
        node_x.append(x)
        node_y.append(y)
        conv = G.nodes[nodo]["conv"]
        subcat = G.nodes[nodo]["subcategoria"]
        node_text.append(f"{nodo}<br>Subcategoría: {subcat}<br>Prob. Conversión: {conv:.1%}")

        if ruta_optima and nodo == ruta_optima[0].nombre:
            node_color.append("#00CC96")  # Verde inicio
            node_size.append(22)
        elif ruta_optima and nodo == ruta_optima[-1].nombre:
            node_color.append("#AB63FA")  # Morado objetivo
            node_size.append(22)
        elif nodo in nombres_ruta:
            node_color.append("#FF4B4B")  # Rojo paso intermedio
            node_size.append(18)
        else:
            node_color.append("#636EFA")  # Azul resto del catálogo
            node_size.append(11)

    trace_nodos = go.Scatter(
        x=node_x, y=node_y,
        mode="markers",
        hoverinfo="text",
        text=node_text,
        marker=dict(color=node_color, size=node_size, line=dict(width=1.5, color="white")),
        name="Productos"
    )

    fig = go.Figure(
        data=[trace_aristas, trace_ruta, trace_nodos],
        layout=go.Layout(
            title=f"Red de Productos en '{categoria_seleccionada}' (Pasa el cursor sobre los puntos)",
            showlegend=True,
            hovermode="closest",
            margin=dict(b=20, l=5, r=5, t=40),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            height=550,
        ),
    )
    return fig

st.subheader("🕸️ Visualización Interactiva del Grafo de Recomendación")
fig = construir_grafico_grafo(recomendador, ruta)
st.plotly_chart(fig, use_container_width=True)
