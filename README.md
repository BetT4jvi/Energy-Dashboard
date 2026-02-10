# Energy Dashboard

Dashboard interattiva per la visualizzazione e l'analisi dei consumi elettrici nazionali, sviluppata con Streamlit.

## Descrizione

Energy Dashboard è un'applicazione web interattiva che permette di esplorare i dati storici dei consumi elettrici mediante visualizzazioni grafiche dinamiche. L'applicazione consente di analizzare i trend temporali, confrontare pattern di consumo tra giorni feriali e weekend, e visualizzare l'impatto di eventi eccezionali come il lockdown COVID-19 del 2020.

## Requisiti

### Dipendenze

L'applicazione richiede le seguenti dipendenze Python:

- **streamlit** >= 1.54.0 - Framework per la creazione di dashboard interattive
- **pandas** >= 2.3.3 - Manipolazione e analisi dei dati
- **plotly** >= 6.5.2 - Libreria per la creazione di grafici interattivi
- **numpy** >= 2.4.2 - Calcoli numerici

Tutte le dipendenze sono elencate nel file [`requirements.txt`](requirements.txt).

### Dati

Il dataset deve essere posizionato nel percorso [`data/it.csv`](data/it.csv) e deve contenere almeno le seguenti colonne:

- `start` - Data/ora di inizio del periodo di osservazione (ISO 8601)
- `end` - Data/ora di fine del periodo di osservazione (ISO 8601)
- `load` - Valore del consumo elettrico in MW (Megawatt)

## Installazione

1. Clonare o scaricare il repository
2. Installare le dipendenze:

```bash
pip install -r requirements.txt
```

## Esecuzione

Avviare l'applicazione con il comando:

```bash
streamlit run app.py
```

La dashboard sarà disponibile all'indirizzo `http://localhost:8501` (o come indicato nel terminale).

## Funzionalità

### Filtri Interattivi

La sidebar offre i seguenti controlli per filtrare i dati:

- **Seleziona periodo**: Slider bidirezionale per definire l'intervallo temporale da analizzare
- **Includi Weekend**: Checkbox per includere o escludere i giorni di sabato e domenica
- **Scarica dati filtrati**: Pulsante per esportare in formato CSV il dataset filtrato

### KPI Dinamici

Vengono visualizzate tre metriche principali, calcolate sui dati filtrati:

| Metrica | Descrizione |
|---------|-------------|
| **Consumo Medio** | Media del consumo elettrico nel periodo selezionato (MW) |
| **Picco Massimo** | Valore massimo di consumo registrato (MW) |
| **Picco Minimo** | Valore minimo di consumo registrato (MW) |

### Visualizzazioni Grafiche

#### 1. Trend Consumi Giornalieri
Grafico a linee che mostra l'evoluzione del consumo medio giornaliero nel periodo selezionato. Include l'evidenziazione del periodo di lockdown COVID-19 (marzo-maggio 2020) con un'area semitrasparente rossa.

#### 2. Heatmap Consumi Medio (Ora × Giorno)
Matrice di calore che visualizza il consumo medio aggregato per combinazione di ora del giorno e giorno della settimana. I colori più intensi indicano consumi più elevati.

#### 3. Confronto Giorni Feriali vs Weekend
Grafico a linee sovrapposte che confronta i pattern orari di consumo tra giorni lavorativi (lunedì-venerdì) e fine settimana (sabato-domenica).

#### 4. Distribuzione Mensile dei Consumi (Box Plot)
Box plot che mostra la distribuzione statistica dei consumi per ogni mese dell'anno, evidenziando mediane, quartili e valori anomali.

#### 5. Bonus: Confronto Annuale 2019 vs 2020
Grafico comparativo tra il consumo giornaliero medio del 2019 e del 2020, per evidenziare l'impatto della pandemia COVID-19 sui consumi elettrici. Il periodo di lockdown è evidenziato con un'area grigia.

## Architettura del Progetto

```
Energy_Dashboard/
├── app.py              # Applicazione Streamlit principale
├── requirements.txt    # Dipendenze Python
├── README.md          # Documentazione del progetto
└── data/
    └── it.csv         # Dataset dei consumi elettrici
```

## Componenti Principali

### Funzione [`load_process_data()`](app.py:71)
Gestisce il caricamento del dataset CSV e l'arricchimento dei dati con feature temporali (ora, giorno della settimana, mese, anno). Identifica anche i giorni di weekend e calcola i KPI globali.

### Funzioni di Preparazione Dati per Grafici
Ogni grafico dispone di una funzione dedicata che trasforma i dati in formato adatto per la visualizzazione:

- [`graph1_temp_trend()`](app.py:107) - Aggregazione giornaliera e identificazione periodo COVID
- [`graph2_heatmap()`](app.py:127) - Pivot table ora × giorno della settimana
- [`graph3_weekday_vs_weekend()`](app.py:156) - Aggregazione per tipo di giornata
- [`graph4_monthly_distribution()`](app.py:171) - Ordinamento mensile per box plot
- [`graph_covid_comparison()`](app.py:190) - Filtraggio e confronto 2019-2020

### Gestione Cache
La funzione [`load_data_cached()`](app.py:212) utilizza il decorator `@st.cache_data` di Streamlit per memorizzare in cache il dataset processato, migliorando le performance successive.

### Gestione Errori
L'applicazione include controlli robusti per gestire:

- Dataset vuoti o invalidi
- File CSV non trovato
- Errori imprevisti durante il caricamento

## Tema e Aspetto

La dashboard utilizza un tema scuro con sfondo a gradiente, configurato tramite CSS personalizzato iniettato nel markup HTML di Streamlit. Le metriche e i grafici adottano palette colori adattate al tema (dark mode).

## Note Tecniche

- I dati temporali vengono automaticamente convertiti in formato `datetime` e indicizzati
- Il sistema utilizza il fuso orario locale del sistema per la gestione delle date
- L'applicazione supporta il download dei dati filtrati in formato UTF-8
- I grafici utilizzano template Plotly ottimizzati per la visualizzazione scura