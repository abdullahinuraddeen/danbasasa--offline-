import os, sqlite3
from datetime import datetime, date
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.properties import StringProperty

DEFAULT_PRODUCTS = [
    ("Kowa",13000,15500,15), ("Kaikai",4000,5000,10),
    ("Bultu",3200,4000,20), ("Dissa alkama",17500,19000,10),
    ("Ice",650,1000,100), ("Hakki karami",2500,3000,20),
    ("Babba hakki",4000,5000,10), ("Cement",11800,12000,20)
]

KV = """
ScreenManager:
    MenuScreen:
    ProductsScreen:
    TransactionScreen:
    StockScreen:
    RecordsScreen:

<MenuScreen>:
    name: "menu"
    BoxLayout:
        orientation: "vertical"
        padding: 12
        spacing: 8
        Label:
            text: "[b]DANBASASA GLOBAL ENTERPRISES (DGE)[/b]\\\\nOffline Shop Manager"
            markup: True
            font_size: "20sp"
            size_hint_y: None
            height: "80dp"
        Button:
            text: "Products"
            on_release: app.root.current = "products"
        Button:
            text: "Buy Stock"
            on_release: app.root.get_screen("transaction").mode = "BUY"; app.root.current = "transaction"
        Button:
            text: "Sell Stock"
            on_release: app.root.get_screen("transaction").mode = "SELL"; app.root.current = "transaction"
        Button:
            text: "Stock Balance"
            on_release: app.root.current = "stock"
        Button:
            text: "Manage Records"
            on_release: app.root.current = "records"
        Label:
            text: app.dashboard_text
            size_hint_y: None
            height: "90dp"

<ProductsScreen>:
    name: "products"
    BoxLayout:
        orientation: "vertical"
        padding: 10
        spacing: 6
        Label:
            text: "PRODUCTS"
            size_hint_y: None
            height: "40dp"
        TextInput:
            id: pname
            hint_text: "Product name"
            multiline: False
            size_hint_y: None
            height: "44dp"
        TextInput:
            id: buyprice
            hint_text: "Buying price (Naira)"
            input_filter: "int"
            multiline: False
            size_hint_y: None
            height: "44dp"
        TextInput:
            id: sellprice
            hint_text: "Selling price (Naira)"
            input_filter: "int"
            multiline: False
            size_hint_y: None
            height: "44dp"
        TextInput:
            id: opening
            hint_text: "Opening stock quantity"
            input_filter: "int"
            multiline: False
            size_hint_y: None
            height: "44dp"
        Button:
            text: "Add Product"
            size_hint_y: None
            height: "46dp"
            on_release: root.add_product()
        ScrollView:
            Label:
                text: root.list_text
                size_hint_y: None
                height: self.texture_size[1] + 20
                text_size: self.width, None
        Button:
            text: "Back"
            size_hint_y: None
            height: "44dp"
            on_release: app.root.current = "menu"

<TransactionScreen>:
    name: "transaction"
    mode: "BUY"
    BoxLayout:
        orientation: "vertical"
        padding: 10
        spacing: 7
        Label:
            text: "BUY STOCK" if root.mode == "BUY" else "SELL STOCK"
            size_hint_y: None
            height: "40dp"
        Spinner:
            id: product
            text: "Select product"
            values: app.product_names
            size_hint_y: None
            height: "48dp"
        TextInput:
            id: qty
            hint_text: "Quantity"
            input_filter: "int"
            multiline: False
            size_hint_y: None
            height: "44dp"
        TextInput:
            id: unitprice
            hint_text: "Unit price (leave blank for saved price)"
            input_filter: "int"
            multiline: False
            size_hint_y: None
            height: "44dp"
        Button:
            text: "Save Transaction"
            size_hint_y: None
            height: "48dp"
            on_release: root.save_transaction()
        Label:
            id: message
            text: ""
        Button:
            text: "Back"
            size_hint_y: None
            height: "44dp"
            on_release: app.root.current = "menu"

<StockScreen>:
    name: "stock"
    BoxLayout:
        orientation: "vertical"
        padding: 10
        spacing: 6
        Label:
            text: "STOCK BALANCE"
            size_hint_y: None
            height: "40dp"
        ScrollView:
            Label:
                text: root.list_text
                size_hint_y: None
                height: self.texture_size[1] + 20
                text_size: self.width, None
        Button:
            text: "Refresh"
            size_hint_y: None
            height: "44dp"
            on_release: root.refresh()
        Button:
            text: "Back"
            size_hint_y: None
            height: "44dp"
            on_release: app.root.current = "menu"

<RecordsScreen>:
    name: "records"
    BoxLayout:
        orientation: "vertical"
        padding: 10
        spacing: 6
        Label:
            text: "RECENT RECORDS"
            size_hint_y: None
            height: "40dp"
        ScrollView:
            Label:
                text: root.list_text
                size_hint_y: None
                height: self.texture_size[1] + 20
                text_size: self.width, None
        Button:
            text: "Refresh"
            size_hint_y: None
            height: "44dp"
            on_release: root.refresh()
        Button:
            text: "Back"
            size_hint_y: None
            height: "44dp"
            on_release: app.root.current = "menu"
"""

