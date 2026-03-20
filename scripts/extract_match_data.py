import re
import json
import os
import ast

def extract_data(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Extract matchHeaderJson
    match_header_match = re.search(r"matchHeaderJson: JSON\.parse\('(.*?)'\)", content)
    match_header = {}
    if match_header_match:
        try:
            match_header = json.loads(match_header_match.group(1).encode().decode('unicode_escape'))
        except: pass

    # 2. Extract players
    home_players = []
    home_players_match = re.search(r"homePlayers: JSON\.parse\('(.*?)'\)", content)
    if home_players_match:
        try:
            home_players = json.loads(home_players_match.group(1).encode().decode('unicode_escape'))
        except: pass

    away_players = []
    away_players_match = re.search(r"awayPlayers: JSON\.parse\('(.*?)'\)", content)
    if away_players_match:
        try:
            away_players = json.loads(away_players_match.group(1).encode().decode('unicode_escape'))
        except: pass

    # 3. Extract Head-to-Head (previousMeetings)
    h2h_match = re.search(r"previousMeetings:\s*(\[\[.*?\]\]\s*)", content, re.DOTALL)
    h2h_data = []
    if h2h_match:
        raw_h2h = h2h_match.group(1).strip()
        # Remove trailing comma if it exists before closing the property
        raw_h2h = re.sub(r',\s*$', '', raw_h2h)
        try:
            # ast.literal_eval is good for JS arrays
            h2h_data = ast.literal_eval(raw_h2h)
        except Exception as e:
            # Fallback to manual split if needed, but literals should work
            print(f"H2H parsing error: {e}")
            pass

    # 4. Extract Team Styles
    styles = {}
    style_blocks = re.findall(r"<h3>Estilo de (.*?)</h3>\s*<ul>(.*?)</ul>", content, re.DOTALL)
    for team, block in style_blocks:
        items = re.findall(r"<li.*?>(.*?)</li>", block, re.DOTALL)
        clean_items = [re.sub(r'<.*?>', '', item).strip() for item in items]
        styles[team] = clean_items

    # 5. Extract Forecast (only from the forecast section)
    forecast = []
    forecast_section_match = re.search(r'<div id="match-forecast">(.*?)</div>\s*</div>', content, re.DOTALL)
    if forecast_section_match:
        forecast_block = forecast_section_match.group(1)
        forecast_rows = re.findall(r"<tr.*?>\s*<td.*?>\s*<div>(.*?)</div>\s*</td>\s*<td.*?>\s*<span.*?>(.*?)</span>\s*</td>", forecast_block, re.DOTALL)
        for text, probability in forecast_rows:
            clean_text = re.sub(r'<.*?>', '', text).strip()
            forecast.append({"prediction": clean_text, "probability": probability})

    return {
        "match_id": match_header.get("Id"),
        "teams": {
            "home": match_header.get("HomeTeamName"),
            "away": match_header.get("AwayTeamName")
        },
        "tournament": match_header.get("TournamentName"),
        "date": match_header.get("StartDate"),
        "home_players_preview": [{"name": p["Name"], "rating": p["Rating"]} for p in home_players if p.get("Rating", 0) > 0],
        "away_players_preview": [{"name": p["Name"], "rating": p["Rating"]} for p in away_players if p.get("Rating", 0) > 0],
        "h2h_history_count": len(h2h_data),
        "recent_meetings": h2h_data[:5], # Just first 5 for the report
        "team_styles": styles,
        "match_forecast": forecast
    }

if __name__ == "__main__":
    file_path = "/home/icolas_igueroa_/code/Proyecto_Premier/Estadísticas Frente a Frente Manchester United-Aston Villa - Premier League 2025_2026.html"
    output_dir = "/home/icolas_igueroa_/code/Proyecto_Premier/data/processed"
    os.makedirs(output_dir, exist_ok=True)
    
    match_data = extract_data(file_path)
    
    output_file = os.path.join(output_dir, "manutd_aston_villa_processed.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(match_data, f, indent=4, ensure_ascii=False)
    
    print(f"Data successfully processed and saved to {output_file}")
