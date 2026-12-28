"""
text_console.py - Text-based DSA Test Console.
(To play the game itself in the terminal, run text_game.py instead.)

Run it from the project folder (the folder that contains dsa/):
    python text_console.py          open the menus
    python text_console.py check    run every self-check, then exit
"""

import sys

from console import array_menu, linked_list_menu, stack_queue_menu, hash_table_menu
from console import heap_menu, tree_menu, graph_menu, search_sort_menu
from console import complexity_demo, rules_check, game_checks, tool_checks, case_checks, screen_checks
from console.helpers import CheckReport, ask, pause, print_title


def run_all_checks():
    """Run every self-check and the rules scan. Returns True if all passed."""
    print_title("SELF-CHECKS  |  DSA library, game logic and screens")
    report = CheckReport()
    array_menu.run_checks(report)
    linked_list_menu.run_checks(report)
    stack_queue_menu.run_checks(report)
    hash_table_menu.run_checks(report)
    heap_menu.run_checks(report)
    tree_menu.run_checks(report)
    graph_menu.run_checks(report)
    search_sort_menu.run_checks(report)
    game_checks.run_checks(report)
    tool_checks.run_checks(report)
    case_checks.run_checks(report)
    screen_checks.run_checks(report)
    rules_check.run_checks(report)
    report.print_summary()
    return report.failed == 0


def show_main_menu():
    print_title("BEHIND THE CURTAIN: CASE FILES  |  DSA TEST CONSOLE (text)")
    print("   1  Array ................. evidence inventory")
    print("   2  Singly linked list .... investigation trail")
    print("   3  Doubly linked list .... clue navigation")
    print("   4  Circular linked list .. evidence photo carousel")
    print("   5  Stack ................. undo history")
    print("   6  Queue ................. pending leads")
    print("   7  Circular queue ........ active lead desk")
    print("   8  Deque ................. notebook")
    print("   9  Hash table ............ suspects by ID")
    print("  10  Heap / priority queue . leads ranked by urgency")
    print("  11  Binary tree ........... witness dialogue")
    print("  12  Binary search tree .... case records index")
    print("  13  AVL tree .............. self-balancing records index")
    print("  14  Graph ................. museum map and suspect network")
    print("  15  Searching ............. records computer")
    print("  16  Sorting ............... timeline wall")
    print("   R  Complexity race (step counters side by side)")
    print("   T  Run all self-checks")
    print("   Q  Quit")


def main():
    while True:
        show_main_menu()
        choice = ask("Choose").lower()
        if choice == "1":
            array_menu.run_menu()
        elif choice == "2":
            linked_list_menu.run_singly_menu()
        elif choice == "3":
            linked_list_menu.run_doubly_menu()
        elif choice == "4":
            linked_list_menu.run_circular_menu()
        elif choice == "5":
            stack_queue_menu.run_stack_menu()
        elif choice == "6":
            stack_queue_menu.run_queue_menu()
        elif choice == "7":
            stack_queue_menu.run_circular_queue_menu()
        elif choice == "8":
            stack_queue_menu.run_deque_menu()
        elif choice == "9":
            hash_table_menu.run_menu()
        elif choice == "10":
            heap_menu.run_menu()
        elif choice == "11":
            tree_menu.run_dialogue_menu()
        elif choice == "12":
            tree_menu.run_bst_menu()
        elif choice == "13":
            tree_menu.run_avl_menu()
        elif choice == "14":
            graph_menu.run_menu()
        elif choice == "15":
            search_sort_menu.run_search_menu()
        elif choice == "16":
            search_sort_menu.run_sort_menu()
        elif choice == "r":
            complexity_demo.run_demo()
        elif choice == "t":
            run_all_checks()
            pause()
        elif choice == "q":
            print("  Case closed. Goodbye!")
            return
        else:
            print("  Unknown choice.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        if run_all_checks():
            sys.exit(0)
        sys.exit(1)
    try:
        main()
    except (EOFError, KeyboardInterrupt):     # Ctrl+C or end of input
        print()
        print("  Console closed.")
