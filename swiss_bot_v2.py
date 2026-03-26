import os
import discord
from discord.ext import commands
from discord import ui
from discord import app_commands
# from csv_txn import csv_edit, csv_dict_edit
from utils import get_txt, get_csv, add_csv, get_csv_as_dicts, dicts_to_rows, create_csv_if_missing
from tournament import Tournament

# ===== Config =====

TOKEN = get_txt("token-test.txt")
PLAYERS_PATH = "data/participants.csv"
STANDINGS_PATH = "data/standings.csv"
MATCHES_PATH = "data/matches.csv"
LOG_PATH = "data/log.csv"
NUM_PLAYERS = len(get_csv(PLAYERS_PATH))

MSG_LIMIT = 2000
CHUNK_BUDGET = 1900  # leave room for headers/backticks/etc.

T = Tournament()
PLAYER_NAMES = T.get_players()


# def load_dashboards():
#     return {
#         'record_id': 'main', 
#         'channel_id': 1179217491768123483, 
#         'summary_message_id': 1486286105556025424, 
#         'detail_message_id': 1486286107133083719, 
#         'controls_message_id': 1486286108441706548
#     }


# CHANGE THESE
CHANNEL_ID = 1179217491768123483 
MESSAGE1_ID = 1486286105556025424 
MESSAGE2_ID = 1486286107133083719 

# ===== Initialisation =====

class Bot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self) -> None:
        print("setup hook'd")
        self.add_view(DashboardControls()) # Re-register persistent view after restart
        await self.tree.sync()


bot = Bot()


# ===== Helpers =====


def format_table_pretty(
    rows: list[list[str]], 
    has_header: bool = False, 
    insert_separators: list[int] = [],
    insert_rows: list[tuple] = [],
) -> str:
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

    sep = "-+-".join("-" * w for w in col_widths)

    rows_formatted = [fmt_row(r) for r in norm]
    for i in sorted(insert_separators, reverse=True):
        rows_formatted.insert(i, sep)
    for i, val in sorted(insert_rows, key=lambda x: x[0], reverse=True):
        if val == "SEPARATOR": # hacky
            rows_formatted.insert(i, sep)
        else:
            rows_formatted.insert(i, val)
    if has_header:
        rows_formatted.insert(1, sep)

    table = "\n".join(rows_formatted)

    return f"```\n{table}\n```"


# Updates a specified message, from an interaction source
async def update_message(interaction, content, channel_id, message_id):
    channel = interaction.client.get_channel(channel_id)
    if channel is None:
        channel = await interaction.client.fetch_channel(channel_id)
    message = await channel.fetch_message(message_id)
    await message.edit(content=content)



# ===== Misc =====

async def update_backend(player1: str, player2: str, wins1: float, wins2: float) -> None:
    match_found = T.update_matches(player1, player2, wins1, wins2)
    if match_found:
        T.save_matches()
        T.save_standings()
        print("UPDATE:", player1, player2, wins1, wins2)
        return True
    else:
        return False

def sort_and_group_starts(data):
    data_sorted = sorted(data, key=lambda x: x[0])

    start_indexes = []
    prev_n = None

    for i, row in enumerate(data_sorted):
        n = row[0]
        if n != prev_n:
            start_indexes.append((i, n))
            prev_n = n

    data_no_first = [d[1:] for d in data_sorted]
    return data_no_first, start_indexes

def get_text_matches():
    data = T.get_display_matches()
    data_no_id, start_indexes = sort_and_group_starts(data)
    inserts = []
    for i, round_id in start_indexes:
        inserts.append((i, "SEPARATOR"))
        inserts.append((i, f"Round {round_id}"))
        inserts.append((i, "SEPARATOR"))

    table = format_table_pretty(data_no_id, insert_rows=inserts)
    return "# Matches\n" + table

def get_text_standings():
    data = T.get_display_standings()
    table = format_table_pretty(data, has_header=True)
    return "# Standings\n" + table


# ===== Bot Stuff =====

def print_dashboard(
    channel_id: int,
    message1_id: int,
    message2_id: int,
    controls_message_id: int,
):
    db = {
        "channel_id": channel_id,
        "message1_id": summary_message_id,
        "message2_id": detail_message_id,
        "controls_message_id": controls_message_id,
    }
    print(db)


