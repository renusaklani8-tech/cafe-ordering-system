import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sqlite3

class MenuItem:
    def __init__(self, name, price):
        self.name = name
        self.price = price

class OrderItem:
    def __init__(self, menu_item, quantity=1):
        self.menu_item = menu_item
        self.quantity = quantity

    def total_price(self):
        return self.menu_item.price * self.quantity

class Order:
    def __init__(self, table_number):
        self.table_number = table_number
        self.items = []

    def add_item(self, item):
        for order_item in self.items:
            if order_item.menu_item.name == item.name:
                order_item.quantity += 1
                return
        self.items.append(OrderItem(item))

    def calculate_total(self):
        return sum(item.total_price() for item in self.items)

    def __str__(self):
        s = f"Table: {self.table_number}\nTime: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\nItems:\n"
        for item in self.items:
            s += f"{item.menu_item.name} x{item.quantity} = Rs{item.total_price():.2f}\n"
        s += f"\nTotal: Rs{self.calculate_total():.2f}"
        return s

class CafeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Cafe Ordering System")
        self.root.geometry("1050x650")
        self.root.configure(bg="white")

        self.tables = self.load_tables_from_db()
        self.current_order = None
        self.orders = {}

        self.menu = {
            "Coffee": [MenuItem("Coffee", 200), MenuItem("Espresso", 250), MenuItem("Latte", 400), MenuItem("Cappuccino", 450)],
            "Tea": [MenuItem("Tea", 100), MenuItem("Herbal Tea", 150), MenuItem("Iced Tea", 300)],
            "Food": [MenuItem("Sandwich", 165), MenuItem("Pasta", 145), MenuItem("Salad", 140)],
            "Pastries": [MenuItem("Cake", 200), MenuItem("Croissant", 50), MenuItem("Muffin", 210)],
        }

        self.create_ui()

    def create_ui(self):
        top_frame = tk.Frame(self.root, bg="white")
        top_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(top_frame, text="Select Table:", bg="white").pack(side=tk.LEFT)
        self.table_var = tk.StringVar()
        self.table_dropdown = ttk.Combobox(top_frame, textvariable=self.table_var, state="readonly")
        self.refresh_table_dropdown()
        self.table_dropdown.pack(side=tk.LEFT, padx=10)
        self.table_dropdown.bind("<<ComboboxSelected>>", self.start_order)

        main_frame = tk.Frame(self.root, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left_frame = tk.Frame(main_frame, bg="white", width=300)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(left_frame, text="Menu", font=("Arial", 14, "bold"), bg="white").pack(pady=5)
        self.menu_tabs = ttk.Notebook(left_frame)
        self.menu_tabs.pack(fill=tk.BOTH, expand=True)

        for category, items in self.menu.items():
            tab = tk.Frame(self.menu_tabs, bg="white")
            self.menu_tabs.add(tab, text=category)
            for item in items:
                btn = tk.Button(tab, text=f"{item.name} - Rs{item.price:.2f}",
                                command=lambda i=item: self.add_item_to_order(i),
                                bg="#4CAF50", fg="white")
                btn.pack(fill=tk.X, padx=10, pady=3)

        middle_frame = tk.Frame(main_frame, bg="white", width=400)
        middle_frame.pack(side=tk.LEFT, fill=tk.BOTH)

        tk.Label(middle_frame, text="Order Summary", font=("Arial", 12, "bold"), bg="white").pack(pady=5)
        self.order_text = tk.Text(middle_frame, height=15, width=50, bg="white")
        self.order_text.pack(padx=10, pady=5)
        self.order_text.config(state=tk.DISABLED)

        btn_frame = tk.Frame(middle_frame, bg="white")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Confirm Order", command=self.confirm_order, bg="#2196F3", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Clear Order", command=self.clear_order, bg="#f44336", fg="white").pack(side=tk.LEFT, padx=5)

        right_frame = tk.Frame(main_frame, bg="white", width=200)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)

        tk.Label(right_frame, text="Tables", font=("Arial", 12, "bold"), bg="white").pack(pady=5)

        self.table_status_widgets = {}

        for table_name in self.tables:
            frame = tk.Frame(right_frame, bg="white")
            frame.pack(fill=tk.X, pady=2)

            label = tk.Label(frame, text=table_name, width=10, anchor="w", bg="white")
            label.pack(side=tk.LEFT)

            status_label = tk.Label(frame, text=self.tables[table_name].capitalize(),
                                    bg="lightgreen" if self.tables[table_name] == "vacant" else "red", width=8)
            status_label.pack(side=tk.LEFT, padx=5)

            btn = tk.Button(frame, text="Vacant", command=lambda t=table_name: self.set_table_vacant(t),
                            bg="gray", fg="white")
            btn.pack(side=tk.RIGHT, padx=5)

            self.table_status_widgets[table_name] = status_label

    def load_tables_from_db(self):
        conn = sqlite3.connect('cafekitchen.db')
        c = conn.cursor()
        c.execute("SELECT table_number, status FROM tables")
        rows = c.fetchall()
        conn.close()
        return {row[0]: row[1] for row in rows}

    def refresh_table_dropdown(self):
        vacant_tables = [t for t, status in self.tables.items() if status == "vacant"]
        self.table_dropdown['values'] = vacant_tables
        self.table_var.set('')

    def start_order(self, event=None):
        table = self.table_var.get()
        if self.tables[table] == "occupied":
            messagebox.showwarning("Table Occupied", "This table is already occupied.")
            return
        self.current_order = Order(table)
        self.update_order_display()

    def add_item_to_order(self, menu_item):
        if not self.current_order:
            messagebox.showwarning("No Table", "Please select a table first.")
            return
        self.current_order.add_item(menu_item)
        self.update_order_display()

    def update_order_display(self):
        self.order_text.config(state=tk.NORMAL)
        self.order_text.delete(1.0, tk.END)
        if self.current_order:
            self.order_text.insert(tk.END, str(self.current_order))
        else:
            self.order_text.insert(tk.END, "No items in order.")
        self.order_text.config(state=tk.DISABLED)

    def clear_order(self):
        if self.current_order:
            self.current_order.items.clear()
            self.update_order_display()

    def confirm_order(self):
        if not self.current_order or not self.current_order.items:
            messagebox.showwarning("No Order", "Please select a table and add items.")
            return

        table = self.current_order.table_number
        self.tables[table] = "occupied"
        self.orders[table] = self.current_order

        # Update the table status in the UI
        self.table_status_widgets[table].config(text="Occupied", bg="red")

        # Insert the order into the database
        conn = sqlite3.connect('cafekitchen.db')
        c = conn.cursor()
        c.execute("INSERT INTO orders (table_number, total_price, status) VALUES (?, ?, ?)",
                  (table, self.current_order.calculate_total(), "placed"))
        order_id = c.lastrowid

        for idx, item in enumerate(self.current_order.items, start=1):
            c.execute("INSERT INTO order_items (order_id, item_name, quantity, price) VALUES (?, ?, ?, ?)",
                      (order_id, item.menu_item.name, item.quantity, item.menu_item.price))

        conn.commit()
        conn.close()

    def set_table_vacant(self, table):
        self.tables[table] = "vacant"
        self.table_status_widgets[table].config(text="Vacant", bg="lightgreen")
        conn = sqlite3.connect('cafekitchen.db')
        c = conn.cursor()
        c.execute("UPDATE tables SET status = ? WHERE table_number = ?", ("vacant", table))
        conn.commit()
        conn.close()


if __name__ == "__main__":
    root = tk.Tk()
    app = CafeApp(root)
    root.mainloop()
