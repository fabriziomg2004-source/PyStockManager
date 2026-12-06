import sqlite3
from contextlib import contextmanager

class Store:
    def __init__(self, path='stock.db'):
        self.path = path
        with self.connect() as c:
            c.executescript('''CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, stock INTEGER NOT NULL DEFAULT 0 CHECK(stock>=0), cost INTEGER NOT NULL DEFAULT 0 CHECK(cost>=0));
            CREATE TABLE IF NOT EXISTS movements(id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL REFERENCES products(id), kind TEXT NOT NULL, qty INTEGER NOT NULL, amount INTEGER NOT NULL, cost INTEGER NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS expenses(id INTEGER PRIMARY KEY, description TEXT NOT NULL, amount INTEGER NOT NULL CHECK(amount>0), created TEXT DEFAULT CURRENT_TIMESTAMP);''')
    @contextmanager
    def connect(self):
        c=sqlite3.connect(self.path)
        c.execute('PRAGMA foreign_keys=ON')
        try:
            with c: yield c
        finally: c.close()
    def add(self,name):
        if not name.strip(): raise ValueError('Name is required')
        with self.connect() as c: c.execute('INSERT INTO products(name) VALUES(?)',(name.strip(),))
    def products(self):
        with self.connect() as c: return c.execute('SELECT id,name,stock,cost FROM products ORDER BY name').fetchall()
    def move(self, pid, kind, qty, unit, freight=0):
        if kind not in ('purchase','sale') or qty<=0 or unit<0 or freight<0 or (kind=='sale' and freight): raise ValueError('Invalid movement')
        with self.connect() as c:
            c.execute('BEGIN IMMEDIATE')
            row=c.execute('SELECT stock,cost FROM products WHERE id=?',(pid,)).fetchone()
            if not row: raise ValueError('Unknown product')
            stock,cost=row
            if kind=='purchase':
                total=qty*unit+freight
                newcost=(stock*cost+total+(stock+qty)//2)//(stock+qty)
                c.execute('UPDATE products SET stock=?,cost=? WHERE id=?',(stock+qty,newcost,pid))
                recorded_cost=total
            else:
                if qty>stock: raise ValueError('Insufficient stock')
                total=qty*unit; recorded_cost=qty*cost
                c.execute('UPDATE products SET stock=? WHERE id=?',(stock-qty,pid))
            c.execute('INSERT INTO movements(product_id,kind,qty,amount,cost) VALUES(?,?,?,?,?)',(pid,kind,qty,total,recorded_cost))
    def expense(self,description,amount):
        if not description.strip() or amount<=0: raise ValueError('Invalid expense')
        with self.connect() as c: c.execute('INSERT INTO expenses(description,amount) VALUES(?,?)',(description.strip(),amount))
    def summary(self):
        with self.connect() as c:
            sales,cost=c.execute("SELECT COALESCE(SUM(amount),0),COALESCE(SUM(cost),0) FROM movements WHERE kind='sale'").fetchone()
            purchases=c.execute("SELECT COALESCE(SUM(amount),0) FROM movements WHERE kind='purchase'").fetchone()[0]
            expenses=c.execute('SELECT COALESCE(SUM(amount),0) FROM expenses').fetchone()[0]
            return dict(sales=sales,purchases=purchases,expenses=expenses,gross_profit=sales-cost,net_profit=sales-cost-expenses,cash_flow=sales-purchases-expenses)
    def history(self):
        with self.connect() as c: return c.execute('SELECT m.created,p.name,m.kind,m.qty,m.amount FROM movements m JOIN products p ON p.id=m.product_id ORDER BY m.id DESC').fetchall()
