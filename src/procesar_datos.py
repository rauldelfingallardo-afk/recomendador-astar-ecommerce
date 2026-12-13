import pandas as pd
import os

def generar_catalogo(ruta_cruda, ruta_salida, limite_productos=200):
    print("Leyendo dataset crudo (esto puede tomar unos segundos)...")
    # Leemos solo las columnas necesarias para ahorrar memoria RAM
    columnas = ['product_id', 'category', 'subcategory', 'brand', 'final_price', 'discount', 'rating', 'is_returned']
    df = pd.read_csv(ruta_cruda, usecols=columnas)

    # Convertimos 'is_returned' a numérico (1 si no fue devuelto, 0 si fue devuelto)
    df['no_devuelto'] = (~df['is_returned']).astype(int)

    # Agrupamos por producto único
    catalogo = df.groupby(['product_id', 'category', 'subcategory', 'brand']).agg(
        precio_promedio=('final_price', 'mean'),
        descuento_promedio=('discount', 'mean'),
        rating_promedio=('rating', 'mean'),
        tasa_exito=('no_devuelto', 'mean'),
        ventas_totales=('product_id', 'count')
    ).reset_index()

    # Filtramos los productos con más interacciones para tener un grafo robusto
    catalogo = catalogo.sort_values(by='ventas_totales', ascending=False).head(limite_productos)

    # Creamos una probabilidad de conversión sintética (0.10 a 0.99) basada en rating, éxito y descuento
    score = (
        (catalogo['rating_promedio'] / 5.0) * 0.5 +
        (catalogo['tasa_exito']) * 0.3 +
        (catalogo['descuento_promedio'] / 100.0) * 0.2
    )
    # Normalizamos entre 0.10 y 0.98
    catalogo['probabilidad_conversion'] = (0.10 + (score - score.min()) / (score.max() - score.min()) * 0.88).round(3)

    # Creamos un nombre legible para el producto
    catalogo['nombre'] = catalogo['product_id'] + " - " + catalogo['brand'] + " (" + catalogo['subcategory'] + ")"

    # Guardamos el archivo ligero
    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)
    catalogo.to_csv(ruta_salida, index=False)
    print(f"Catálogo limpio guardado en {ruta_salida} con {len(catalogo)} productos.")

if __name__ == "__main__":
    generar_catalogo("data/raw/e_commerce_amazon.csv", "data/processed/catalogo_productos.csv")
