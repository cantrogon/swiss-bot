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





if __name__ == '__main__':
    pass
    # start_round_1()
    # start_round_2()
    # start_round_3()