# config.py – keep only this kind of content
import random

DATABASE_PATH = "bot_database.sqlite"
IMAGE_DIR = "img"
CUM_DIR = "cum"
CARDS_DIR = "cards"
TEMP_DIR = "temp"

POOR_ROLE_ID = 1266812216729014494

MAX_FILE_SIZE_MB = 8
MAX_CONCURRENT_HEAVY_COMMANDS = 2
GLAZE_COOLDOWN = 5
GIFITIZE_COOLDOWN = 10

GUMBY_ASCII = """
            _.-,
        __.'   |   .,
      ,'_   _  | :` ;
      |'_` '_`|' : ,'
      |(o) (o)|  ; ;   
      `|  A  |'  ; ;
    _..| `-' |..'.'
  .'.--.     .--'
.'.'   |     |
| :    |     |
: |    |     |
`.`.   ;     :
  `'   Y  .  Y
       |  |  |
       |  |  |
       ;  |  :
      /   |   \\
NIG  ;    |    :
    /_____|_____\\
"""

KEYWORDS = ["retard", "tard", "retarded", "rtard"]

SPECIFIC_KEYWORD_RESPONSES = {
    "cringe": lambda: f"{random.randint(0, 100)}% Cringe!",
    "based": lambda: f"{random.randint(0, 100)}% Based!",
}
