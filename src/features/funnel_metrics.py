import pandas as pd
from IPython.display import display


def calcular_embudo_conversion(df):
    """
    Calcula las tasas de conversión (Micro y Macro) a través de las etapas principales del embudo.
    Se excluye el evento 'Tutorial' y se ordena según la lógica de negocio.
    """
    print("--- ANÁLISIS DE CONVERSIÓN DEL FUNNEL ---")

    # 1. Secuencia innegociable de negocio
    funnel_steps = [
        "MainScreenAppear",
        "OffersScreenAppear",
        "CartScreenAppear",
        "PaymentScreenSuccessful",
    ]

    # 2. Agregar usuarios únicos por cada evento
    event_summary = (
        df.groupby("event_name", observed=True)
        .agg(frequency=("user_id", "count"), unique_users=("user_id", "nunique"))
        .reset_index()
    )

    # 3. Filtrar y ordenar estrictamente en base al flujo definido
    event_summary["event_name_str"] = event_summary["event_name"].astype(str)
    funnel_data = event_summary[
        event_summary["event_name_str"].isin(funnel_steps)
    ].copy()
    funnel_data["step_order"] = funnel_data["event_name_str"].apply(
        lambda x: funnel_steps.index(x)
    )
    funnel_data = funnel_data.sort_values("step_order").reset_index(drop=True)
    funnel_data = funnel_data[["event_name", "frequency", "unique_users"]]

    # 4. Cálculo de Micro-Conversión (Paso a Paso)
    funnel_data["micro_conversion_%"] = (
        funnel_data["unique_users"] / funnel_data["unique_users"].shift(1)
    ) * 100

    # Manejar NaN para que Styler no falle (Visualización limpia)
    funnel_data.fillna({"micro_conversion_%": 100.0}, inplace=True)

    # 5. Cálculo de Macro-Conversión (Desde el inicio hasta el paso actual)
    initial_users = funnel_data["unique_users"].iloc[0]
    funnel_data["macro_conversion_%"] = (
        funnel_data["unique_users"] / initial_users
    ) * 100

    # Renderizado estético de la tabla
    formatted_table = (
        funnel_data.style.hide(axis="index")
        .format(
            {
                "frequency": "{:,}",
                "unique_users": "{:,}",
                "micro_conversion_%": "{:.2f}%",
                "macro_conversion_%": "{:.2f}%",
            }
        )
        .map(
            lambda v: "color: transparent;",
            subset=pd.IndexSlice[0, "micro_conversion_%"],
        )
    )  # Ocultar NaN en Step 1

    display(formatted_table)

    # 6. Extracción Ejecutiva de KPIs
    perdida_inicio = 100 - funnel_data["micro_conversion_%"].iloc[1]
    retencion_final = funnel_data["macro_conversion_%"].iloc[-1]

    print("\n--- DIAGNÓSTICO ESTRETÉGICO ---")
    print(
        f"Punto Critico de Fuga (Drop-off): Pantalla Principal -> Ofertas (Perdemos el {perdida_inicio:.1f}% de usuarios)"
    )
    print(
        f"Journey Total (Rentabilidad Base): Solo el {retencion_final:.1f}% de los usuarios iniciales logra completar un pago."
    )

    return funnel_data
