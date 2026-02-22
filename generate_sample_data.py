import pandas as pd
import random
from datetime import datetime, timedelta
import os

# Configuration
start_date = datetime(2025, 1, 1)
end_date = datetime(2025, 2, 22)
num_transactions = 150

# Categories with typical amounts and frequencies
categories = {
    'food': {'min': 5, 'max': 60, 'weekend_mult': 1.5, 'freq': 0.3},
    'transport': {'min': 3, 'max': 25, 'weekend_mult': 0.7, 'freq': 0.2},
    'shopping': {'min': 20, 'max': 200, 'weekend_mult': 2.0, 'freq': 0.15},
    'bills': {'min': 50, 'max': 500, 'weekend_mult': 0.3, 'freq': 0.1},
    'fun': {'min': 15, 'max': 150, 'weekend_mult': 2.5, 'freq': 0.15},
    'other': {'min': 5, 'max': 100, 'weekend_mult': 1.0, 'freq': 0.1}
}

# Descriptions for each category
descriptions = {
    'food': ['Starbucks', 'Chipotle', 'Pizza Hut', 'Domino\'s', 'McDonald\'s', 
             'Subway', 'Local cafe', 'Restaurant', 'Taco Bell', 'KFC', 'Burger King'],
    'transport': ['Uber', 'Lyft', 'Metro card', 'Gas station', 'Parking', 
                  'Taxi', 'Bus ticket', 'Train ticket', 'Bike share'],
    'shopping': ['Amazon', 'Walmart', 'Target', 'Best Buy', 'Nike', 'Zara', 
                 'H&M', 'Apple Store', 'GameStop', 'Sephora'],
    'bills': ['Electric bill', 'Internet bill', 'Phone bill', 'Rent', 
              'Water bill', 'Netflix', 'Spotify', 'Gym membership'],
    'fun': ['Movie tickets', 'Concert', 'Bar', 'Coffee shop', 'Games', 
            'Bowling', 'Mini golf', 'Museum', 'Zoo', 'Spotify'],
    'other': ['Gift', 'Donation', 'Medical', 'Books', 'Office supplies']
}

# Generate transactions
transactions = []
current_date = start_date

while current_date <= end_date:
    # Determine how many transactions today (0-3, more on weekends)
    is_weekend = current_date.weekday() >= 5
    max_txns = 4 if is_weekend else 2
    num_today = random.choices([0, 1, 2, 3], weights=[0.3, 0.4, 0.2, 0.1])[0]
    num_today = min(num_today, max_txns)
    
    for _ in range(num_today):
        # Pick category based on frequency
        cat = random.choices(
            list(categories.keys()),
            weights=[categories[c]['freq'] for c in categories.keys()]
        )[0]
        
        # Adjust amount based on weekend
        base_amount = random.uniform(categories[cat]['min'], categories[cat]['max'])
        if is_weekend:
            base_amount *= categories[cat]['weekend_mult']
        
        # Random hour (more activity in evenings and weekends)
        if is_weekend:
            hour = random.randint(10, 23)
        else:
            # Weekday: peaks at lunch (12-1) and evening (6-8)
            peak_choices = [12, 13, 18, 19, 20]
            if random.random() < 0.6:
                hour = random.choice(peak_choices)
            else:
                hour = random.randint(8, 22)
        
        minute = random.randint(0, 59)
        second = random.randint(0, 59)
        
        txn_date = current_date.replace(hour=hour, minute=minute, second=second)
        
        # Pick description
        desc = random.choice(descriptions[cat])
        
        transactions.append({
            'date': txn_date,
            'description': desc,
            'amount': round(base_amount, 2),
            'category': cat
        })
    
    current_date += timedelta(days=1)

# Create DataFrame
df = pd.DataFrame(transactions)

# Add some patterns:
# 1. More spending on paydays (1st and 15th)
payday_indices = df[df['date'].dt.day.isin([1, 15])].index
for idx in payday_indices[:5]:  # First few paydays
    df.loc[idx, 'amount'] *= 1.5
    df.loc[idx, 'category'] = 'shopping'

# 2. Make weekends have more fun/food
weekend_mask = df['date'].dt.weekday >= 5
df.loc[weekend_mask & (df['category'] == 'food'), 'amount'] *= 1.3
df.loc[weekend_mask & (df['category'] == 'fun'), 'amount'] *= 1.4

# 3. Add some large monthly bills
for month in range(1, 3):
    for day in [5, 10, 20, 25]:
        bill_date = datetime(2025, month, day, 9, 0, 0)
        bills = [
            {'desc': 'Rent', 'amount': 1200, 'cat': 'bills'},
            {'desc': 'Internet', 'amount': 65, 'cat': 'bills'},
            {'desc': 'Phone', 'amount': 85, 'cat': 'bills'},
            {'desc': 'Electricity', 'amount': 95, 'cat': 'bills'}
        ]
        for bill in bills:
            df = pd.concat([df, pd.DataFrame([{
                'date': bill_date,
                'description': bill['desc'],
                'amount': bill['amount'],
                'category': bill['cat']
            }])], ignore_index=True)

# Sort by date
df = df.sort_values('date').reset_index(drop=True)

# Save to CSV
df.to_csv('expenses.csv', index=False)
print(f"✅ Generated {len(df)} transactions from {start_date.date()} to {end_date.date()}")
print(f"📊 Total spent: ${df['amount'].sum():,.2f}")
print("\n📈 Category breakdown:")
print(df.groupby('category')['amount'].agg(['sum', 'count']).round(2))

# Show some stats
print("\n⏰ Weekend vs Weekday:")
weekend = df[df['date'].dt.weekday >= 5]['amount'].sum()
weekday = df[df['date'].dt.weekday < 5]['amount'].sum()
print(f"Weekend: ${weekend:,.2f}")
print(f"Weekday: ${weekday:,.2f}")
print(f"Weekend {((weekend/(weekday+weekend))*100):.1f}% of total")

print("\n📅 Busiest hour:")
hourly = df.groupby(df['date'].dt.hour)['amount'].sum()
print(f"Peak: {hourly.idxmax()}:00 - ${hourly.max():,.2f}")