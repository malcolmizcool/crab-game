ITEMS = {
    "receipt": {
        "item_no": 1,
        "name": "Receipt",
        "tooltip": "Hit them back!",
        "sprite": "items/receipt.png",
        "pools": ["room_clear", "treasure"],
        "quality": 2,
        "stats": {"damage": 0.5},
        "flags": [],
        "effects": ["rebound"],
        "particles": True,
    },
    "sour_grapes": {
        "item_no": 2,
        "name": "Sour Grapes",
        "tooltip": "'till you get right with Jesus :)",
        "sprite": "items/sourgrapes.png",
        "pools": ["room_clear", "treasure"],
        "quality": 4,
        "stats": {"damage": 2, "speed": 0.5, "fire_rate": -10, "range": 50, "shot_speed": .2},
        "flags": [],
        "effects": [],
        "particles": True,
    },
    "luminiferous_aether": {
        "item_no": 3,
        "name": "Luminiferous Aether",
        "tooltip": "Medium not needed? M and M are proud!",
        "sprite": "items/luminiferousaether.png",
        "pools": ["room_clear", "treasure"],
        "quality": 3,
        "stats": {"damage": 0.5, "fire_rate": -4, "range": 35, "shot_speed": .25},
        "flags": ["spectral"],
        "effects": ["wide_shot", "glow"],
        "particles": True
    }
}