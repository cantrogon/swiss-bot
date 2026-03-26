from tournament import Tournament

T = Tournament()

def start_round_1():
    T.set_round(1)
    T.add_new_matches("random", 1)
    T.save_matches()
    print("Please reload bot")

def start_round_2():
    T.set_round(2)
    T.add_new_matches("chain", 2)
    T.save_matches()
    print("Please reload bot")

def start_round_3():
    T.set_round(3)
    T.add_new_matches("lp", 3)
    T.save_matches()
    print("Please reload bot")




if __name__ == '__main__':
    pass
    # start_round_1()
    # start_round_2()
    # start_round_3()