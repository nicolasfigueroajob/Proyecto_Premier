
import requests
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import os

# API URL
BASE_URL = "https://premier.72-60-245-2.sslip.io"

def get_player_data():
    """Obtiene y limpia los datos de los jugadores de campo de toda la liga."""
    print("Cargando base de datos de jugadores (Paginando)...")
    try:
        # Página 1 (0-500)
        p1 = requests.get(f"{BASE_URL}/players?limit=500").json()["players"]
        # Página 2 (500-1000)
        p2 = requests.get(f"{BASE_URL}/players?limit=500&offset=500").json()["players"]
        players = p1 + p2
        df = pd.DataFrame(players)
    except Exception as e:
        print(f"Error cargando datos: {e}")
        return None, None

    # Limpieza: Solo jugadores de campo con minutos reales (evita outliers extremos de pocos minutos)
    df = df[df['position'] != 'GKP']
    df = df[df['minutes'] > 450]
    
    # Aseguramos tipos de datos numéricos
    cols_to_float = ['xG_per90', 'xA_per90', 'ict_index', 'bps', 'minutes', 'influence', 'threat']
    for col in cols_to_float:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    # Cálculo de métricas normalizadas
    # bps_per90: Eficiencia técnica y trabajo global
    df['bps_per90'] = df['bps'] / (df['minutes'] / 90)
    # ict_index_per90: Impacto ofensivo/creativo total
    df['ict_per90'] = df['ict_index'] / (df['minutes'] / 90)
    
    # Variables elegidas para el clustering de "Roles"
    features = ['xG_per90', 'xA_per90', 'ict_per90', 'bps_per90']
    
    X = df[features]
    return df, X

def perform_clustering(df, X):
    """Ejecuta el clustering K-Means con K=4."""
    # Escalado de características para que la distancia sea equitativa
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    print("Entrenando modelo K-Means (K=4)...")
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    df['cluster'] = kmeans.fit_predict(X_scaled)
    
    # Asignar nombres lógicos a los clusters basándonos en sus medias reales
    cluster_stats = df.groupby('cluster')[['xG_per90', 'xA_per90', 'bps_per90']].mean()
    
    mapping = {}
    for i in range(4):
        row = cluster_stats.loc[i]
        if row['xG_per90'] > 0.30: 
            mapping[i] = "Goleadores (Élite)"
        elif row['xA_per90'] > 0.14:
            mapping[i] = "Creadores (Visionarios)"
        elif row['bps_per90'] > 14:
            mapping[i] = "Motores (Trabajadores)"
        else:
            mapping[i] = "Rotación (Soporte)"
            
    df['cluster_name'] = df['cluster'].map(mapping)
    return df

def generate_visualization(df):
    """Crea una gráfica de dispersión representativa de los clusters."""
    fig, ax = plt.subplots(figsize=(13, 9))
    fig.patch.set_facecolor('#0d0d0d')
    ax.set_facecolor('#0d0d0d')
    
    # Paleta Neon
    palette = ['#00ffea', '#ff0077', '#f6ff00', '#7a00ff']
    
    scatter = sns.scatterplot(
        data=df, 
        x='xG_per90', 
        y='xA_per90', 
        hue='cluster_name',
        palette=palette,
        size='ict_per90', 
        sizes=(40, 400),
        alpha=0.6,
        edgecolor='white',
        lw=0.5,
        ax=ax
    )
    
    # Etiquetas para los jugadores más icónicos de cada cluster
    for cluster in df['cluster_name'].unique():
        # Tomamos los 3 con más minutos de cada cluster para que sean nombres conocidos
        top_players = df[df['cluster_name'] == cluster].sort_values(by='ict_per90', ascending=False).head(4)
        for _, player in top_players.iterrows():
            ax.text(
                player['xG_per90'], 
                player['xA_per90'] + 0.012, 
                player['web_name'], 
                color='white', 
                fontsize=11, 
                ha='center', 
                weight='bold',
                alpha=0.9
            )
            
    # Estética final
    plt.title("Arquetipos de Jugadores: K=4 Premier League 2025-26", color='white', fontsize=22, weight='bold', pad=40)
    plt.xlabel("Amenaza de Gol (xG por 90')", color='gray', fontsize=14)
    plt.ylabel("Visión y Asistencias (xA por 90')", color='gray', fontsize=14)
    
    plt.grid(color='#333333', linestyle='--', alpha=0.3)
    ax.tick_params(colors='white')
    
    # Leyenda
    plt.legend(title="Perfiles Identificados", title_fontsize=13, labelcolor='white', 
               facecolor='#1a1a1a', frameon=True, loc='upper right')
    
    output_dir = 'visualizations'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    save_path = f"{output_dir}/player_clusters_k4.png"
    plt.savefig(save_path, facecolor='#0d0d0d', bbox_inches='tight', dpi=150)
    print(f"Visualización de Clusters generada en: {save_path}")
    plt.close()

    # Imprimir resumen de clusters
    print("\n--- RESUMEN FINAL DEL CLUSTERING ---")
    summary = df.groupby('cluster_name').agg({
        'web_name': 'count',
        'xG_per90': 'mean',
        'xA_per90': 'mean',
        'bps_per90': 'mean'
    }).rename(columns={'web_name': 'Nº Jugadores'})
    print(summary)

if __name__ == "__main__":
    df_players, X_matrix = get_player_data()
    if df_players is not None:
        df_clustered = perform_clustering(df_players, X_matrix)
        generate_visualization(df_clustered)
