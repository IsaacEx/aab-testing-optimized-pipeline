import pandas as pd
from IPython.display import display

# import numpy as np
import pyarrow as pa
# import os


def revisar_estado_datos(
    df, clave_implicitos=None, head_n=5, sample_n=5, random_state=42
):
    """
    Revisión completa del estado de un DataFrame: shape, info, muestra, nulos,
    y duplicados (totales y por clave).
    """
    print("=== REVISIÓN INTEGRAL DEL DATAFRAME ===")
    print(f"Shape: {df.shape[0]} filas, {df.shape[1]} columnas\n")

    # Info general y memoria
    print("=== INFORMACIÓN GENERAL ===")
    df.info(memory_usage="deep")

    # Nulos
    print("\n=== VALORES NULOS ===")
    nulos = df.isna().sum()
    nulos = nulos[nulos > 0]
    if not nulos.empty:
        print(nulos.to_string())
        print("Total filas con al menos un nulo:", int(df.isna().any(axis=1).sum()))
    else:
        print("No hay valores nulos.")

    # Duplicados explícitos (filas idénticas en todas las columnas)
    print("\n=== DUPLICADOS EXPLÍCITOS (filas idénticas) ===")
    n_explicit = int(df.duplicated().sum())
    print(f"Duplicados explícitos encontrados: {n_explicit}")

    # Duplicados implícitos (por clave especificada)
    if clave_implicitos:
        print(f"\n=== DUPLICADOS IMPLÍCITOS por clave: {clave_implicitos} ===")
        # Comprobar si las columnas de la clave existen
        faltan = [col for col in clave_implicitos if col not in df.columns]
        if faltan:
            print(
                f"Error: Las siguientes columnas de la clave no están en el DataFrame: {faltan}"
            )
        else:
            n_redund = int(df.duplicated(subset=clave_implicitos).sum())
            n_impl = int(df.duplicated(subset=clave_implicitos, keep=False).sum())
            print(f"Filas redundantes por clave: {n_redund}")
            print(f"Total filas implicadas en duplicados de clave: {n_impl}")

    # Muestra de datos
    print(f"\n=== MUESTRA ALEATORIA ({sample_n} filas) ===")
    try:
        display(df.sample(n=sample_n, random_state=random_state))
    except Exception:
        print(df.sample(n=sample_n, random_state=random_state))


def usuario_por_grupo(df, user_col="DeviceIDHash", group_col="ExpId"):
    """Revisa si hay usuarios asignados a más de un grupo experimental."""
    for col, name in zip([user_col, group_col], ["usuario", "grupo"]):
        if col not in df.columns:
            print(
                f"=== UN USUARIO, UN GRUPO ===\nColumna de {name} no encontrada: {col}"
            )
            return

    n_grupos_por_usuario = df.groupby(user_col)[group_col].nunique()
    usuarios_varios_grupos = n_grupos_por_usuario[n_grupos_por_usuario > 1]
    n_problematicos = len(usuarios_varios_grupos)

    print("\n=== VALIDACIÓN: UN USUARIO, UN GRUPO ===")
    if n_problematicos == 0:
        print("OK: Cada usuario pertenece a un solo grupo.")
    else:
        print(
            f"ADVERTENCIA: Se encontraron {n_problematicos} usuarios en múltiples grupos."
        )


def aplicar_limpieza(df, clave_implicitos=None):
    """
    Aplica limpieza al DataFrame de eventos (crudo):
    - Renombra columnas (snake_case)
    - Crea fechas nativas
    - Elimina duplicados
    - Asigna tipos PyArrow altamente optimizados (category para baja cardinalidad)
    """
    df = df.copy()

    # Renombrar a snake_case
    df = df.rename(
        columns={
            "EventName": "event_name",
            "DeviceIDHash": "user_id",
            "EventTimestamp": "event_timestamp",
            "ExpId": "group",
        }
    )

    # Conversión temporal
    df["event_datetime"] = pd.to_datetime(df["event_timestamp"], unit="s")
    df["event_date"] = df["event_datetime"].dt.floor("D")

    # Eliminar columna cruda redundante
    df = df.drop(columns=["event_timestamp"])

    # Tratamiento de duplicados implícitos
    if clave_implicitos is None:
        clave_implicitos = ["user_id", "event_name", "event_datetime"]

    df = df.drop_duplicates(subset=clave_implicitos, keep="first", ignore_index=False)

    # NOTA: Eliminamos el filtro temporal aquí. Eso corresponde a la fase de EDA.

    # Tipado PyArrow Altamente Optimizado
    # event_name y group tienen muy baja cardinalidad, por lo que convertirlos a categoricos
    # de pyarrow ahorra increíble cantidad de memoria.

    # Creamos un dict de tipos
    astype_dict = {
        "event_name": "category",
        "user_id": pd.ArrowDtype(pa.int64()),
        "group": "category",
        "event_datetime": pd.ArrowDtype(pa.timestamp("us")),
        "event_date": pd.ArrowDtype(pa.timestamp("us")),
    }

    df = df.astype(astype_dict)

    return df
