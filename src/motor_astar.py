import heapq
import pandas as pd

# ==================== CLASE PRODUCTO ====================
class Producto:
    def __init__(self, product_id, nombre, categoria, subcategoria, precio, probabilidad_conversion):
        self.id = product_id
        self.nombre = nombre
        self.categoria = categoria
        self.subcategoria = subcategoria
        self.precio = precio
        self.probabilidad_conversion = probabilidad_conversion

    def __repr__(self):
        return f"{self.nombre} [Conv: {self.probabilidad_conversion:.0%}]"

    # Necesario para que heapq pueda desempatar productos con igual costo f
    def __lt__(self, otro):
        return self.probabilidad_conversion > otro.probabilidad_conversion


# ==================== FUNCIÓN HEURÍSTICA ====================
def heuristica(producto):
    # Negativo porque A* minimiza y queremos maximizar la probabilidad de conversión
    return -producto.probabilidad_conversion


# ==================== CLASE SISTEMA DE RECOMENDACIÓN ====================
class RecomendacionAStar:
    def __init__(self, productos, funcion_heuristica):
        self.productos = productos
        self.heuristica = funcion_heuristica
        self.grafo = self.crear_grafo()

    def crear_grafo(self):
        """
        Conecta productos de forma realista:
        - Misma subcategoría: conexión directa (costo de transición = 0.5)
        - Misma categoría (distinta subcategoría): conexión cruzada (costo = 1.2)
        """
        grafo = {p: [] for p in self.productos}
        for i, p1 in enumerate(self.productos):
            for j, p2 in enumerate(self.productos):
                if i != j:
                    if p1.subcategoria == p2.subcategoria:
                        grafo[p1].append((p2, 0.5))
                    elif p1.categoria == p2.categoria:
                        grafo[p1].append((p2, 1.2))
        return grafo

    def a_star(self, inicio, objetivo):
        cola_prioridad = []
        heapq.heappush(cola_prioridad, (0 + self.heuristica(inicio), 0, inicio))
        
        visitados = set()
        caminos = {}
        costos_g = {inicio: 0}

        while cola_prioridad:
            _, g_actual, actual = heapq.heappop(cola_prioridad)

            if actual in visitados:
                continue
            visitados.add(actual)

            if actual == objetivo:
                break

            for vecino, costo_arista in self.grafo[actual]:
                if vecino not in visitados:
                    nuevo_g = g_actual + costo_arista
                    if vecino not in costos_g or nuevo_g < costos_g[vecino]:
                        costos_g[vecino] = nuevo_g
                        h = self.heuristica(vecino)
                        f = nuevo_g + h
                        heapq.heappush(cola_prioridad, (f, nuevo_g, vecino))
                        caminos[vecino] = actual

        # Reconstrucción del camino incluyendo el nodo inicial
        camino = []
        actual = objetivo
        if actual not in caminos and actual != inicio:
            return []  # No existe ruta entre categorías distintas

        while actual in caminos:
            camino.insert(0, actual)
            actual = caminos[actual]
        camino.insert(0, inicio)
        
        return camino


# ==================== PRUEBA RÁPIDA EN CONSOLA ====================
def cargar_productos_desde_csv(ruta_csv):
    df = pd.read_csv(ruta_csv)
    return [
        Producto(
            row['product_id'],
            row['nombre'],
            row['category'],
            row['subcategory'],
            row['precio_promedio'],
            row['probabilidad_conversion']
        )
        for _, row in df.iterrows()
    ]

if __name__ == "__main__":
    productos = cargar_productos_desde_csv("data/processed/catalogo_productos.csv")
    recomendador = RecomendacionAStar(productos, heuristica)

    # Probamos con dos productos de la misma categoría general
    inicio = productos[0]
    objetivo = next((p for p in productos[1:] if p.categoria == inicio.categoria), productos[1])

    print(f"Buscando ruta de: {inicio}  --->  {objetivo}\n")
    ruta = recomendador.a_star(inicio, objetivo)
    
    for paso, prod in enumerate(ruta, 1):
        print(f"Paso {paso}: {prod}")
