import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def plot_histograma_temporal(df, fecha_corte="2019-08-01"):
    """
    Renderiza un histograma estético de eventos a lo largo del tiempo,
    resaltando la fecha de corte propuesta para excluir el ruido inicial.
    """
    print("--- 2. HORIZONTE DE DATOS CRUDOS ---")
    print(f"Inicio de Registros: {df['event_datetime'].min()}")
    print(f"Fin de Registros: {df['event_datetime'].max()}")

    # TRUCO ANTICRASH: Seaborn/Matplotlib odia los timestamp[pyarrow] en el Eje X.
    # Así que para pintar, hacemos un cast temporal al tipo datetime base de NumPy.
    df_plot = df.copy()
    df_plot["event_datetime_plot"] = pd.to_datetime(
        df_plot["event_datetime"], format="mixed"
    )

    plt.figure(figsize=(14, 5))

    # Histograma usando Seaborn (ahora usa la columna casteada)
    sns.histplot(
        data=df_plot,
        x="event_datetime_plot",
        bins=50,
        color="#2c3e50",
        edgecolor="white",
    )

    # Ajustes estéticos
    plt.title(
        "Densidad de Registros por Fecha (Detección de Sub-recolección)",
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    plt.xlabel("Fecha y Hora del Evento", fontsize=12)
    plt.ylabel("Frecuencia de Eventos", fontsize=12)

    # Línea de corte (Asegurándonos que sea un datetime nativo compatible)
    corte_dt = pd.to_datetime(fecha_corte)
    plt.axvline(
        corte_dt,
        color="#e74c3c",
        linestyle="--",
        linewidth=2,
        label="Punto de Corte Propuesto",
    )

    plt.legend()
    plt.show()
