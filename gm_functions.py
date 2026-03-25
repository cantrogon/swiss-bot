from csv_txn import csv_edit, csv_dict_edit
from utils import get_txt, get_csv, add_csv, write_txt
from score_calculation import calculate_scores, get_matrix_from_matches
from pairings import get_pairings_random, get_pairings_chain, get_pairings_lp

PLAYERS_PATH = "data/participants.csv"
STANDINGS_PATH = "data/standings.csv"
MATCHES_PATH = "data/matches.csv"
ROUND_PATH = "data/round.txt"
# NUM_PLAYERS = 16
NUM_PLAYERS = len(get_csv(PLAYERS_PATH)) - 1

def add_matches_csv(round, new_matches):
    with csv_dict_edit(MATCHES_PATH) as (rows, fields):

        if len(rows) <= 1: # no data
            current_match_id = 0
        else:
            current_match_id = int(rows[-1]["match_id"]) + 1
        
        for id1, id2 in new_matches:
            new_row = {
                "match_id": current_match_id,
                "round_id": round,
                "participant1_id": id1,
                "participant2_id": id2,
                "participant1_wins": '*',
                "participant2_wins": '*',
            }
            rows.append(new_row)
            current_match_id += 1


def add_new_matches_csv(round, match_type="random"):
    matches = get_new_matches(match_type)
    matches = [(a+1,b+1) for a,b in matches] # player id starts at 1
    add_matches_csv(round, matches)


def get_matches():
    data = get_csv(MATCHES_PATH)
    data = data[1:]
    data = [d[2:] for d in data]
    # data = [[int(val) for val in d] for d in data]
    new_data = []
    for row in data:
        try:
            new_data.append([int(row[0]),int(row[1]),float(row[2]),float(row[3])])
        except ValueError:
            continue

    for d in new_data: # player id from 1
        d[0] -= 1
        d[1] -= 1
    return new_data

def get_scores():
    matches = get_matches()
    # print(matches)
    scores = calculate_scores(matches, NUM_PLAYERS)
    # print(scores)
    return scores

def update_scores_csv():
    scores = get_scores()
    with csv_dict_edit(STANDINGS_PATH) as (rows, fields):
        if len(rows) != len(scores):
            print(f"Warning: Scores length ({len(scores)}) does not equal rows length ({len(rows)}).")
        for row, score in zip(rows, scores):
            row["score"] = score


def get_win_matrix():
    matches = get_matches()
    matrix = get_matrix_from_matches(matches, NUM_PLAYERS)
    return matrix

def get_new_matches(match_type):
    match match_type:
        case "random":
            return get_pairings_random(NUM_PLAYERS)
        case "chain":
            matches = get_matches()
            return get_pairings_chain(matches)
        case "lp":
            scores = get_scores()
            matrix = get_win_matrix()
            return get_pairings_lp(scores, matrix)
    return []

def set_round(n):
    write_txt(ROUND_PATH, str(n))





def show_standings():
    update_scores_csv()
    rows = get_csv(STANDINGS_PATH)
    header = rows[0]
    data = rows[1:]
    data = [[a,b,round(float(c)*100,1)] for a,b,c in data]
    
    wld = get_wld()
    data = [[a,b,w,l,d,c] for (a,b,c),(w,l,d) in zip(data,wld)]
    header = header[:2] + ["W","L","D"] + header[2:]
    
    data = sorted(data, key=lambda x: x[-1])[::-1]
    # data = sorted(data, key=lambda x: x[2])[::-1]
    rows = [header] + data

    return rows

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
    return wld



if __name__ == '__main__':
    pass
    
    # set_round(1)
    # add_new_matches_csv(1,"random")
    
    # set_round(2)
    # add_new_matches_csv(2,"chain")
    
    # set_round(3)
    # add_new_matches_csv(3,"lp")
    
    # update_scores_csv()
    # print(get_scores())
    # rows = show_standings()
    # for r in rows:
    #     print(r)

