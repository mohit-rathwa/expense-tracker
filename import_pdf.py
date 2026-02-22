import pdfplumber
import csv
import os

FILE_NAME = "expenses.csv"

def extract_text_from_pdf(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        text = ""
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text

def parse_transactions(text):
    lines = text.strip().split('\n')
    transactions = []
    for line in lines:
        parts = line.split()
        # Expected format: date description amount (e.g., 2025-03-01 Grocery Store 45.67)
        if len(parts) >= 3:
            date = parts[0]
            amount = parts[-1]  # last part is amount
            description = ' '.join(parts[1:-1])
            transactions.append({
                'date': date,
                'description': description,
                'amount': amount
            })
    return transactions

def append_to_csv(transactions):
    file_exists = os.path.isfile(FILE_NAME)
    with open(FILE_NAME, 'a', newline='') as f:
        fieldnames = ['description', 'amount', 'category', 'date']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        for t in transactions:
            # For now, assign a default category (you can improve this later)
            t['category'] = 'Imported'
            writer.writerow(t)

def main():
    pdf_path = input("Enter path to PDF statement (e.g., sample_statement.pdf): ").strip()
    if not os.path.exists(pdf_path):
        print("File not found. Make sure the path is correct.")
        return
    print("Extracting text from PDF...")
    text = extract_text_from_pdf(pdf_path)
    transactions = parse_transactions(text)
    print(f"Found {len(transactions)} transactions.")
    if transactions:
        append_to_csv(transactions)
        print("Transactions added to expenses.csv")
    else:
        print("No transactions found. Check the PDF format.")

if __name__ == "__main__":
    main()