# Swiss Bot

A Discord bot for running a swiss-style tourney.

To run, run `swiss_bot.py`. Must include `data/participants.csv`, which is a simple list of participants. Must include an appropriate Discord API token in `token.txt`.

Files
- `swiss_bot.py`: Runs the bot.
- `tournament.py`: Handles tournament logic.
- `pairings.py`: Handles player pairing logic.
- `score_calculation.py`: Calculates the scores of the players. Used as tiebreaker.
- `utils.py`: Utility functions.
- `gm_functions.py`: Manual functions for use during tournament.
