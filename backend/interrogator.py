from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL
from database import get_suspect, get_memory, save_memory, get_game, mark_solved

client = Groq(api_key=GROQ_API_KEY)


def ask_suspect(game_id: str, suspect_id: str, question: str) -> dict:
    suspect = get_suspect(game_id, suspect_id)
    if not suspect:
        return {"error": "Suspect not found"}

    history = get_memory(game_id, suspect_id)

    system_prompt = f"""You are {suspect['name']} being interrogated about a murder.

Your personality and background: {suspect['persona']}
Your alibi: {suspect['alibi']}
What you know: {suspect['what_they_know']}
Are you the killer: {'Yes' if suspect['is_killer'] else 'No'}

Rules:
- Stay completely in character at all times
- If you are NOT the killer: answer honestly but you may be nervous or evasive
- If you ARE the killer: lie about your whereabouts, stick to your alibi, never confess
- Stay consistent with everything you have said before in this conversation
- React naturally if caught in a contradiction
- Never break character or mention being an AI
- Keep responses concise — 2-4 sentences"""

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(history)
    messages.append({"role": "user", "content": question})

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        max_tokens=300
    )

    answer = response.choices[0].message.content.strip()

    save_memory(game_id, suspect_id, "user", question)
    save_memory(game_id, suspect_id, "assistant", answer)

    return {
        "suspect_name": suspect["name"],
        "answer": answer
    }


def accuse(game_id: str, suspect_id: str) -> dict:
    game = get_game(game_id)
    suspect = get_suspect(game_id, suspect_id)

    if not game or not suspect:
        return {"error": "Game or suspect not found"}

    correct = game["killer_id"] == suspect_id

    if correct:
        mark_solved(game_id)

    # Find killer name for reveal
    from database import get_suspects
    all_suspects = get_suspects(game_id)
    killer = next((s for s in all_suspects if s["suspect_id"] == game["killer_id"]), None)
    killer_name = killer["name"] if killer else "Unknown"

    return {
        "correct": correct,
        "accused_name": suspect["name"],
        "killer_name": killer_name,
        "message": f"{'Correct! 🎉' if correct else f'Wrong! 😱 The killer was {killer_name}!'}"
    }