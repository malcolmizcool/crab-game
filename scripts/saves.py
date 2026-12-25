import json
import os
SAVE_PATH = "data/player/data.json"

def create_save_file():
    os.makedirs("data/player", exist_ok=True)
    try:
        with open(SAVE_PATH, "r") as file:
            player_data = json.load(file)
    except FileNotFoundError:
        player_data = { 
            "game_version": 0.1,
            "player_info": {
                "name": "King Blob"
            },

            "unlocked_items": {}, #unlocks
            "unlocked_enemies": {}, #when an enemy is unlocked, perhaps create an entry to enemy_data?
            "unlocked_bosses": {},
            "unlocked_rooms": {},
            "unlocked_achievements": {},

            "enemy_data": {}, #times killed, times killed by, damage dealt, encounters
            "total_wins": {},
            "total_deaths": {},
            "performance": {
                "rating": 0,
                "winstreak": 0
            },
        }
        with open(SAVE_PATH, "w") as file:
            json.dump(player_data, file, indent=4)

def write_save_file(data, chat=None):
    try:
        with open(SAVE_PATH, "w") as file:
            json.dump(data, file, indent=4)
        if chat:
            chat.send("game saved!")
    except OSError:
        if chat:
            chat.send("error writing to save file. the game has not been saved.")


def open_save_file():
    if not os.path.exists(SAVE_PATH):
        create_save_file()
    with open(SAVE_PATH, "r") as file:
        return json.load(file)

def create_enemy_entry(save, enemy):
    save["enemy_data"][enemy] = {
        "kills": 0,
        "killed_by": 0,
        "damage_dealt": 0,
        "encounters": 0
    }

def modify_enemy_data(save, enemy, type, amount=1):
    if enemy not in save["enemy_data"]:
        create_enemy_entry(save, enemy)
    save["enemy_data"][enemy][type] += amount