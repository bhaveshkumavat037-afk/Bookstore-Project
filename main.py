import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime

# 1. 

class Bookstore:
    def _init_(self, inventory_file='inventory.csv', sales_file='sales.csv'):
        self.inventory_file = inventory_file
        self.sales_file = sales_file
        self.load_data()

    def load_data(self):
        """Loads data from CSV files or initializes sample data if files do not exist."""
        if os.path.exists(self.inventory_file):
            self.inventory_df = pd.read_csv(self.inventory_file)
        else:
            
            initial_inventory = {
                'Title': ['The Alchemist', 'Atomic Habits', 'Python Programming', 'Rich Dad Poor Dad'],
                'Author': ['Paulo Coelho', 'James Clear', 'John Smith', 'Robert Kiyosaki'],
                'Genre': ['Fiction', 'Self-Help', 'Education', 'Finance'],
                'Price': [300.0, 450.0, 500.0, 400.0],
                'Quantity': [20, 15, 10, 25]
            }
            self.inventory_df = pd.DataFrame(initial_inventory)
            self.inventory_df.to_csv(self.inventory_file, index=False)

        if os.path.exists(self.sales_file):
            self.sales_df = pd.read_csv(self.sales_file)
        else:
            
            initial_sales = {
                'Date': ['2026-01-10', '2026-01-15', '2026-02-01', '2026-02-10'],
                'Title': ['The Alchemist', 'Atomic Habits', 'The Alchemist', 'Rich Dad Poor Dad'],
                'Quantity Sold': [2, 3, 1, 4],
                'Total Revenue': [600.0, 1350.0, 300.0, 1600.0]
            }
            self.sales_df = pd.DataFrame(initial_sales)
            self.sales_df.to_csv(self.sales_file, index=False)

    def save_data(self):
        """Saves current DataFrames back to CSV files."""
        self.inventory_df.to_csv(self.inventory_file, index=False)
        self.sales_df.to_csv(self.sales_file, index=False)

    def add_book(self, title, author, genre, price, quantity):
        """Adds a new book or updates existing stock if title exists."""
       
        if price <= 0 or quantity <= 0:
            print("Error: Price and Quantity must be positive numbers.")
            return

        if title.lower() in self.inventory_df['Title'].str.lower().values:
            print(f"Book '{title}' already exists. Updating stock instead.")
            self.update_inventory(title, quantity)
            return

        new_book = pd.DataFrame([{
            'Title': title,
            'Author': author,
            'Genre': genre,
            'Price': float(price),
            'Quantity': int(quantity)
        }])
        
        self.inventory_df = pd.concat([self.inventory_df, new_book], ignore_index=True)
        self.save_data()
        print(f"Successfully added '{title}' to inventory.")

    def update_inventory(self, title, quantity):
        """Updates quantity for an existing book."""
        match = self.inventory_df[self.inventory_df['Title'].str.lower() == title.lower()]
        if not match.empty:
            idx = match.index[0]
            self.inventory_df.loc[idx, 'Quantity'] += quantity
            self.save_data()
            print(f"Updated quantity for '{title}'. New stock: {self.inventory_df.loc[idx, 'Quantity']}")
        else:
            print(f"Error: Book '{title}' not found in inventory.")

    def record_sale(self, title, quantity):
        """Records a sales transaction and updates stock level."""
        if quantity <= 0:
            print("Error: Quantity sold must be greater than 0.")
            return

        match = self.inventory_df[self.inventory_df['Title'].str.lower() == title.lower()]
        if match.empty:
            print(f"Error: Book '{title}' not found.")
            return

        idx = match.index[0]
        available_stock = self.inventory_df.loc[idx, 'Quantity']

        if available_stock < quantity:
            print(f"Error: Insufficient stock. Only {available_stock} items available.")
            return

        
        self.inventory_df.loc[idx, 'Quantity'] -= quantity
        price = self.inventory_df.loc[idx, 'Price']
        total_rev = price * quantity

       
        new_sale = pd.DataFrame([{
            'Date': datetime.now().strftime('%Y-%m-%d'),
            'Title': self.inventory_df.loc[idx, 'Title'],
            'Quantity Sold': quantity,
            'Total Revenue': total_rev
        }])

        self.sales_df = pd.concat([self.sales_df, new_sale], ignore_index=True)
        self.save_data()
        print(f"Sale recorded: {quantity} x '{title}' for a total of {total_rev}.")

    def generate_report(self):
        """Calculates and displays summary metrics using NumPy and Pandas."""
        print("\n" + "="*40)
        print("     BOOKSTORE METRICS SUMMARY REPORT    ")
        print("="*40)

        prices = np.array(self.inventory_df['Price'])
        quantities = np.array(self.inventory_df['Quantity'])
        sales_rev = np.array(self.sales_df['Total Revenue'])
        sales_qty = np.array(self.sales_df['Quantity Sold'])

        total_inventory_val = np.sum(prices * quantities)
        avg_price = np.mean(prices)
        total_revenue = np.sum(sales_rev)
        total_items_sold = np.sum(sales_qty)

        print(f"Total Unique Titles : {len(self.inventory_df)}")
        print(f"Total Stock Volume  : {np.sum(quantities)}")
        print(f"Inventory Value     : {total_inventory_val:.2f}")
        print(f"Average Book Price  : {avg_price:.2f}")
        print(f"Total Sales Revenue : {total_revenue:.2f}")
        print(f"Total Books Sold    : {total_items_sold}")
        print("="*40 + "\n")

