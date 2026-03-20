import json

def count_events_final(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
            
    # Standard location in WhoScored HTML
    start_str = 'matchCentreData: '
    if start_str not in content:
        return "matchCentreData not found"
        
    start_index = content.find(start_str) + len(start_str)
    
    # We need to find the matchId or the end of the JSON object
    # Often it ends with }, matchId:
    end_index = content.find(', matchId:', start_index)
    if end_index == -1:
        # Fallback to looking for end of script or similar
        end_index = content.find('};', start_index)
        
    json_text = content[start_index:end_index].strip()
    
    try:
        data = json.loads(json_text)
        events = data.get('events', [])
        
        home_incidents = data.get('home', {}).get('incidentEvents', [])
        away_incidents = data.get('away', {}).get('incidentEvents', [])
        all_incidents = home_incidents + away_incidents
        
        goals = sum(1 for e in all_incidents if e.get('type', {}).get('displayName') == 'Goal')
        cards = sum(1 for e in all_incidents if e.get('type', {}).get('displayName') == 'Card')
        subs = sum(1 for e in all_incidents if e.get('type', {}).get('displayName') in ['SubstitutionOn', 'SubstitutionOff'])
        
        # Match Info
        home_team = data.get('home', {}).get('name', 'Home')
        away_team = data.get('away', {}).get('name', 'Away')
        score = data.get('score', 'N/A')
        
        return {
            "match": f"{home_team} vs {away_team}",
            "score": score,
            "total_events": len(events),
            "summary": {
                "goals": goals,
                "cards": cards,
                "substitutions": subs // 2,
                "total_incidents": len(all_incidents)
            }
        }
    except Exception as e:
        # Robust counting via string searching if JSON fails
        return {
            "error": f"JSON Parse Error: {e}",
            "raw_counts": {
                "events": json_text.count('"eventId":'),
                "goals": json_text.count('"displayName":"Goal"'),
                "cards": json_text.count('"displayName":"Card"'),
                "subs": json_text.count('"displayName":"SubstitutionOn"')
            }
        }

if __name__ == "__main__":
    file_path = "/home/icolas_igueroa_/code/Proyecto_Premier/Estadísticas Frente a Frente Manchester United-Aston Villa - Premier League 2025_2026.html"
    print(json.dumps(count_events_final(file_path), indent=4))