class MenuScreen(Screen):
    pass

class ProductsScreen(Screen):
    list_text = StringProperty("")
    def on_pre_enter(self): self.refresh()
    def refresh(self):
        rows = App.get_running_app().db.execute("SELECT name,buy_price,sell_price FROM products WHERE active=1 ORDER BY name").fetchall()
        self.list_text = "\\\\n".join(f"{n} | Buy ₦{b:,} | Sell ₦{s:,}" for n,b,s in rows)
    def add_product(self):
        try:
            n = self.ids.pname.text.strip()
            b, s, q = int(self.ids.buyprice.text), int(self.ids.sellprice.text), int(self.ids.opening.text or "0")
            if not n or min(b,s,q) < 0: raise ValueError()
            app = App.get_running_app()
            cur = app.db.execute("INSERT INTO products(name,buy_price,sell_price,active) VALUES(?,?,?,1)", (n,b,s))
            if q:
                app.db.execute("INSERT INTO transactions(product_id,kind,quantity,unit_price,total,created_at) VALUES(?,?,?,?,?,?)",
                               (cur.lastrowid,"OPENING",q,b,q*b,datetime.now().isoformat(timespec="seconds")))
            app.db.commit()
            for key in ("pname","buyprice","sellprice","opening"): self.ids[key].text = ""
            self.refresh(); app.refresh_names()
        except Exception:
            self.list_text = "Enter a new product name and valid numbers."

class TransactionScreen(Screen):
    mode = StringProperty("BUY")
    def save_transaction(self):
        try:
            app = App.get_running_app()
            name, qty_text = self.ids.product.text, self.ids.qty.text
            qty = int(qty_text)
            if name == "Select product" or qty <= 0: raise ValueError()
            pid,buy,sell = app.db.execute("SELECT id,buy_price,sell_price FROM products WHERE name=? AND active=1",(name,)).fetchone()
            price = int(self.ids.unitprice.text) if self.ids.unitprice.text.strip() else (buy if self.mode=="BUY" else sell)
            if price < 0: raise ValueError()
            if self.mode == "SELL" and qty > app.stock_balance(pid):
                self.ids.message.text = f"Insufficient stock. Available: {app.stock_balance(pid)}"
                return
            total = qty*price
            app.db.execute("INSERT INTO transactions(product_id,kind,quantity,unit_price,total,created_at) VALUES(?,?,?,?,?,?)",
                           (pid,self.mode,qty,price,total,datetime.now().isoformat(timespec="seconds")))
            app.db.commit()
            self.ids.message.text = f"Saved successfully. Total ₦{total:,}"
            self.ids.qty.text = self.ids.unitprice.text = ""
            app.update_dashboard()
        except Exception:
            self.ids.message.text = "Choose a product and enter a valid quantity."

