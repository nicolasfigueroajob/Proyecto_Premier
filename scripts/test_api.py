
import requests
import pandas as pd

BASE_URL = "https://premier.72-60-245-2.sslip.io"

def test_connection():
    try:
        health = requests.get(f"{BASE_URL}/health").json()
        print(f"API Status: {health['status']}")
        print(f"Data Counts: {health['data_counts']}")
        
        # Standings
        print("\n--- Tabla de Posiciones (Top 5) ---")
        standings = requests.get(f"{BASE_URL}/standings").json()["standings"]
        df_standings = pd.DataFrame(standings)
        # Debugging columns
        # print("Columnas disponibles en standings:", df_standings.columns.tolist())
        # Column names in the guide: position, team_name, played, points (maybe simplified)
        # Let's try to find them or just show what's there
        cols = [c for c in ["position", "team_name", "played", "points", "pts", "team"] if c in df_standings.columns]
        if not cols:
            cols = df_standings.columns[:5].tolist()
        print(df_standings[cols].head(5).to_string(index=False))
        
        # Matches
        print("\n--- Últimos 5 Partidos ---")
        matches = requests.get(f"{BASE_URL}/matches?limit=5").json()["matches"]
        df_matches = pd.DataFrame(matches)
        print(df_matches[["date", "home_team", "away_team", "fthg", "ftag", "ftr"]].to_string(index=False))
        
    except Exception as e:
        print(f"Error conectando a la API: {e}")

if __name__ == "__main__":
    test_connection()
