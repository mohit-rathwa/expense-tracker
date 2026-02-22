import csv
import os

FILE_NAME = "expenses.csv"

def load_expenses():
    expenses = []
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, mode='r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                row['amount'] = float(row['amount'])
                if 'category' not in row:
                    row['category'] = 'Other'
                expenses.append(row)
    return expenses

def save_expenses(expenses):
    with open(FILE_NAME, mode='w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=["description", "amount", "category", "date"])
        writer.writeheader()
        writer.writerows(expenses)

def add_expense(expenses):
    description = input("What did you spend on? ")
    amount = float(input("How much? $"))
    date = input("Date (YYYY-MM-DD) or press Enter for today: ")
    if not date:
        from datetime import date
        date = str(date.today())
    
    print("Choose a category:")
    print("1. Food")
    print("2. Transport")
    print("3. Entertainment")
    print("4. Other")
    cat_choice = input("Enter number (1-4): ")
    
    categories = ["Food", "Transport", "Entertainment", "Other"]
    category = categories[int(cat_choice)-1]
    
    expenses.append({
        "description": description,
        "amount": amount,
        "category": category,
        "date": date
    })
    save_expenses(expenses)
    print(f"Added: {description} - ${amount:.2f} ({category}) on {date}\n")

def show_summary(expenses):
    if not expenses:
        print("No expenses yet.\n")
        return
    
    total = 0
    print("\n--- All Expenses ---")
    for e in expenses:
        print(f"{e.get('date', 'No date')}: {e['description']} - ${e['amount']:.2f} ({e.get('category', 'Uncategorized')})")
        total += e['amount']
    print(f"TOTAL: ${total:.2f}\n")
    
    category_totals = {}
    for e in expenses:
        cat = e.get('category', 'Other')
        category_totals[cat] = category_totals.get(cat, 0) + e['amount']
    
    print("--- Spending by Category ---")
    for cat, amt in category_totals.items():
        print(f"{cat}: ${amt:.2f}")
    print()

def main():
    expenses = load_expenses()
    while True:
        print("\n1. Add expense")
        print("2. Show summary")
        print("3. Quit")
        choice = input("Choose an option: ")
        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            show_summary(expenses)
        elif choice == "3":
            break
        else:
            print("Invalid choice. Try again.\n")

if __name__ == "__main__":
    main()