class StockScreen(Screen):
    list_text = StringProperty("")
    def on_pre_enter(self): self.refresh()
    def refresh(self):
        app=App.get_running_app()
        rows=app.db.execute("SELECT id,name FROM products WHERE active=1 ORDER BY name").fetchall()
        self.list_text="\\\\n".join(f"{n}: {app.stock_balance(pid)}" for pid,n in rows)

class RecordsScreen(Screen):
    list_text = StringProperty("")
    def on_pre_enter(self): self.refresh()
    def refresh(self):
        rows=App.get_running_app().db.execute("""SELECT p.name,t.kind,t.quantity,t.total,t.created_at
            FROM transactions t JOIN products p ON p.id=t.product_id ORDER BY t.id DESC LIMIT 100""").fetchall()
        self.list_text="\\\\n".join(f"{d} | {k} | {n} | Qty {q} | ₦{total:,}" for n,k,q,total,d in rows)

class DanbasasaApp(App):
    dashboard_text = StringProperty("")
    @property
    def product_names(self):
        return [r[0] for r in self.db.execute("SELECT name FROM products WHERE active=1 ORDER BY name").fetchall()]
    def build(self):
        self.db=sqlite3.connect(os.path.join(self.user_data_dir,"danbasasa_dge.db"))
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT UNIQUE NOT NULL,
            buy_price INTEGER NOT NULL,sell_price INTEGER NOT NULL,active INTEGER NOT NULL DEFAULT 1);
        CREATE TABLE IF NOT EXISTS transactions(id INTEGER PRIMARY KEY AUTOINCREMENT,product_id INTEGER NOT NULL,
            kind TEXT NOT NULL,quantity INTEGER NOT NULL,unit_price INTEGER NOT NULL,total INTEGER NOT NULL,
            created_at TEXT NOT NULL,FOREIGN KEY(product_id) REFERENCES products(id));
        """)
        if self.db.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
            for n,b,s,q in DEFAULT_PRODUCTS:
                cur=self.db.execute("INSERT INTO products(name,buy_price,sell_price) VALUES(?,?,?)",(n,b,s))
                self.db.execute("INSERT INTO transactions(product_id,kind,quantity,unit_price,total,created_at) VALUES(?,?,?,?,?,?)",
                    (cur.lastrowid,"OPENING",q,b,q*b,datetime.now().isoformat(timespec="seconds")))
            self.db.commit()
        root=Builder.load_string(KV)
        self.update_dashboard()
        return root
    def refresh_names(self):
        if self.root:
            self.root.get_screen("transaction").ids.product.values=self.product_names
        self.update_dashboard()
    def stock_balance(self,pid):
        v=self.db.execute("""SELECT COALESCE(SUM(CASE WHEN kind IN ('OPENING','BUY') THEN quantity ELSE -quantity END),0)
            FROM transactions WHERE product_id=?""",(pid,)).fetchone()[0]
        return int(v)
    def update_dashboard(self):
        today=date.today().isoformat()
        buy=self.db.execute("SELECT COALESCE(SUM(total),0) FROM transactions WHERE kind='BUY' AND substr(created_at,1,10)=?",(today,)).fetchone()[0]
        sell=self.db.execute("SELECT COALESCE(SUM(total),0) FROM transactions WHERE kind='SELL' AND substr(created_at,1,10)=?",(today,)).fetchone()[0]
        self.dashboard_text=f"Today's purchases: ₦{buy:,}\\\\nToday's sales: ₦{sell:,}\\\\nSaved locally on this phone."
    def on_stop(self):
        if hasattr(self,"db"): self.db.close()

if __name__ == "__main__":
    DanbasasaApp().run()
