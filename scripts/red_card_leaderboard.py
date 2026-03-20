
import requests
import pandas as pd
import os

BASE_URL = "https://premier.72-60-245-2.sslip.io"

def get_red_card_leaderboard():
    """Genera una tabla de posiciones de jugadores con tarjetas rojas/segundas amarillas."""
    
    print("Consultando eventos de tarjetas en la API...")
    try:
        # Consultamos eventos de tipo Card. Límite de 5000 para capturar todo el volumen.
        resp = requests.get(f"{BASE_URL}/events?event_type=Card&limit=5000")
        resp.raise_for_status()
        cards = resp.json()["events"]
    except Exception as e:
        print(f"Error al consultar la API: {e}")
        return None

    # Definimos los calificadores que cuentan como expulsión
    # 33 = Red Card
    # 32 = Second Yellow Card
    red_types = ['Red', 'SecondYellow']
    
    red_events = []
    for card in cards:
        is_red = False
        for q in card.get('qualifiers', []):
            display_name = q.get('type', {}).get('displayName', '')
            if display_name in red_types:
                is_red = True
                break
        
        if is_red:
            red_events.append({
                'Jugador': card.get('player_name', 'Desconocido'),
                'Equipo': card.get('team_name'),
                'Tipo': display_name
            })
            
    if not red_events:
        print("No se encontraron tarjetas rojas en la muestra.")
        return None

    # Crear DataFrame y agrupar
    df = pd.DataFrame(red_events)
    leaderboard = df.groupby(['Jugador', 'Equipo']).size().reset_index(name='Rojas')
    
    # Ordenar por número de rojas descendente
    leaderboard = leaderboard.sort_values(by='Rojas', ascending=False)
    
    return leaderboard

def plot_leaderboard(df):
    """Genera una gráfica de barras estética para el leaderboard."""
    if df is None or df.empty:
        return

    # Tomamos el top 10 para que la gráfica no sea ilegible
    top_10 = df.head(10).iloc[::-1] # Invertimos para barras horizontales de arriba a abajo

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor('#1a0505') # Fondo rojo muy oscuro
    ax.set_facecolor('#1a0505')

    # Barras de color "Blood Red"
    bars = ax.barh(top_10['Jugador'] + " (" + top_10['Equipo'] + ")", top_10['Rojas'], 
                   color='#ff3333', edgecolor='white', height=0.6)

    # Estética
    plt.title("PREMIER LEAGUE: TOP 10 TARJETAS ROJAS", color='white', fontsize=18, weight='bold', pad=20)
    plt.xlabel("Total Expulsiones", color='gray', fontsize=12)
    
    # Etiquetas de datos
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 0.1, bar.get_y() + bar.get_height()/2, f'{int(width)}', 
                va='center', color='white', fontweight='bold')

    # Spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_color('#444444')
    ax.spines['left'].set_color('#444444')
    
    ax.tick_params(axis='x', colors='white')
    ax.tick_params(axis='y', colors='white', labelsize=11)

    plt.tight_layout()
    
    if not os.path.exists('visualizations'):
        os.makedirs('visualizations')
        
    save_path = 'visualizations/red_cards_leaderboard.png'
    plt.savefig(save_path, facecolor='#1a0505', dpi=150)
    print(f"Gráfica guardada en: {save_path}")
    plt.close()

if __name__ == "__main__":
    import matplotlib.pyplot as plt # Import local para evitar bugs en entornos sin display
    print("--- GENERANDO LEADERBOARD ---")
    lb = get_red_card_leaderboard()
    
    if lb is not None:
        print(f"Encontradas {len(lb)} registros de expulsiones.")
        plot_leaderboard(lb)
    else:
        print("Sin datos para procesar.")
