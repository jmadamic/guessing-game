import random
import sqlite3
from db_functions import connect_to_db, create_table, insert_result, query_results

MAX_ATTEMPTS = 7
RANGE_MIN = 1
RANGE_MAX = 100


def play_game():
    secret = random.randint(RANGE_MIN, RANGE_MAX)
    attempts = 0

    print(f"\nI'm thinking of a number between {RANGE_MIN} and {RANGE_MAX}.")
    print(f"You have {MAX_ATTEMPTS} attempts. Good luck!\n")

    while attempts < MAX_ATTEMPTS:
        remaining = MAX_ATTEMPTS - attempts
        try:
            guess = int(input(f"Attempt {attempts + 1}/{MAX_ATTEMPTS} — Enter your guess: "))
        except ValueError:
            print("Invalid input. Please enter a whole number.")
            continue

        if not (RANGE_MIN <= guess <= RANGE_MAX):
            print(f"Please enter a number between {RANGE_MIN} and {RANGE_MAX}.")
            continue

        attempts += 1

        if guess == secret:
            print(f"\nCorrect! The number was {secret}.")
            print(f"You got it in {attempts} attempt{'s' if attempts != 1 else ''}!")
            return guess, secret, "Win", attempts
        elif guess < secret:
            print(f"Too low!  ({remaining - 1} attempt{'s' if remaining - 1 != 1 else ''} left)")
        else:
            print(f"Too high! ({remaining - 1} attempt{'s' if remaining - 1 != 1 else ''} left)")

    print(f"\nOut of attempts! The number was {secret}.")
    return guess, secret, "Loss", attempts


if __name__ == "__main__":
    conn = connect_to_db()
    create_table(conn)

    while True:
        user_guess, secret, result, attempts = play_game()
        insert_result(conn, user_guess, secret, result, attempts)

        print("\n--- Recent Results ---")
        query_results(conn, 0)

        again = input("\nPlay again? (y/n): ").strip().lower()
        if again != "y":
            break

    conn.close()
    print("Thanks for playing!")
