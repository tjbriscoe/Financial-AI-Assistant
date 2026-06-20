from chat import Chat

if __name__ == "__main__":
    user_profile = {
        "name": "Tim",
        "age": 25,
        "income": {"salary": 3000, "freelance": 0, "other": 0},
        "expenses": {"rent": 1000, "food": 400, "transport": 100, 
                     "subscriptions": 50, "other": 100},
        "habits": "Test user"
    }
    goals = [
        {"horizon": "3m", "target": "Save $500", "amount": 500}
    ]

    bot = Chat(user_profile=user_profile, goals=goals)
    print("Plutos is ready. Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("Goodbye!")
            break
        print(f"Plutos: {bot.chat(user_input)}\n")