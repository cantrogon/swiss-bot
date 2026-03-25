import os
import discord
from discord import app_commands
from csv_txn import csv_edit, csv_dict_edit
from utils import get_txt, get_csv, add_csv, get_csv_as_dicts, dicts_to_rows
from gm_functions import update_scores_csv, get_matches

# ===== Config =====

TOKEN = get_txt("token-p.txt")
PLAYERS_PATH = "data/participants.csv"
STANDINGS_PATH = "data/standings.csv"
MATCHES_PATH = "data/matches.csv"
LOG_PATH = "data/log.csv"
NUM_PLAYERS = len(get_csv(PLAYERS_PATH)) - 1

MSG_LIMIT = 2000
CHUNK_BUDGET = 1900  # leave room for headers/backticks/etc.

def get_round():
    # return int(get_txt("data/round.txt"))
    return get_txt("data/round.txt")

# ===== Bot =====

class Bot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        # Global sync; set GUILD_ID to speed up dev syncs
        gid = os.getenv("GUILD_ID")
        if gid:
            guild = discord.Object(id=int(gid))
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()

bot = Bot()



# ===== Helpers =====


def format_table_pretty(rows: list[list[str]]) -> str:
    """Format CSV rows as a nice aligned table in a code block."""
    if not rows:
        return "```(empty CSV)```"

    # Normalize rows (ragged -> fill with empty string)
    width = max(len(r) for r in rows)
    norm = [[(r[i] if i < len(r) else "") for i in range(width)] for r in rows]

    # Column widths
    col_widths = [max(len(str(row[i])) for row in norm) for i in range(width)]

    def fmt_row(r):
        return " | ".join(str(c).ljust(col_widths[i]) for i, c in enumerate(r))

    header = fmt_row(norm[0])
    sep = "-+-".join("-" * w for w in col_widths)
    body = [fmt_row(r) for r in norm[1:]]
    table = "\n".join([header, sep] + body)

    return f"```\n{table}\n```"


def get_names_map():
    rows = get_csv(PLAYERS_PATH)
    names_map = {id:name for id,name in rows[1:]}
    return names_map



# ===== Commands =====


# @bot.tree.command(name="add_score", description="Add a score.")
# @app_commands.describe(
#     id1="First player ID",
#     id2="Second player ID",
#     wins1="First player wins",
#     wins2="Second player wins",
# )
async def add_score(interaction: discord.Interaction, id1: str, id2: str, wins1: str, wins2: str):
    await interaction.response.defer(thinking=False)
    
    # adding data to csv
    current_scores = get_csv(MATCHES_PATH)
    if len(current_scores) <= 1: # no data
        new_match_id = 0
    else:
        new_match_id = int(current_scores[-1][0]) + 1
    row = [new_match_id, get_round(), id1, id2, wins1, wins2]
    add_csv(MATCHES_PATH, row)
    
    output_text = get_score_user_response_text(id1, id2, wins1, wins2)
    await interaction.followup.send(output_text)


@bot.tree.command(name="update_score", description="Update a score.")
@app_commands.describe(
    id1="First player ID",
    id2="Second player ID",
    wins1="First player wins",
    wins2="Second player wins",
)
async def update_score(interaction: discord.Interaction, id1: str, id2: str, wins1: str, wins2: str):
    await interaction.response.defer(thinking=False)
    
    # updating data in csv
    current_round = get_round()
    with csv_dict_edit(MATCHES_PATH) as (rows, fields):
        round_matches = [r for r in rows if r["round_id"] == current_round]
        if len(round_matches) == 0:
            await interaction.followup.send(f"Round {current_round} matches not found")
            return

        # if a match found in current round, update that
        found = False
        for r in round_matches:
            p1, p2 = r["participant1_id"], r["participant2_id"]
            if p1 == id1 and p2 == id2:
                r["participant1_wins"], r["participant2_wins"] = wins1, wins2
                found = True
                break
            elif p1 == id2 and p2 == id1:
                r["participant1_wins"], r["participant2_wins"] = wins2, wins1
                found = True
                break
        if not found: # else add new match
            new_row = {
                "match_id": int(rows[-1]["match_id"]) + 1,
                "round_id": current_round,
                "participant1_id": id1,
                "participant2_id": id2,
                "participant1_wins": wins1,
                "participant2_wins": wins2,
            }
            rows.append(new_row)

    add_csv(LOG_PATH, [str(interaction.user),"update_score",current_round,id1,id2,wins1,wins2])

    output_text = get_score_user_response_text(id1, id2, wins1, wins2, is_update=found)
    await interaction.followup.send(output_text)

def get_score_user_response_text(id1, id2, wins1, wins2, is_update=False):
    # determining what to display to user
    winner, loser = (id1, id2) if wins1 > wins2 else (id2, id1)
    winner_wins, loser_wins = (wins1, wins2) if wins1 > wins2 else (wins2, wins1)
    is_draw = wins1 == wins2
    names_map = get_names_map()
    
    pre_word = "Updated" if is_update else "Added"

    normal_text = f"{pre_word}: {winner_wins}-{loser_wins} to {names_map[winner]} (id:{winner}) against {names_map[loser]} (id:{loser})"
    draw_text = f"{pre_word}: {wins1}-{wins2} draw between {names_map[id1]} (id:{id1}) and {names_map[id2]} (id:{id2})"
    output_text = normal_text if not is_draw else draw_text
    return output_text

