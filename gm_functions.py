from tournament import Tournament

T = Tournament()

def start_round_1():
    T.set_round(1)
    T.add_new_matches("random", 1)
    T.save_matches()
    print("Random matches set")
    print("Round 1 start!")
    print("(Please reload bot)")
    print("(Remember to private dashboard creation)")

def start_round_2():
    T.set_round(2)
    T.add_new_matches("chain", 2)
    T.save_matches()
    print("Chain matches set")
    print("Round 2 start!")
    print("(Please reload bot)")


def start_round_3():
    T.set_round(3)
    T.add_new_matches("lp", 3)
    T.save_matches()
    print("LP matches set")
    print("Round 3 start!")
    print("(Please reload bot)")


import random
def quick_random_pairs(list1, list2):
    a = list1.copy()
    b = list2.copy()

    random.shuffle(a)
    random.shuffle(b)

    pair_count = min(len(a), len(b))

    pairs = list(zip(a[:pair_count], b[:pair_count]))

    leftover1 = a[pair_count:]
    leftover2 = b[pair_count:]

    return pairs, leftover1, leftover2


if __name__ == '__main__':
    pass
    # print(quick_random_pairs([1,3,4,7],[0,2,5,6,8,10]))
    # start_round_1()
    # start_round_2()
    # start_round_3()