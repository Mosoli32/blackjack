import tkinter as tk
from tkinter import ttk

HI_LO = {"2": 1, "3": 1, "4": 1, "5": 1, "6": 1,
         "7": 0, "8": 0, "9": 0,
         "10": -1, "J": -1, "Q": -1, "K": -1, "A": -1}
RANKS = list(HI_LO)

def hand_value(cards):
    raw = sum(11 if c == "A" else 10 if c in "10JQK" else int(c) for c in cards)
    total, aces = raw, cards.count("A")
    while total > 21 and aces:
        total -= 10; aces -= 1
    soft = "A" in cards and total + 10 <= raw
    return total, soft

def strategy(player, dealer, can_double=True, can_split=True):
    if not player or not dealer: return "Enter your hand and the dealer’s upcard."
    up = 10 if dealer in "10JQK" else 11 if dealer == "A" else int(dealer)
    total, soft = hand_value(player)
    pair = len(player) == 2 and player[0] == player[1]
    if len(player) == 2 and total == 21: return "BLACKJACK — stand"
    if pair and can_split:
        p = 11 if player[0] == "A" else 10 if player[0] in "10JQK" else int(player[0])
        if p in (8, 11): return "SPLIT"
        if p == 10: return "STAND"
        if p == 9: return "SPLIT" if up in (2,3,4,5,6,8,9) else "STAND"
        if p == 7: return "SPLIT" if 2 <= up <= 7 else "HIT"
        if p == 6: return "SPLIT" if 2 <= up <= 6 else "HIT"
        if p == 5: return "DOUBLE" if can_double and 2 <= up <= 9 else "HIT"
        if p == 4: return "SPLIT" if up in (5,6) else "HIT"
        if p in (2,3): return "SPLIT" if 2 <= up <= 7 else "HIT"
    if soft:
        if total >= 19: return "STAND"
        if total == 18: return "DOUBLE" if can_double and 3 <= up <= 6 else ("STAND" if 2 <= up <= 8 else "HIT")
        if total == 17: return "DOUBLE" if can_double and 3 <= up <= 6 else "HIT"
        if total in (15,16): return "DOUBLE" if can_double and 4 <= up <= 6 else "HIT"
        if total in (13,14): return "DOUBLE" if can_double and 5 <= up <= 6 else "HIT"
        return "HIT"
    if total >= 17: return "STAND"
    if 13 <= total <= 16: return "STAND" if 2 <= up <= 6 else "HIT"
    if total == 12: return "STAND" if 4 <= up <= 6 else "HIT"
    if total == 11: return "DOUBLE" if can_double else "HIT"
    if total == 10: return "DOUBLE" if can_double and 2 <= up <= 9 else "HIT"
    if total == 9: return "DOUBLE" if can_double and 3 <= up <= 6 else "HIT"
    return "HIT"