@bot.tree.command(name="show_standings", description="Show the current standings.")
async def show_standings(interaction: discord.Interaction):
    update_scores_csv()
    # rows = get_csv(STANDINGS_PATH)
    # header = rows[0]
    # data = rows[1:]
    # data = [[a,b,round(float(c)*100,1)] for a,b,c in data]
    
    # # add win-lose-draw
    # wld = get_wld()
    # data = [[a,b,w,l,d,c] for (a,b,c),(w,l,d) in zip(data,wld)]
    # header = header[:2] + ["W","L","D"] + header[2:]
    
    # data = sorted(data, key=lambda x: x[-1])[::-1]
    # # data = sorted(data, key=lambda x: x[2])[::-1]
    # rows = [header] + data
    # # print(rows)

    rows = get_csv_as_dicts(STANDINGS_PATH)
    new_rows = []
    wld = get_wld()
    for r,(w,l,d) in zip(rows,wld):
        new_r = {
            "id": r["id"],
            "name": r["name"],
            "W": w,
            "L": l,
            # "D": d,
            "tiebreak": round(float(r["score"])*100,2),
        }
        new_rows.append(new_r)

    data = new_rows
    data = sorted(data, key=lambda x: (x["W"], -x["L"], x["tiebreak"]))
    data = data[::-1]

    data[0]["rank"] = 1
    for i,(d0,d1) in enumerate(zip(data,data[1:])):
        if (d0["W"], d0["L"], d0["tiebreak"]) == (d1["W"], d1["L"], d1["tiebreak"]):
            d1["rank"] = d0["rank"]
        else:
            d1["rank"] = i + 2

    for d in data:
        # d["tiebreak"] = f"{d["tiebreak"]:.2f}"
        d["tiebreak"] = f"{d["tiebreak"]-20:.2f}"

    # final_rows = dicts_to_rows(data, ["rank","id","name","W","L","D","tiebreak"])
    final_rows = dicts_to_rows(data, ["rank","id","name","W","L","tiebreak"])
    final_rows[0][0] = "#"
    final_rows[0][-1] = "tie"

    await show_csv(interaction, final_rows)

def get_wld():
    matches = get_matches()
    wld = [[0,0,0] for _ in range(NUM_PLAYERS)]
    for i in range(NUM_PLAYERS):
        for id1, id2, w1, w2 in matches:
            if id1 == i:
                wld[i][0] += w1 > w2
                wld[i][1] += w1 < w2
                wld[i][2] += w1 == w2
            elif id2 == i:
                wld[i][0] += w1 < w2
                wld[i][1] += w1 > w2
                wld[i][2] += w1 == w2
    # print(wld)
    return wld



@bot.tree.command(name="show_matches_all", description="Show all matches.")
async def show_matches_all(interaction: discord.Interaction):
    rows = get_csv(MATCHES_PATH)
    names_map = get_names_map()
    # print(names_map)
    # print(rows)
    rows = [[round_id, names_map[p1], f"{w1} - {w2}", names_map[p2]] for _, round_id, p1, p2, w1, w2 in rows[1:]]
    rows = [["Round","","",""]] + rows
    # print(rows)
    await show_csv(interaction, rows, False)

@bot.tree.command(name="show_matches", description="Show the matches for the current round.")
async def show_matches_round(interaction: discord.Interaction):
    rows = get_csv(MATCHES_PATH)
    names_map = get_names_map()
    current_round = get_round()
    # rows = [[p1, names_map[p1], f"{w1} - {w2}", names_map[p2], p2] for _, round_id, p1, p2, w1, w2 in rows[1:] if round_id == current_round]
    # rows = [["id1","player1",f"R{current_round}","player2","id2"]] + rows
    rows = [[f"{p1}-{names_map[p1]}", f"{w1} - {w2}", f"{p2}-{names_map[p2]}"] for _, round_id, p1, p2, w1, w2 in rows[1:] if round_id == current_round]
    rows = [["",f"R{current_round}",""]] + rows
    await show_csv(interaction, rows, False)

# @bot.tree.command(name="show_csv", description="Show the current standings.")
async def show_csv(interaction: discord.Interaction, rows: list, has_header = True):
    await interaction.response.defer(thinking=True)
    # if not file_path.exists():
        # await interaction.followup.send(f"File does not exist.")
        # return

    if not rows:
        await interaction.followup.send(f"File is empty.")
        return

    md = format_table_pretty(rows)
    header = ""
    if len(header) + len(md) <= MSG_LIMIT:
        await interaction.followup.send(header + md)
        return

    # Too long for one message: split across multiple messages, repeat table header for readability.
    await interaction.followup.send(header + "_Table is long; sending in parts below._")
    if has_header:
        table_header = "\n".join(md.splitlines()[:2]) + "\n"  # header + divider
        body_lines = md.splitlines()[2:]
    else:
        table_header = ""
        body_lines = md.splitlines()
    current = table_header
    for line in body_lines:
        if len(current) + len(line) + 1 > CHUNK_BUDGET:
            await interaction.followup.send(current)
            current = table_header + line + "\n"
        else:
            current += line + "\n"
    if current.strip():
        await interaction.followup.send(current)



@bot.tree.command(name="rawr", description="rawr")
async def rawr(interaction: discord.Interaction):
    await interaction.response.send_message("RAWR")


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Set DISCORD_TOKEN in your environment.")
    bot.run(TOKEN)
