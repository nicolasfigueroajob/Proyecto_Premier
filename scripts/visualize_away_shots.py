
import requests
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import os

# API URL
BASE_URL = "https://premier.72-60-245-2.sslip.io"

def get_all_away_shots():
    """Obtiene TODOS los disparos de equipos visitantes de la temporada eficientemente."""
    print("Obteniendo lista de partidos para mapear equipos...")
    try:
        # La API limita los resultados, 500 es seguro para los 291 partidos actuales
        matches_resp = requests.get(f"{BASE_URL}/matches?limit=500")
        matches_resp.raise_for_status()
        matches = matches_resp.json()["matches"]
        # Mapeo de match_id -> away_team
        match_to_away = {m['id']: m['away_team'] for m in matches}
    except Exception as e:
        print(f"Error cargando partidos: {e}")
        return pd.DataFrame()

    print("Extrayendo todos los disparos registrados en la API...")
    try:
        # Solicitamos los disparos (la API limita a 5000 por request máximo)
        shots_resp = requests.get(f"{BASE_URL}/events?is_shot=true&limit=5000")
        shots_resp.raise_for_status()
        all_shots_data = shots_resp.json()["events"]
    except Exception as e:
        print(f"Error cargando disparos: {e}")
        return pd.DataFrame()

    # Filtramos solo los disparos que pertenecen al equipo visitante de su respectivo partido
    away_shots = []
    for s in all_shots_data:
        m_id = s.get('match_id')
        t_name = s.get('team_name')
        if m_id in match_to_away and t_name == match_to_away[m_id]:
            away_shots.append(s)
            
    return pd.DataFrame(away_shots)

def plot_shot_map(df_shots):
    """Genera una gráfica estética de los disparos sobre un campo de fútbol."""
    if df_shots.empty:
        print("No hay datos para graficar.")
        return

    # Estilo oscuro
    fig, ax = plt.subplots(figsize=(14, 10))
    fig.patch.set_facecolor('#0f0f0f')
    ax.set_facecolor('#0f0f0f')
    
    # Dibujo del medio campo ofensivo (50 a 100)
    plt.plot([50, 100], [0, 0], color='#333333', lw=1)
    plt.plot([50, 100], [100, 100], color='#333333', lw=1)
    plt.plot([100, 100], [0, 100], color='#333333', lw=2)
    plt.plot([50, 50], [0, 100], color='#333333', lw=1, ls='--')
    
    # Área de Penalty
    plt.plot([83, 83], [21.1, 78.9], color='#cccccc', lw=1.5)
    plt.plot([83, 100], [21.1, 21.1], color='#cccccc', lw=1.5)
    plt.plot([83, 100], [78.9, 78.9], color='#cccccc', lw=1.5)
    
    # Área Chica
    plt.plot([94.2, 94.2], [36.8, 63.2], color='#cccccc', lw=1.2)
    plt.plot([94.2, 100], [36.8, 36.8], color='#cccccc', lw=1.2)
    plt.plot([94.2, 100], [63.2, 63.2], color='#cccccc', lw=1.2)
    
    # Portería
    plt.plot([100, 100.5], [45.2, 54.8], color='#00ff88', lw=5) 

    # Datos
    goals = df_shots[df_shots['is_goal'] == True]
    misses = df_shots[df_shots['is_goal'] == False]
    
    # Plotting
    # Usamos hexbin o transparencia alta para los fallos si son muchos
    ax.scatter(misses['x'], misses['y'], c='#00d9ff', alpha=0.25, s=40, label='Disparo (No Gol)', edgecolors='none')
    
    # Goles: Estrellas amarillas/ámbar
    ax.scatter(goals['x'], goals['y'], c='#ffcc00', s=180, label=f'Goles Visitantes ({len(goals)})', 
               marker='*', edgecolors='white', zorder=10)
    
    # Títulos
    plt.title("PREMIER LEAGUE 2025-26\nMapa Consolidado: Ataque de Equipos Visitantes", 
              color='white', fontsize=22, weight='bold', pad=40)
    plt.text(75, -5, f"Análisis basado en {len(df_shots)} disparos de todos los partidos de la temporada", 
             color='gray', ha='center', fontsize=12, style='italic')
    
    # Leyenda
    legend = ax.legend(loc='lower center', bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=True, facecolor='#1a1a1a', edgecolor='#333333')
    for text in legend.get_texts():
        text.set_color("white")
        text.set_fontsize(13)
    
    ax.set_xlim(48, 102)
    ax.set_ylim(-10, 110)
    ax.axis('off')
    
    # Carpeta y Guardado
    if not os.path.exists('visualizations'):
        os.makedirs('visualizations')
    
    save_path = 'visualizations/full_season_away_shots.png'
    plt.savefig(save_path, facecolor='#0f0f0f', bbox_inches='tight', dpi=200)
    print(f"Gráfica completa guardada en: {save_path}")
    plt.close()

if __name__ == "__main__":
    print("--- INICIANDO PROCESAMIENTO TOTAL ---")
    df = get_all_away_shots()
    if not df.empty:
        print(f"¡Éxito! Procesados {len(df)} disparos de visitantes en toda la temporada.")
        plot_shot_map(df)
    else:
        print("No se pudieron recolectar datos.")
