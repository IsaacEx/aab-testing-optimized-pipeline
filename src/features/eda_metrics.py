import pandas as pd
from IPython.display import display


def calcular_volumetria(df):
    """
    Calcula e imprime los KPIs fundamentales de volumen:
    Total de eventos, Usuarios únicos y Recurrencia Promedio.
    """
    total_events = df.shape[0]
    total_users = df["user_id"].nunique()

    print("--- 1. VOLUMETRÍA BÁSICA ---")
    print(f"Número total de eventos: {total_events:,}")
    print(f"Usuarios únicos totales: {total_users:,}")
    print(f"Promedio de eventos por usuario: {(total_events / total_users):.2f}\n")

    return total_events, total_users


def procesar_recorte_temporal(df, fecha_corte="2019-08-01"):
    """
    Filtra los eventos anteriores a la fecha de corte,
    calcula el porcentaje de atrición e imprime el balance por cohorte.
    """
    total_events = df.shape[0]
    total_users = df["user_id"].nunique()

    # Filtrado estricto
    # Convertimos el string a datetime para complacer a PyArrow
    corte_dt = pd.to_datetime(fecha_corte)
    df_filtered = df[df["event_date"] >= corte_dt].copy()

    # Cálculo de pérdida de información (Attrition Rate)
    eventos_perdidos_pct = (total_events - len(df_filtered)) / total_events * 100
    usuarios_perdidos_pct = (
        (total_users - df_filtered["user_id"].nunique()) / total_users * 100
    )

    print(f"--- IMPACTO DEL RECORTE TEMPORAL ({fecha_corte}) ---")
    print(
        f"Eventos descartados: {eventos_perdidos_pct:.2f}% (Dataset final: {len(df_filtered):,} eventos)"
    )
    print(
        f"Usuarios descartados: {usuarios_perdidos_pct:.2f}% (Dataset final: {df_filtered['user_id'].nunique():,} usuarios)\n"
    )

    # Verificación de Homogeneidad Cohortana
    print("--- VERIFICACIÓN DE HOMOGENEIDAD (Usuarios Activos por Cohorte) ---")
    users_per_group = (
        df_filtered.groupby("group", observed=True)["user_id"].nunique().reset_index()
    )
    users_per_group.columns = ["Grupo Experimental", "Total Usuarios"]

    try:
        display(users_per_group.style.hide(axis="index").format(thousands=","))
    except Exception:
        display(users_per_group)

    return df_filtered
