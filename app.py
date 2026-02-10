import pandas as pd
import streamlit as st
import plotly.express as px

# -----------------------------
#   Streamlit Dashboard
# -----------------------------
st.set_page_config(
    page_title="Dashboard Consumi Elettrici",
    page_icon="⚡",
    layout="wide"
    )
st.markdown(
    """
    <style>
    /* ===== BACKGROUND GLOBALE ===== */
    .stApp {
        background: linear-gradient(
            120deg,
            #1a0505,
            #120607,
            #0b0b0e,
            #000000
        );
    }

    /* ===== SIDEBAR ===== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #140404,
            #0c0506,
            #000000
        );
    }

    /* ===== CONTENUTO PRINCIPALE ===== */
    .block-container {
        padding-top: 2rem;
    }

    /* ===== METRICHE ===== */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 14px;
        padding: 16px;
    }

    /* ===== SIDEBAR TESTO E INPUT ===== */
    section[data-testid="stSidebar"] * {
        color: #E5E7EB;
    }

    section[data-testid="stSidebar"] select,
    section[data-testid="stSidebar"] input {
        background-color: rgba(255, 255, 255, 0.08);
        border-radius: 8px;
        border: none;
    }

    /* ===== DATAFRAME ===== */
    .stDataFrame {
        background: transparent;
    }
    </style>
    """,
    unsafe_allow_html=True
)


def load_process_data(csv_path: str):
    # Funzione per caricare il dataset e organizzare i dati per la dashboard.

    # 1. Caricamento dei dati
    df = pd.read_csv(csv_path, parse_dates=["start", "end"])
    df = df.set_index("start")
    df = df.sort_index()

    # 2. Assegnazione feature temporali
    df["hour"] = df.index.hour
    df["weekday"] = df.index.dayofweek          # 0=Lunedì, 6=Domenica
    df["weekday_name"] = df.index.day_name()
    df["month"] = df.index.month
    df["month_name"] = df.index.month_name()
    df["year"] = df.index.year

    # Weekend / Feriale
    df["is_weekend"] = df["weekday"] >= 5
    df["day_type"] = df["is_weekend"].map({
        True: "Weekend",
        False: "Feriale"
    })

    # calcolo dei KPI
    kpi = {
    "avg_load": df["load"].mean(),  # consumo medio di tutta la colonna load
    "max_load": df["load"].max(),   # valore massimo di consumo registrato
    "min_load": df["load"].min()    # valore minimo di consumo registrato
    }

    return df, kpi

# --------------------------
#   Funzioni per grafici
# --------------------------

def graph1_temp_trend(df):
    """
    Preparazione dei dati per il grafico di trend temporale
    (consumo medio giornaliero + periodo COVID)
    """
    daily = (
        df["load"]
        .resample("D")
        .mean()
        .reset_index(name="daily_avg_load")
    )

    # Definizione del periodo COVID
    daily["is_covid"] = (
        (daily["start"] >= "2020-03-01") &
        (daily["start"] <= "2020-05-31")
    )
    
    return daily

def graph2_heatmap(df):
    """
    Preparazione dei dati per la heatmap
    """
    # pivot table
    heatmap_data = (
        df
        .groupby(["weekday", "hour"])["load"]
        .mean()
        .reset_index()
        .pivot(
            index="weekday",
            columns="hour",
            values="load"
        )
    )

    # mappa numero-giorno
    name_map = {
        0: "Lunedì", 1: "Martedì", 2: "Mercoledì", 3: "Giovedì",
        4: "Venerdì", 5: "Sabato", 6: "Domenica"
    }

    # Usiamo la mappa per rendere dinamici i giorni della settimana
    # con la possibilita' di rimuovere i weekend
    heatmap_data.index = heatmap_data.index.map(name_map)

    return heatmap_data

def graph3_weekday_vs_weekend(df):
    """
    Preparazione dei dati per il confronto giorni 
    Feriali vs Weekend
    """

    fw = (
        df
        .groupby(["day_type", "hour"])["load"]
        .mean()
        .reset_index()
    )

    return fw

