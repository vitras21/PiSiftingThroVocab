import re, csv, os, subprocess, platform, tkinter as tk
from tkinter import messagebox, scrolledtext

def ensure_native_mac_dict():
    binary_path = "./mac_dict_bin"
    if os.path.exists(binary_path):
        return binary_path
    
    swift_code = (
        "import Foundation\n"
        "let args = CommandLine.arguments\n"
        "if args.count > 1 {\n"
        "    let word = args[1]\n"
        "    if let def = DCSCopyTextDefinition(nil, word as CFString, CFRangeMake(0, word.count)) {\n"
        "        print(def.takeRetainedValue() as String)\n"
        "    }\n"
        "}"
    )
    try:
        res = subprocess.run(
            ["swiftc", "-", "-o", binary_path], 
            input=swift_code,
            capture_output=True, 
            text=True
        )
        if res.returncode == 0 and os.path.exists(binary_path):
            return binary_path
    except:
        pass
    return None

def get_macos_def(word):
    try:
        binary_path = ensure_native_mac_dict()
        if not binary_path:
            return "Error: Could not compile macOS dictionary helper module."
            
        proc = subprocess.run([binary_path, word], capture_output=True, text=True, timeout=2.0)
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
    except Exception as e:
        return f"Native Subprocess Error: {str(e)}"
    return "Definition not found in macOS dictionary database."

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Anki Vocab Engine")
        self.root.geometry("600x450")
        self.words, self.idx = [], 0
        self.stats = [0, 0, 0]
        self.history = []
        self.show_answer_mode = False
        
        if platform.system() == "Darwin":
            ensure_native_mac_dict()
            
        self.init_start()

    def init_start(self):
        self.clear()
        self.root.unbind('<Key>')
        tk.Label(self.root, text="Vocabulary Flashcards", font=("Arial", 16, "bold")).pack(pady=15)
        tk.Label(self.root, text="Paste text below:", font=("Arial", 11)).pack(anchor=tk.W, padx=25)
        self.txt = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, height=12, font=("Arial", 11))
        self.txt.pack(padx=25, pady=5, fill=tk.BOTH, expand=True)
        tk.Button(self.root, text="Import Text & Start", font=("Arial", 12), command=self.parse).pack(pady=15)

    def parse(self):
        raw = self.txt.get("1.0", tk.END).strip().lower()
        if not raw: return
        done = {}
        if os.path.exists("vocab.csv"):
            try:
                with open("vocab.csv", "r", encoding="utf-8") as f:
                    for r in csv.reader(f): 
                        if r: done[r[0].lower()] = True
            except: pass
        else:
            with open("vocab.csv", "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(["Word", "Status", "Definition"])

        ignores = {'the','and','of','to','in','a','is','it','that','was','for','on','are','as','with','his','they','i','at','be','this','have','from','or','one','had','by','but','not','what','all'}
        
        all_found_words = dict.fromkeys(re.findall(r'\b[a-zA-Z\-]+\b', raw))
        
        print("\n=== ENGINE PARSING LOG ===")
        print(f"Total history entries in vocab.csv: {len(done)}")
        
        self.words = []
        for w in all_found_words:
            if len(w) <= 1:
                continue
            if w in ignores:
                continue
            if w in done:
                print(f" -> SKIPPED (Already in vocab.csv): {w}")
                continue
            
            print(f" -> QUEUED FOR QUIZ: {w}")
            self.words.append(w)
            
        print(f"Final Count Added to Active Queue: {len(self.words)}")
        print("==========================\n")

        if not self.words: 
            messagebox.showinfo("Notice", "No new unique words found.")
            return
        self.idx = 0
        self.stats = [0, 0, 0]
        self.history = []
        self.init_quiz()

    def init_quiz(self):
        self.clear()
        self.lbl_cnt = tk.Label(self.root, text="", font=("Arial", 10), fg="#666")
        self.lbl_cnt.pack(pady=10)
        self.lbl_wrd = tk.Label(self.root, text="", font=("Arial", 28, "bold"))
        self.lbl_wrd.pack(pady=20)
        self.lbl_def_title = tk.Label(self.root, text="Definition:", font=("Arial", 11, "bold"))
        self.txt_def = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, height=5, font=("Arial", 11))
        self.frame_btn = tk.Frame(self.root)
        self.frame_btn.pack(side=tk.BOTTOM, pady=25)
        self.root.bind('<Key>', lambda e: self.press(e.char.lower()))
        self.show_card()

    def show_card(self):
        self.show_answer_mode = False
        if self.idx >= len(self.words): self.report(); return
        self.lbl_cnt.config(text=f"Card {self.idx + 1} of {len(self.words)}")
        self.lbl_wrd.config(text=self.words[self.idx].upper())
        self.lbl_def_title.pack_forget()
        self.txt_def.pack_forget()
        for w in self.frame_btn.winfo_children(): w.destroy()
        tk.Button(self.frame_btn, text="Skip [F]", width=12, font=("Arial", 11), command=self.mark_skip).pack(side=tk.LEFT, padx=5)
        tk.Button(self.frame_btn, text="Add [J]", width=12, font=("Arial", 11), command=self.mark_add).pack(side=tk.LEFT, padx=5)
        tk.Button(self.frame_btn, text="Back [Z]", width=12, font=("Arial", 11), command=self.go_back).pack(side=tk.LEFT, padx=5)
        tk.Button(self.frame_btn, text="Quit [Q]", width=8, font=("Arial", 11), command=self.report).pack(side=tk.LEFT, padx=5)

    def press(self, k):
        if self.show_answer_mode:
            if k in [' ', 'f', 'j']: self.show_card()
            elif k == 'z': self.go_back()
            return
        if k == 'f': self.mark_skip()
        elif k == 'j': self.mark_add()
        elif k == 'z': self.go_back()
        elif k == 'q': self.report()

    def log(self, s, d):
        with open("vocab.csv", "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([self.words[self.idx], s, d])

    def pop_last_log(self):
        if not os.path.exists("vocab.csv"): return
        try:
            with open("vocab.csv", "r", encoding="utf-8") as f:
                rows = list(csv.reader(f))
            if len(rows) > 1:
                rows.pop()
                with open("vocab.csv", "w", newline="", encoding="utf-8") as f:
                    csv.writer(f).writerows(rows)
        except: pass

    def mark_skip(self):
        self.history.append("skip")
        self.stats[0] += 1
        self.idx += 1
        self.show_card()

    def mark_add(self):
        self.show_answer_mode = True
        self.history.append("add")
        self.stats[1] += 1
        d = get_macos_def(self.words[self.idx])
        self.lbl_def_title.pack(pady=(10, 0))
        self.txt_def.pack(padx=40, pady=5, fill=tk.X)
        self.txt_def.config(state=tk.NORMAL)
        self.txt_def.delete("1.0", tk.END)
        self.txt_def.insert(tk.END, d)
        self.txt_def.config(state=tk.DISABLED)
        self.log("Needs Study", d)
        self.idx += 1
        for w in self.frame_btn.winfo_children(): w.destroy()
        tk.Button(self.frame_btn, text="Continue [Spacebar]", width=18, font=("Arial", 11), command=self.show_card).pack(side=tk.LEFT, padx=5)
        tk.Button(self.frame_btn, text="Back [Z]", width=12, font=("Arial", 11), command=self.go_back).pack(side=tk.LEFT, padx=5)

    def go_back(self):
        if not self.history: return
        action = self.history.pop()
        self.idx -= 1
        if action == "skip":
            self.stats[0] -= 1
        elif action == "add":
            self.stats[1] -= 1
            self.pop_last_log()
        self.show_card()

    def report(self):
        self.clear()
        self.root.unbind('<Key>')
        tk.Label(self.root, text="Session Finished", font=("Arial", 16, "bold")).pack(pady=20)
        tk.Label(self.root, text=f"Skipped / Not Added (F): {self.stats[0]}", font=("Arial", 12)).pack(pady=4)
        tk.Label(self.root, text=f"Added to Study List (J): {self.stats[1]}", font=("Arial", 12)).pack(pady=4)
        tk.Label(self.root, text="Target list successfully updated in 'vocab.csv'", font=("Arial", 10, "italic"), fg="#555").pack(pady=20)
        tk.Button(self.root, text="Main Menu", font=("Arial", 11), command=self.init_start).pack(pady=10)

    def clear(self):
        for w in self.root.winfo_children(): w.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()

