import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
from pathlib import Path
from storage import Store

class App:
    def __init__(self, root):
        self.root=root; self.store=Store(str(Path.home()/'.pystockmanager.db'))
        root.title('PyStockManager'); root.geometry('820x520')
        ttk.Label(root,text='PyStockManager | Inventory & sales',font=('Arial',20)).pack(pady=15)
        bar=ttk.Frame(root); bar.pack(pady=5)
        for label,fn in [('New product',self.add),('Purchase',lambda:self.move('purchase')),('Sale',lambda:self.move('sale')),('Expense',self.expense),('History',self.history)]:
            ttk.Button(bar,text=label,command=lambda f=fn:self.run(f)).pack(side='left',padx=4)
        self.tree=ttk.Treeview(root,columns=('id','name','stock','cost'),show='headings',selectmode='browse')
        for key,label,width in [('id','ID',60),('name','Product',280),('stock','Stock',100),('cost','Avg. unit cost',160)]:
            self.tree.heading(key,text=label); self.tree.column(key,width=width)
        self.tree.pack(fill='both',expand=True,padx=20,pady=10)
        self.stats=ttk.Label(root,justify='left'); self.stats.pack(pady=10)
        self.refresh()
    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for p in self.store.products(): self.tree.insert('', 'end', values=p)
        s=self.store.summary(); self.stats.config(text=' | '.join(f'{k.replace("_"," ").title()}: {v:,}' for k,v in s.items()),wraplength=780)
    def run(self,fn):
        try: fn(); self.refresh()
        except Exception as e: messagebox.showerror('Error',str(e),parent=self.root)
    def add(self):
        name=simpledialog.askstring('New product','Product name:',parent=self.root)
        if name is not None:self.store.add(name)
    def move(self,kind):
        sel=self.tree.selection()
        if not sel: raise ValueError('Select a product first')
        pid=int(self.tree.item(sel[0],'values')[0]); qty=simpledialog.askinteger(kind,'Quantity:',minvalue=1,parent=self.root)
        if qty is None:return
        unit=simpledialog.askinteger(kind,'Unit price (whole currency units):',minvalue=0,parent=self.root)
        if unit is None:return
        freight=0
        if kind=='purchase':
            freight=simpledialog.askinteger(kind,'Total shipping / import costs:',minvalue=0,initialvalue=0,parent=self.root)
            if freight is None:return
        self.store.move(pid,kind,qty,unit,freight)
    def expense(self):
        name=simpledialog.askstring('Expense','Description:',parent=self.root)
        if name is None:return
        amount=simpledialog.askinteger('Expense','Amount:',minvalue=1,parent=self.root)
        if amount is not None:self.store.expense(name,amount)
    def history(self):
        win=tk.Toplevel(self.root); win.title('Movement history'); win.geometry('750x350')
        cols=('Date (UTC)','Product','Type','Quantity','Amount'); t=ttk.Treeview(win,columns=cols,show='headings')
        for x in cols:t.heading(x,text=x);t.column(x,width=140)
        for row in self.store.history():t.insert('','end',values=row)
        t.pack(fill='both',expand=True)

if __name__=='__main__':
    root=tk.Tk(); App(root); root.mainloop()