class BlackjackApp:
    def __init__(self, root):
        self.root = root; root.title("Blackjack Practice Assistant"); root.geometry("940x650"); root.minsize(820,560)
        self.history=[]; self.player=[]; self.dealer=tk.StringVar(); self.decks=tk.DoubleVar(value=6)
        self.can_double=tk.BooleanVar(value=True); self.can_split=tk.BooleanVar(value=True); self.build(); self.refresh()
    def build(self):
        style=ttk.Style()
        try: style.theme_use("clam")
        except tk.TclError: pass
        style.configure("Title.TLabel",font=("Segoe UI",22,"bold")); style.configure("Stat.TLabel",font=("Segoe UI",27,"bold")); style.configure("Action.TButton",font=("Segoe UI",11,"bold"),padding=8)
        outer=ttk.Frame(self.root,padding=22); outer.pack(fill="both",expand=True)
        header=ttk.Frame(outer); header.pack(fill="x",pady=(0,15)); ttk.Label(header,text="Blackjack Practice Assistant",style="Title.TLabel").pack(side="left"); ttk.Label(header,text="Offline • Hi-Lo count + basic strategy",foreground="#607080").pack(side="right",pady=8)
        stats=ttk.Frame(outer); stats.pack(fill="x",pady=(0,17)); self.running=self.stat(stats,"RUNNING COUNT"); self.seen=self.stat(stats,"CARDS SEEN"); self.true=self.stat(stats,"TRUE COUNT")
        panes=ttk.Frame(outer); panes.pack(fill="both",expand=True)
        counter=ttk.LabelFrame(panes,text="  Count cards  ",padding=14); counter.pack(side="left",fill="both",expand=True,padx=(0,9)); ttk.Label(counter,text="2–6 = +1     7–9 = 0     10–A = −1",foreground="#607080").pack(anchor="w",pady=(0,10))
        grid=ttk.Frame(counter); grid.pack(fill="x")
        for i,r in enumerate(RANKS): ttk.Button(grid,text=r,command=lambda x=r:self.add_count(x),style="Action.TButton").grid(row=i//5,column=i%5,sticky="ew",padx=3,pady=3)
        for c in range(5): grid.columnconfigure(c,weight=1)
        controls=ttk.Frame(counter); controls.pack(fill="x",pady=(15,0)); ttk.Label(controls,text="Decks remaining:").pack(side="left"); ttk.Spinbox(controls,from_=0.25,to=8,increment=0.25,textvariable=self.decks,width=6,command=self.refresh).pack(side="left",padx=7); ttk.Button(controls,text="Undo",command=self.undo).pack(side="right",padx=(6,0)); ttk.Button(controls,text="Reset shoe",command=self.reset).pack(side="right")
        self.recent=ttk.Label(counter,text="No cards recorded yet.",foreground="#607080"); self.recent.pack(anchor="w",pady=(16,0))
        box=ttk.LabelFrame(panes,text="  Basic strategy  ",padding=14); box.pack(side="right",fill="both",expand=True,padx=(9,0)); ttk.Label(box,text="Your hand").pack(anchor="w"); self.hand_display=ttk.Label(box,text="—",font=("Segoe UI",18,"bold")); self.hand_display.pack(anchor="w",pady=(4,6))
        hg=ttk.Frame(box); hg.pack(fill="x")
        for i,r in enumerate(RANKS): ttk.Button(hg,text=r,command=lambda x=r:self.add_player(x)).grid(row=i//5,column=i%5,sticky="ew",padx=2,pady=2)
        for c in range(5): hg.columnconfigure(c,weight=1)
        ttk.Label(box,text="Dealer upcard").pack(anchor="w",pady=(14,0)); dg=ttk.Frame(box); dg.pack(fill="x")
        for i,r in enumerate(RANKS): ttk.Button(dg,text=r,command=lambda x=r:self.set_dealer(x)).grid(row=i//5,column=i%5,sticky="ew",padx=2,pady=2)
        for c in range(5): dg.columnconfigure(c,weight=1)
        self.advice=ttk.Label(box,text="Enter your hand and the dealer’s upcard.",font=("Segoe UI",15,"bold"),wraplength=330,justify="center"); self.advice.pack(fill="x",pady=20); ttk.Button(box,text="Clear strategy hand",command=self.clear).pack(); ttk.Checkbutton(box,text="Double allowed",variable=self.can_double,command=self.refresh).pack(anchor="w",pady=(16,0)); ttk.Checkbutton(box,text="Split allowed",variable=self.can_split,command=self.refresh).pack(anchor="w")
        ttk.Label(outer,text="Practice tool only. This version assumes six decks and dealer stands on soft 17.",foreground="#718096").pack(anchor="w",pady=(16,0))
    def stat(self,p,title):
        box=ttk.Frame(p); box.pack(side="left",fill="x",expand=True,padx=4); ttk.Label(box,text=title,foreground="#607080").pack(anchor="w"); l=ttk.Label(box,text="0",style="Stat.TLabel"); l.pack(anchor="w"); return l
    def add_count(self,r): self.history.append(r); self.refresh()
    def undo(self):
        if self.history: self.history.pop(); self.refresh()
    def reset(self): self.history.clear(); self.refresh()
    def add_player(self,r):
        if len(self.player)<5: self.player.append(r); self.refresh()
    def set_dealer(self,r): self.dealer.set(r); self.refresh()
    def clear(self): self.player.clear(); self.dealer.set(""); self.refresh()
    def refresh(self):
        running=sum(HI_LO[c] for c in self.history); seen=len(self.history); remaining=max(self.decks.get()-seen/52,.25); true=running/remaining
        self.running.config(text=str(running),foreground="#b52d36" if running<0 else "#18844a"); self.seen.config(text=str(seen)); self.true.config(text=f"{true:.1f}",foreground="#b52d36" if true<0 else "#18844a"); self.recent.config(text="Recent: "+"  ".join(self.history[-18:]) if self.history else "No cards recorded yet."); self.hand_display.config(text="  ".join(self.player) if self.player else "—"); self.advice.config(text=strategy(self.player,self.dealer.get(),self.can_double.get(),self.can_split.get()))

if __name__ == "__main__":
    root=tk.Tk(); BlackjackApp(root); root.mainloop()