def graph4_monthly_distribution(df):
    """
    Prepara i dati per il boxplot mensile
    """
    monthly = df.copy()

    monthly["month_name"] = pd.Categorical(
        monthly["month_name"],
        categories=[
            "Gennaio", "Febbraio", "Marzo", "Aprile",
            "Maggio", "Giugno", "Luglio", "Agosto",
            "Settembre", "Ottobre", "Novembre", "Dicembre"
        ],
        ordered=True
    )

    return monthly

# Grafico COVID
def graph_covid_comparison(df):
    """
    Prepara i dati per confrontare 2019 vs 2020 (Impatto COVID)
    """
    # Filtriamo il dataset per avere solo gli anni 2019 e 2020
    df_years = df[(df.index.year >= 2019) & (df.index.year <= 2020)].copy()
    
    # Aggiungiamo una colonna "year" per poter colorare le linee diversamente
    df_years["year"] = df_years.index.year

    # Raggruppiamo per anno e giorno (resample 'D') per ottenere il consumo medio giornaliero
    daily_comp = (
        df_years
        .groupby(["year", pd.Grouper(freq="D")])["load"]
        .mean()
        .reset_index()
    )

    return daily_comp


# 2. FUNZIONE DI CARICAMENTO CON CACHE
@st.cache_data(show_spinner="Caricamento e processamento dati in corso...")
def load_data_cached():
    """
    Carica i dati usando la cache di Streamlit per velocità.
    """
    csv_path = "data/it.csv"

    df, kpi = load_process_data(csv_path)
    return df, kpi