class UpdateModal(ui.Modal, title="Enter results"):
    player_options = [discord.SelectOption(label=name, value=name) for name in PLAYER_NAMES]
    number_options = [discord.SelectOption(label=name, value=name) for name in range(4)]
    number_options[0].default = True

    player1_field = ui.Label(
        text="Player 1",
        component=ui.Select(
            placeholder="Choose a player",
            options=player_options,
            required=True,
        ),
    )

    wins1_field = ui.Label(
        text="Player 1 wins",
        # component=ui.TextInput(
        component=ui.Select(
            placeholder="Enter a number",
            required=True,
            options=number_options,
            # style=discord.TextStyle.short,
        ),
    )

    player2_field = ui.Label(
        text="Player 2",
        component=ui.Select(
            placeholder="Choose a player",
            options=player_options,
            required=True,
        ),
    )

    wins2_field = ui.Label(
        text="Player 2 wins",
        component=ui.Select(
            placeholder="Enter a number",
            required=True,
            options=number_options,
        ),
    )

    draws_field = ui.Label(
        text="Draws",
        component=ui.Select(
            placeholder="Enter a number",
            required=True,
            options=number_options,
        ),
    )


    async def on_submit(self, interaction: discord.Interaction) -> None:
        player1 = self.player1_field.component.values[0]
        player2 = self.player2_field.component.values[0]
        wins1 = float(self.wins1_field.component.values[0])
        wins2 = float(self.wins2_field.component.values[0])
        draws = float(self.draws_field.component.values[0])
        wins1 += draws * 0.5
        wins2 += draws * 0.5

        # try:
        #     wins1 = float(self.wins1_field.component.value)
        #     wins2 = float(self.wins2_field.component.value)
        # except ValueError:
        #     await interaction.response.send_message("Amounts must be valid numbers.", ephemeral=True)
        #     return

        await interaction.response.defer(ephemeral=True)

        match_found = await update_backend(player1, player2, wins1, wins2)

        if match_found:
            await update_displays(interaction)
            await interaction.followup.send(f"Recorded: {player1} went {int_if_whole(wins1)}-{int_if_whole(wins2)} against {player2}", ephemeral=True)
        else:
            await interaction.followup.send(f"Error: Match not found for {player1} vs {player2}", ephemeral=True)

async def update_displays(interaction):
    await update_message(interaction, get_text_standings(), CHANNEL_ID, MESSAGE1_ID)
    await update_message(interaction, get_text_matches(), CHANNEL_ID, MESSAGE2_ID)

def int_if_whole(x):
    if isinstance(x, float) and x.is_integer():
        return int(x)
    return x


class DashboardControls(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(
        label="Enter results",
        style=discord.ButtonStyle.primary,
        custom_id="dashboard:update_values",
    )
    async def update_values(self, interaction: discord.Interaction, button: ui.Button) -> None:
        await interaction.response.send_modal(UpdateModal())


@bot.tree.command(name="dashboard_create")
async def dashboard_create(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)

    message1 = await interaction.channel.send(get_text_standings())
    message2 = await interaction.channel.send(get_text_matches())

    view = DashboardControls()
    # controls_message = await interaction.channel.send("Press to update:", view=view)
    controls_message = await interaction.channel.send(view=view)

    print_dashboard(
        channel_id=interaction.channel_id,
        message1_id=message1.id,
        message2_id=message2.id,
        controls_message_id=controls_message.id,
    )

    await interaction.followup.send("Dashboard created.", ephemeral=True)



@bot.tree.command(name="rawr", description="rawr")
async def rawr(interaction: discord.Interaction):
    await interaction.response.send_message("RAWR")


@bot.tree.command(name="reload", description="Please don't touch")
async def reload(interaction: discord.Interaction):
    T.load()
    await update_displays(interaction)
    await interaction.response.send_message("Reloaded data", ephemeral=True)



@bot.event
async def on_ready():
    # try:
    #     synced = await bot.tree.sync()
    #     print(f"Synced {len(synced)} app commands")
    # except Exception as exc:
    #     print(f"Command sync failed: {exc}")

    print(f"Logged in as {bot.user} ({bot.user.id})")




if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Set DISCORD_TOKEN in your environment.")
    bot.run(TOKEN)
