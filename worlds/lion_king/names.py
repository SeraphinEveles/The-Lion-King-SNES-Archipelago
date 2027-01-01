GAME = "The Lion King"

LEVELS = [
    "The Pridelands", "Can't Wait to Be King", "Elephant Graveyard", "The Stampede", "Simba's Exile",
    "Hakuna Matata", "Simba's Destiny", "Be Prepared", "Simba's Return", "Pride Rock",
]
BONUS_STAGES = ["Bug Toss", "Bug Hunt I", "Bug Hunt II", "Bug Hunt III"]  # numbers 10 to 13
STAGES = LEVELS + BONUS_STAGES
STAMPEDE = 3
FINAL = 9
FIRST_BONUS = 10

CLIMB = "Climb"
ROAR = "Roar"
ROLL = "Roll"
SLASH = "Slash"
THROW = "Throw"
MOVES = {CLIMB: 1, ROAR: 2, ROLL: 4, SLASH: 8, THROW: 16}

RED_BEETLE = "Red Beetle"
BLUE_BEETLE = "Blue Beetle"


def access(level: int) -> str:
    return f"{STAGES[level]} Access"