def main():
    # CARICAMENTO DATI
    try:
        df, kpi = load_data_cached()
        # Controllo robustezza: verifica se il dataset è vuoto o invalido
        if df.empty:
            st.error("Errore: Il dataset caricato è vuoto o invalido.")
            st.stop()
    except FileNotFoundError:
        st.error("Errore: File 'data/it.csv' non trovato.")
        st.stop()
    except Exception as e:
        # Controllo di altri errori imprevisti (es. CSV corrotto)
        st.error(f"Si è verificato un errore durante il caricamento: {e}")
        st.stop()

    # -----------------------
    #      PAGE/SIDEBAR
    # -----------------------
    st.title("Dashboard Consumi Elettrici")
    st.sidebar.header("⚙️ Filtri")
    # Calcoliamo min e max data per lo slider
    min_date = df.index.min().to_pydatetime()
    max_date = df.index.max().to_pydatetime()
    # Slider per selezionare l'intervallo di date
    selected_dates = st.sidebar.slider(
        "Seleziona periodo:",
        min_value=min_date,
        max_value=max_date,
        value=(min_date, max_date),
        format="YYYY-MM-DD",
        step=pd.Timedelta(days=1)  
    )
    # Checkbox per weekend
    show_weekend = st.sidebar.checkbox("Includi Weekend", value=True)

    # 5. APPLICAZIONE FILTRI
    mask_date = (df.index >= selected_dates[0]) & (df.index <= selected_dates[1])
    df_filtered = df[mask_date].copy()

    if not show_weekend:
        df_filtered = df_filtered[df_filtered["is_weekend"] == False]

    # DataFrame filtrato convertito in csv
    csv = df_filtered.to_csv(index=False).encode('utf-8')
    # Bottone di download
    st.sidebar.download_button(
        label="📥 Scarica dati filtrati (CSV)",
        data=csv,
        file_name='dati_energia_filtrati.csv',
        mime='text/csv'
    )

    # -----------------------------
    #       KPI DINAMICHE
    # -----------------------------
    
    current_avg = df_filtered["load"].mean()
    current_max = df_filtered["load"].max()
    current_min = df_filtered["load"].min()

    st.subheader("KPI Principali")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="Consumo Medio", 
            value=f"{current_avg:,.0f} MW", 
            help="Media del periodo selezionato"
        )
    with col2:
        st.metric(
            label="Picco Massimo", 
            value=f"{current_max:,.0f} MW"   
        )
    with col3:
        st.metric(
            label="Picco Minimo", 
            value=f"{current_min:,.0f} MW"   
        )

    # -----------------------------
    #       Primo grafico
    # -----------------------------

    # placeholder per velocizzare il caricamento del grafico
    placeholder_trend = st.empty()
    # funzione di preparazione dati
    daily = graph1_temp_trend(df_filtered)

    fig_trend = px.line(
        daily,
        x="start",
        y="daily_avg_load",
        title="Trend Consumi Giornalieri (2015-2020)",
        labels={"start": "Data", "daily_avg_load": "Consumo Medio (MW)"},
        template="plotly_dark"
    )

    # filtro il periodo del Covid
    if "is_covid" in daily.columns:
        covid_period = daily[daily["is_covid"]]
        if not covid_period.empty:
            fig_trend.add_vrect(
                x0=covid_period["start"].min(),
                x1=covid_period["start"].max(),
                fillcolor="red",
                opacity=0.2,
                line_width=0,
                annotation_text="Lockdown COVID-19",
                annotation_position="top left"
            )

    # Disegna il grafico dentro il placeholder
    placeholder_trend.plotly_chart(fig_trend, use_container_width=True)

    # ----------------------------
    #       Secondo grafico
    # ----------------------------
    placeholder_heatmap = st.empty()
    heatmap_data = graph2_heatmap(df_filtered)

    fig_heatmap = px.imshow(
        heatmap_data,
        labels=dict(x="Ora del Giorno", y="Giorno della Settimana", color="Consumo Medio (MW)"),
        x=heatmap_data.columns,       # ore
        y=heatmap_data.index,         # giorni
        color_continuous_scale="PuRd",
        aspect="auto",
        title="Heatmap Consumi Medio Ora x Giorno"
    )

    placeholder_heatmap.plotly_chart(fig_heatmap, use_container_width=True)

    # ----------------------------
    #       Terzo grafico
    # ----------------------------
    placeholder_comparison = st.empty()
    
    fw_data = graph3_weekday_vs_weekend(df_filtered)

    # parametro 'color' per separare Feriali da Weekend
    fig_comparison = px.line(
        fw_data,
        x="hour",
        y="load",
        color="day_type", 
        title="Confronto fra giorni Feriali e Weekend",
        labels={
            "hour": "Ora del giorno", 
            "load": "Consumo Medio (MW)", 
            "day_type": "Tipo Giorno"
        },
        markers=True,  
        template="plotly_dark"
    )

    placeholder_comparison.plotly_chart(fig_comparison, use_container_width=True)

    # ----------------------------
    #       Quarto grafico
    # ----------------------------
    placeholder_monthly = st.empty()
    month_map = {
        1: "Gen", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mag", 6: "Giu",
        7: "Lug", 8: "Ago", 9: "Set", 10: "Ott", 11: "Nov", 12: "Dic"
    }
    
    # Utilizzo una copia locale per non modificare df_filtered originale
    plot_data = df_filtered.copy()
    plot_data["month_name_it"] = plot_data["month"].map(month_map)

    month_order = ["Gen", "Feb", "Mar", "Apr", "Mag", "Giu",
                   "Lug", "Ago", "Set", "Ott", "Nov", "Dic"]

    # Box Plot Graph
    fig_monthly = px.box(
        plot_data,
        x="month_name_it",
        y="load",
        category_orders={"month_name_it": month_order},
        title="Distribuzione Mensile dei Consumi (Box Plot)",
        labels={"month_name_it": "Mese", "load": "Consumo (MW)"},
        template="simple_white"
    )

    placeholder_monthly.plotly_chart(fig_monthly, use_container_width=True)

    # ----------------------------
    #       Grafico COVID
    # ----------------------------
    
    st.divider()
    comp_data = graph_covid_comparison(df)

    if not comp_data.empty:
        st.subheader("🦠 Bonus: Confronto Annuale 2019 vs 2020 (Impatto COVID)")

        placeholder_covid = st.empty()

        fig_covid = px.line(
            comp_data,
            x="start",
            y="load",
            color="year",
            title="Differenza Consumi: 2019 vs 2020",
            labels={"start": "Data", "load": "Consumo Medio (MW)", "year": "Anno"},
            template="plotly_dark",
            color_discrete_map={2019: "#1f77b4", 2020: "#d62728"}
        )

        fig_covid.add_vrect(
            x0="2020-03-01", 
            x1="2020-05-31", 
            fillcolor="gray", 
            opacity=0.2, 
            line_width=0,
            annotation_text="Lockdown"
        )
        
        placeholder_covid.plotly_chart(fig_covid, use_container_width=True)

if __name__ == "__main__":
    main()

