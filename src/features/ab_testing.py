import numpy as np
import scipy.stats as stats
import pandas as pd
from IPython.display import display


def realizar_test_z_proporciones(df, grupo1, grupo2, evento, alpha=0.05):
    """
    Ejecuta un Z-Test de proporciones para dos muestras independientes comparando la tasa de
    conversión de un evento específico entre dos grupos experimentales.
    """

    # 1. Filtrar dinámicamente el dataset por grupo
    # NOTA: En pandas 3.0 con pyarrow, asegurarse que la asignación lógica coincida en tipos.
    # Como 'group' es category, lo convertimos a string temporalmente para el filtrado si es necesario,
    # o directamente filtramos si el parámetro coincide.
    if isinstance(grupo1, list):
        # Para el grupo combinado (Ej. 246 + 247)
        df_g1 = df[df["group"].astype(str).isin([str(g) for g in grupo1])]
    else:
        df_g1 = df[df["group"].astype(str) == str(grupo1)]

    df_g2 = df[df["group"].astype(str) == str(grupo2)]

    # 2. Extraer N (Usuarios totales en el grupo) y X (Usuarios que hicieron el evento)
    n1 = df_g1["user_id"].nunique()
    n2 = df_g2["user_id"].nunique()

    x1 = df_g1[df_g1["event_name"].astype(str) == evento]["user_id"].nunique()
    x2 = df_g2[df_g2["event_name"].astype(str) == evento]["user_id"].nunique()

    # Manejo de error si el evento no existe
    if n1 == 0 or n2 == 0:
        raise ValueError("Uno de los grupos no tiene usuarios activos.")

    # 3. Calcular Proporciones Reales
    p1 = x1 / n1
    p2 = x2 / n2

    # 4. Proporción Combinada (Pooled Proportion)
    p_combinada = (x1 + x2) / (n1 + n2)

    # 5. Cálculo del Estadístico Z
    diferencia_proporciones = p1 - p2
    error_estandar = np.sqrt(p_combinada * (1 - p_combinada) * (1 / n1 + 1 / n2))

    z_stat = diferencia_proporciones / error_estandar

    # 6. Cálculo del P-Value (Dos colas, dado que la diferencia puede ser positiva o negativa)
    p_value = (1 - stats.norm.cdf(abs(z_stat))) * 2

    # 7. Regla de Decisión
    if p_value < alpha:
        conclusion = "Diferencia Significativa"
    else:
        conclusion = "Sin Diferencia Estadística"

    # Formatear el nombre del Grupo 1 para reporte
    nombre_g1 = (
        " + ".join([str(g) for g in grupo1])
        if isinstance(grupo1, list)
        else str(grupo1)
    )

    resultado = {
        "Evento Evaluado": evento,
        "Control / Test": f"{nombre_g1} vs {grupo2}",
        "Tasa Conv. G1": f"{p1 * 100:.2f}%",
        "Tasa Conv. G2": f"{p2 * 100:.2f}%",
        "P-Value": p_value,
        "Alpha (Significancia)": alpha,
        "Decisión Analítica": conclusion,
    }

    return resultado


def pruebas_ab(df, eventos_funnel, alpha_base=0.05):
    """
    Ejecuta las 16 pruebas de hipótesis necesarias cruzando los eventos del embudo
    contra los grupos de control y prueba, aplicando la Corrección de Bonferroni.
    """

    # Configuración estricta del Test
    total_comparaciones = 16
    alpha_bonferroni = alpha_base / total_comparaciones

    print("--- PROTOCOLO A/A/B: Z-TEST PROPORCIONES ---")
    print(f"Pruebas a Ejecutar: {total_comparaciones}")
    print(f"Alpha Original: {alpha_base}")
    print(f"Alpha Ajustado (Bonferroni FWER): {alpha_bonferroni:.6f}\n")

    resultados_totales = []

    for evento in eventos_funnel:
        # Prueba 1: A vs A (Control de Calidad del Experimento)
        res_aa = realizar_test_z_proporciones(
            df, grupo1="246", grupo2="247", evento=evento, alpha=alpha_bonferroni
        )
        resultados_totales.append(res_aa)

        # Prueba 2: A1 vs B
        res_a1b = realizar_test_z_proporciones(
            df, grupo1="246", grupo2="248", evento=evento, alpha=alpha_bonferroni
        )
        resultados_totales.append(res_a1b)

        # Prueba 3: A2 vs B
        res_a2b = realizar_test_z_proporciones(
            df, grupo1="247", grupo2="248", evento=evento, alpha=alpha_bonferroni
        )
        resultados_totales.append(res_a2b)

        # Prueba 4: (A1+A2) vs B
        res_aab = realizar_test_z_proporciones(
            df,
            grupo1=["246", "247"],
            grupo2="248",
            evento=evento,
            alpha=alpha_bonferroni,
        )
        resultados_totales.append(res_aab)

    # Convertir a DataFrame elegante
    df_resultados = pd.DataFrame(resultados_totales)

    # Función de estilo condicional para pandas Styler
    def resaltar_significancia(val):
        color = "#e74c3c" if val == "Diferencia Significativa" else "#27ae60"
        return f"color: {color}; font-weight: bold"

    # Mostrar la tabla formateada
    tabla_formateada = (
        df_resultados.style.hide(axis="index")
        .format({"P-Value": "{:.6f}", "Alpha (Significancia)": "{:.6f}"})
        .map(resaltar_significancia, subset=["Decisión Analítica"])
    )

    display(tabla_formateada)

    return df_resultados