#2.

def plot_analytics(store):
    """Generates the required charts using Matplotlib and Seaborn."""
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle('Bookstore Analytics & Sales Dashboard', fontsize=14, fontweight='bold')

    
    merged = store.sales_df.merge(store.inventory_df[['Title', 'Genre']], on='Title', how='left')
    genre_data = merged.groupby('Genre')['Total Revenue'].sum().reset_index()

    
    sns.barplot(data=genre_data, x='Genre', y='Total Revenue', ax=axes[0, 0], palette='Blues_d')
    axes[0, 0].set_title('Total Revenue by Genre')

   
    store.sales_df['Date'] = pd.to_datetime(store.sales_df['Date'])
    monthly = store.sales_df.groupby(store.sales_df['Date'].dt.to_period('M'))['Total Revenue'].sum().reset_index()
    monthly['Date'] = monthly['Date'].astype(str)
    
    sns.lineplot(data=monthly, x='Date', y='Total Revenue', marker='o', ax=axes[0, 1], color='green')
    axes[0, 1].set_title('Monthly Sales Trend')

   
    if not genre_data.empty:
        axes[1, 0].pie(genre_data['Total Revenue'], labels=genre_data['Genre'], autopct='%1.1f%%', startangle=140)
        axes[1, 0].set_title('Revenue Share by Genre')


    combined = store.inventory_df.merge(
        store.sales_df.groupby('Title')['Quantity Sold'].sum().reset_index(),
        on='Title', how='left'
    ).fillna(0)

    corr = combined[['Price', 'Quantity', 'Quantity Sold']].corr()
    sns.heatmap(corr, annot=True, cmap='coolwarm', ax=axes[1, 1])
    axes[1, 1].set_title('Correlation: Price vs Stock vs Sales')

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.show()
# 3. INTERACTIVE MAIN PROGRAM

def main():
    store = Bookstore()

    while True:
        print("\n--- BOOKSTORE MANAGEMENT SYSTEM ---")
        print("1. View Current Inventory")
        print("2. Add New Book")
        print("3. Update Inventory Stock")
        print("4. Record a Sale")
        print("5. Generate Summary Report")
        print("6. Show Analytics Visualizations")
        print("7. Exit")

        choice = input("Select an option (1-7): ").strip()

        if choice == '1':
            print("\n", store.inventory_df.to_string(index=False))
        elif choice == '2':
            title = input("Title: ")
            author = input("Author: ")
            genre = input("Genre: ")
            try:
                price = float(input("Price: "))
                quantity = int(input("Quantity: "))
                store.add_book(title, author, genre, price, quantity)
            except ValueError:
                print("Invalid input for numeric fields.")
        elif choice == '3':
            title = input("Title: ")
            try:
                quantity = int(input("Quantity to Add: "))
                store.update_inventory(title, quantity)
            except ValueError:
                print("Invalid quantity.")
        elif choice == '4':
            title = input("Title: ")
            try:
                quantity = int(input("Quantity Sold: "))
                store.record_sale(title, quantity)
            except ValueError:
                print("Invalid quantity.")
        elif choice == '5':
            store.generate_report()
        elif choice == '6':
            plot_analytics(store)
        elif choice == '7':
            print("Exiting project. Data saved.")
            break
        else:
            print("Invalid selection. Try again.")

if _name_ == "_main_":
    main() 