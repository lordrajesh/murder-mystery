from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL
from database import save_game, save_suspect
import json
import uuid
import random


client = Groq(api_key=GROQ_API_KEY)


def generate_game() -> dict:
    game_id = str(uuid.uuid4())[:8]

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{
            "role": "user",
            "content": """Generate a murder mystery game. 
            
            Use a random setting — could be a mansion, hotel, ship, office, castle etc. Could be the present age, 1900s, 1800s, 2000s, modern, medieval or historical times. Make it different every time. Random seed: {random.randint(1, 99999)}

Return ONLY valid JSON, no explanation, no backticks.

Format:
{
    "crime_scene": "detailed description of the crime scene, victim, and how they were found",
    "killer_id": "suspect_2",
    "suspects": [
        {
            "suspect_id": "suspect_1",
            "name": "Full Name",
            "persona": "personality, background, and relationship to victim",
            "alibi": "what they claim they were doing at time of murder",
            "what_they_know": "what they actually know or saw that night",
            "is_killer": false
        },
        {
            "suspect_id": "suspect_2",
            "name": "Full Name",
            "persona": "personality, background, and relationship to victim",
            "alibi": "fabricated alibi since they are the killer",
            "what_they_know": "what they actually did that night",
            "is_killer": true
        },
        {
            "suspect_id": "suspect_3",
            "name": "Full Name",
            "persona": "personality, background, and relationship to victim",
            "alibi": "what they claim they were doing at time of murder",
            "what_they_know": "what they actually know or saw that night",
            "is_killer": false
        },
        {
            "suspect_id": "suspect_4",
            "name": "Full Name",
            "persona": "personality, background, and relationship to victim",
            "alibi": "what they claim they were doing at time of murder",
            "what_they_know": "what they actually know or saw that night",
            "is_killer": false
        }
    ]
}"""
        }],
        max_tokens=2000
    )

    content = response.choices[0].message.content.strip()
    content = content.replace("```json", "").replace("```", "").strip()
    game_data = json.loads(content)

    save_game(
        game_id=game_id,
        crime_scene=game_data["crime_scene"],
        killer_id=game_data["killer_id"]
    )

    suspects_out = []
    for suspect in game_data["suspects"]:
        save_suspect(game_id, suspect)
        suspects_out.append({
            "suspect_id": suspect["suspect_id"],
            "name": suspect["name"]
        })

    return {
        "game_id": game_id,
        "crime_scene": game_data["crime_scene"],
        "suspects": suspects_out
    }