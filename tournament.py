# from csv_txn import csv_edit, csv_dict_edit
from utils import get_txt, get_csv, add_csv, save_csv, write_txt, get_csv_as_dicts, create_csv_if_missing, parse_number, dicts_to_csv_rows
from score_calculation import calculate_scores, get_matrix_from_matches
from pairings import get_pairings_random, get_pairings_chain, get_pairings_lp
import time

PLAYERS_PATH = "data/participants.csv"
STANDINGS_PATH = "data/standings.csv"
MATCHES_PATH = "data/matches.csv"
ROUND_PATH = "data/round.txt"
# LOG_PATH = "data/log.csv"
BACKUP_PATH = "data/backup/"
# NUM_PLAYERS = 16
NUM_PLAYERS = len(get_csv(PLAYERS_PATH))

class Tournament:

    # === Initial ===

    def __init__(self):
        self.load()

    def load(self):
        self.ensure_csv()
        self.matches = self.get_matches_from_csv()
        self.players = self.get_players_from_csv()

    def ensure_csv(self):
        create_csv_if_missing(STANDINGS_PATH, ['id','name','score'])
        create_csv_if_missing(MATCHES_PATH, ['match_id','round_id','p1_id','p2_id','p1_wins','p2_wins'])
        # create_csv_if_missing(LOG_PATH, [])

    def get_matches_from_csv(self):
        data = get_csv_as_dicts(MATCHES_PATH)
        return [{k: parse_number(v) for k,v in d.items()} for d in data]

    # def get_standings_from_csv(self):
    #     data = get_csv_as_dicts(STANDINGS_PATH)
    #     for d in data:
    #         d["id"] = int(d["id"])
    #         d["score"] = float(d["score"])
    #     return data

    def get_players_from_csv(self):
        return [p[0] for p in get_csv(PLAYERS_PATH)]



    # === Matches ===

    def add_empty_matches(self, new_matches: list, round: int = -1):
        if len(self.matches) <= 1: # no data
            current_match_id = 0
        else:
            current_match_id = int(self.matches[-1]["match_id"]) + 1
        
        for id1, id2 in new_matches:
            new_row = {
                "match_id": current_match_id,
                "round_id": round,
                "p1_id": id1,
                "p2_id": id2,
                "p1_wins": "*",
                "p2_wins": "*",
            }
            self.matches.append(new_row)
            current_match_id += 1

    def add_new_matches(self, match_type: str = "random", round: int = -1):
        matches = self.get_new_matches(match_type)
        self.add_empty_matches(matches, round)

    def get_matches(self):
        new_data = []
        for d in self.matches:
            if isinstance(d["p1_wins"], (int, float)) and  isinstance(d["p2_wins"], (int, float)):
                new_data.append([d["p1_id"],d["p2_id"],d["p1_wins"],d["p2_wins"]])
        return new_data

    def get_win_matrix(self):
        matches = self.get_matches()
        matrix = get_matrix_from_matches(matches, NUM_PLAYERS)
        return matrix

    def get_new_matches(self, match_type: str):
        match match_type:
            case "random":
                return get_pairings_random(NUM_PLAYERS)
            case "chain":
                matches = self.get_matches()
                return get_pairings_chain(matches)
            case "lp":
                scores = self.get_scores()
                matrix = self.get_win_matrix()
                return get_pairings_lp(scores, matrix)
        return []


    # === Standings ===

    def get_scores(self):
        matches = self.get_matches()
        # print(matches)
        scores = calculate_scores(matches, NUM_PLAYERS)
        # print(scores)
        return scores

    def get_standings(self):
        scores = self.get_scores()
        # if len(self.standings) != len(scores):
            # print(f"Warning: Scores length ({len(scores)}) does not equal standings length ({len(self.standings)}).")
        standings = [{"id":i, "name": self.get_player_from_id(i), "score": score} for i, score in enumerate(scores)]
        return standings


    # === Rounds ===

    def set_round(self, n):
        write_txt(ROUND_PATH, str(n))

    def get_round(self):
        return int(get_txt("data/round.txt"))
        # return get_txt("data/round.txt")


    # === Players ===

    def get_players(self):
        return self.players
        
    def get_player_from_id(self, id):
        return self.players[id]

    def get_id_from_player(self, player):
        return self.players.index(player)

    # === Display ===

    def int_if_whole(self, x):
        if isinstance(x, float) and x.is_integer():
            return int(x)
        return x

    def get_display_matches(self):
        data = [[
            m["round_id"],
            self.get_player_from_id(m["p1_id"]),
            f'{self.int_if_whole(m["p1_wins"])}-{self.int_if_whole(m["p2_wins"])}',
            self.get_player_from_id(m["p2_id"]),
        ] for m in self.matches]
        return data

    def get_display_standings(self):
        standings = self.get_standings()
        wld = self.get_wld()

        header = ['#','name','W','L','D','Q']
        data = [
            [s['name'],
            w,l,d,
            self.get_q_from_score(s['score'])
        ] for s,(w,l,d) in zip(standings,wld)]

        # win ratio > wins > less losses > win quality
        data = sorted(data, key=lambda x: (self.get_ratio(x[1], x[2]), x[1], -x[2], x[-1]), reverse=True) 
        data_with_rank = [[i+1] + d for i, d in enumerate(data)]

        rows = [header] + data_with_rank

        return rows

    def get_q_from_score(self, score):
        return round(float(score)*100,1)

    def get_ratio(self, a, b):
        if b == 0:
            if a == 0:
                return 0
            return float("inf")
        return a / b

    def get_wld(self):
        matches = self.get_matches()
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
        return wld


    # === Update ===

    def update_matches(self, player1: str, player2: str, wins1: float, wins2: float):
        round_id = self.get_round()
        for m in self.matches:
            if m["round_id"] == round_id and m["p1_id"] == self.get_id_from_player(player1) and m["p2_id"] == self.get_id_from_player(player2):
                m["p1_wins"] = wins1
                m["p2_wins"] = wins2
                return True
        print(f"Warning: No match found in Round {round_id} for {player1} vs {player2}.")
        return False


    # === Save ===

    def get_timestamp(self):
        return time.strftime("%Y-%m-%d-%H%M%S")

    def save_csv_backup(self, file_base, data):
        file_path = f"{BACKUP_PATH}{file_base}_{self.get_timestamp()}.csv"
        save_csv(file_path, data)

    def save_matches(self):
        data = dicts_to_csv_rows(self.matches, ['match_id','round_id','p1_id','p2_id','p1_wins','p2_wins'])
        self.save_csv_backup("matches", data)
        save_csv(MATCHES_PATH, data)

    def save_standings(self):
        standings = self.get_standings()
        data = dicts_to_csv_rows(standings, ['id','name','score'])
        # self.save_csv_backup("standings", data)
        save_csv(STANDINGS_PATH, data)







if __name__ == '__main__':
    # pass

    T = Tournament()
    
    T.set_round(1)
    T.add_new_matches("random", 1)
    T.save_matches()
    
    # T.set_round(2)
    # T.add_new_matches_csv("chain", 2)
    
    # T.set_round(3)
    # T.add_new_matches_csv("lp", 3)
    
    # update_scores_csv()
    # print(get_scores())
    # rows = show_standings()
    # for r in rows:
    #     print(r)

