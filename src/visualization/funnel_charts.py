import plotly.express as px


def plot_funnel_interactivo(funnel_data):
    """
    Renderiza un gráfico de embudo interactivo utilizando Plotly.
    Ideal para presentaciones interactivas en Jupyter.
    """
    # Preparar datos
    stages = funnel_data["event_name"].tolist()
    values = funnel_data["unique_users"].tolist()

    # Crear el gráfico
    fig = px.funnel(
        x=values,
        y=stages,
        title="Funnel de Conversión Transaccional (Macro-Conversión)",
        labels={"x": "Usuarios Únicos", "y": "Etapa del Embudo"},
        color_discrete_sequence=["#3498db"],
    )

    # Añadir formato de miles a los números dentro del funnel
    fig.update_traces(texttemplate="%{value:,.0f}", textfont_size=14)

    # Ajustes estéticos de diseño (UI C-Level)
    fig.update_layout(
        title={
            "text": "<b>Funnel de Conversión Transaccional</b><br><sup>Caída inicial del 38% | Conversión Final del 47.7%</sup>",
            "y": 0.9,
            "x": 0.5,
            "xanchor": "center",
            "yanchor": "top",
            "font": dict(size=20),
        },
        plot_bgcolor="white",
        paper_bgcolor="white",
        funnelmode="stack",
    )

    # Mostrar el gráfico interactivo (Nota: Esto puede no renderizar en el visor web estándar de GitHub)
    fig.show()


def plot_funnel_estatico(funnel_data):
    """
    Renderiza un gráfico de barras (estilo embudo invertido) usando Seaborn/Matplotlib.
    100% compatible con la renderización estática en GitHub.
    """
    import matplotlib.pyplot as plt
    import seaborn as sns

    plt.figure(figsize=(10, 6))

    # Extraemos el orden exacto del dataframe para que Seaborn no lo desordene
    orden_etapas = funnel_data["event_name"].tolist()

    sns.barplot(
        data=funnel_data,
        x="unique_users",
        y="event_name",
        palette="Blues_r",
        order=orden_etapas,
    )

    plt.title(
        "Funnel de Retención de Usuarios (Macro-Conversión)",
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    plt.xlabel("Cantidad de Usuarios", fontsize=12)
    plt.ylabel("")

    # Anotaciones con los porcentajes de retención Macro
    for index, row in funnel_data.iterrows():
        plt.text(
            row["unique_users"] / 2,
            index,
            f"{row['macro_conversion_%']:.1f}%",
            color="white",
            ha="center",
            va="center",
            fontweight="bold",
            fontsize=12,
        )

    plt.show()
