import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime

# ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ
def init_db():
    conn = sqlite3.connect('fitness_pro_v5.db')
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.execute('''CREATE TABLE IF NOT EXISTS diary 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, exercise TEXT, sets TEXT, weight TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS program_names 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS program_exercises 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, prog_id INTEGER, name TEXT, 
                       sets TEXT, weight TEXT, description TEXT,
                       FOREIGN KEY(prog_id) REFERENCES program_names(id) ON DELETE CASCADE)''')
    conn.commit()
    conn.close()

class FitnessApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Activity Tracker Pro v5.0")
        self.root.geometry("1150x850")
        self.root.configure(bg="#1e1e1e") 
        init_db()

        # Настройка стилей 
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Стили вкладок
        self.style.configure("TNotebook", background="#1e1e1e", borderwidth=0)
        self.style.configure("TNotebook.Tab", background="#333333", foreground="white", padding=[20, 5])
        self.style.map("TNotebook.Tab", background=[("selected", "#3498db")])

        # Стили таблиц 
        self.style.configure("Treeview", background="#2d2d2d", foreground="white", fieldbackground="#2d2d2d", rowheight=30)
        self.style.map("Treeview", background=[('selected', "#4a4a4a")])
        self.style.configure("Treeview.Heading", background="#3d3d3d", foreground="white", borderwidth=0)

        self.tabs = ttk.Notebook(root)
        self.tab_diary = tk.Frame(self.tabs, bg="#1e1e1e")
        self.tab_programs = tk.Frame(self.tabs, bg="#1e1e1e")
        self.tabs.add(self.tab_diary, text=" Дневник ")
        self.tabs.add(self.tab_programs, text=" Конструктор ")
        self.tabs.pack(expand=1, fill="both")

        self.setup_diary_tab()
        self.setup_programs_tab()

    def setup_diary_tab(self):
        tk.Label(self.tab_diary, text="История тренировок", font=("Arial", 18, "bold"), bg="#1e1e1e", fg="#3498db").pack(pady=20)
        
        cols = ("ID", "Date", "Ex", "Sets", "Weight")
        self.tree_diary = ttk.Treeview(self.tab_diary, columns=cols, show='headings')
        self.tree_diary.heading("ID", text="ID"); self.tree_diary.heading("Date", text="Дата")
        self.tree_diary.heading("Ex", text="Упражнение"); self.tree_diary.heading("Sets", text="Подходы")
        self.tree_diary.heading("Weight", text="Кг")
        
        self.tree_diary.column("ID", width=60, anchor="center")
        self.tree_diary.pack(fill="both", expand=True, padx=30, pady=10)

        tk.Button(self.tab_diary, text="Удалить запись", command=self.delete_diary_entry, 
                  bg="#c0392b", fg="white", relief="flat", padx=20, pady=10).pack(pady=20)
        self.load_diary()

    def setup_programs_tab(self):
        main_cont = tk.Frame(self.tab_programs, bg="#1e1e1e")
        main_cont.pack(fill="both", expand=True, padx=30, pady=20)

        # ЛЕВАЯ ПАНЕЛЬ (ВВОД)
        left_p = tk.Frame(main_cont, bg="#1e1e1e")
        left_p.pack(side="left", fill="y", padx=(0, 30))

        # Секция программ
        g1 = tk.LabelFrame(left_p, text=" Создание программы ", bg="#2d2d2d", fg="#3498db", padx=15, pady=15, relief="flat")
        g1.pack(fill="x", pady=(0, 20))
        self.ent_new_prog = tk.Entry(g1, bg="#3d3d3d", fg="white", insertbackground="white", relief="flat")
        self.ent_new_prog.pack(fill="x", pady=10)
        tk.Button(g1, text="Создать папку", command=self.create_program_folder, bg="#34495e", fg="white", relief="flat").pack(fill="x")

        # Секция упражнений
        g2 = tk.LabelFrame(left_p, text=" Добавить упражнение ", bg="#2d2d2d", fg="#3498db", padx=15, pady=15, relief="flat")
        g2.pack(fill="x")

        tk.Label(g2, text="Программа:", bg="#2d2d2d", fg="#bdc3c7").pack(anchor="w")
        self.prog_selector = ttk.Combobox(g2, state="readonly")
        self.prog_selector.pack(fill="x", pady=5)

        tk.Label(g2, text="Название:", bg="#2d2d2d", fg="#bdc3c7").pack(anchor="w")
        self.ent_ex_name = tk.Entry(g2, bg="#3d3d3d", fg="white", relief="flat"); self.ent_ex_name.pack(fill="x", pady=5)

        tk.Label(g2, text="Описание/Техника:", bg="#2d2d2d", fg="#bdc3c7").pack(anchor="w")
        self.txt_ex_desc = tk.Text(g2, height=5, bg="#3d3d3d", fg="white", relief="flat", font=("Arial", 10))
        self.txt_ex_desc.pack(fill="x", pady=5)

        row = tk.Frame(g2, bg="#2d2d2d"); row.pack(pady=10)
        tk.Label(row, text="Подходы:", bg="#2d2d2d", fg="#bdc3c7").grid(row=0, column=0)
        self.ent_ex_sets = tk.Entry(row, width=6, bg="#3d3d3d", fg="white", relief="flat"); self.ent_ex_sets.grid(row=0, column=1, padx=5)
        tk.Label(row, text="Кг:", bg="#2d2d2d", fg="#bdc3c7").grid(row=0, column=2)
        self.ent_ex_weight = tk.Entry(row, width=6, bg="#3d3d3d", fg="white", relief="flat"); self.ent_ex_weight.grid(row=0, column=3, padx=5)

        tk.Button(g2, text="Добавить в план", command=self.add_ex_to_prog, 
                  bg="#2980b9", fg="white", font=("Arial", 10, "bold"), relief="flat", pady=8).pack(fill="x", pady=10)

        # ПРАВАЯ ПАНЕЛЬ (СПИСОК)
        right_p = tk.Frame(main_cont, bg="#1e1e1e")
        right_p.pack(side="right", fill="both", expand=True)
        
        self.tree_prog = ttk.Treeview(right_p, columns=("ID", "Type", "Info"), show='tree headings')
        self.tree_prog.heading("#0", text="План тренировок")
        self.tree_prog.heading("Info", text="Параметры и техника")
        self.tree_prog.column("ID", width=0, stretch=False)
        self.tree_prog.column("Type", width=0, stretch=False)
        self.tree_prog.pack(fill="both", expand=True)

        btn_row = tk.Frame(self.tab_programs, bg="#1e1e1e")
        btn_row.pack(pady=30)
        tk.Button(btn_row, text="ВЫПОЛНИТЬ ПРОГРАММУ", command=self.transfer_to_diary, 
                  bg="#27ae60", fg="white", font=("Arial", 12, "bold"), relief="flat", padx=30, pady=10).pack(side="left", padx=10)
        tk.Button(btn_row, text="Удалить выбранное", command=self.delete_from_programs, 
                  bg="#7f8c8d", fg="white", relief="flat", padx=20, pady=10).pack(side="left")

        self.refresh_selectors(); self.load_programs()

    # ЛОГИКА 
    def load_diary(self):
        for i in self.tree_diary.get_children(): self.tree_diary.delete(i)
        conn = sqlite3.connect('fitness_pro_v5.db')
        cur = conn.cursor()
        cur.execute("SELECT id, date, exercise, sets, weight FROM diary ORDER BY id DESC")
        for r in cur.fetchall(): self.tree_diary.insert("", tk.END, values=r)
        conn.close()

    def load_programs(self):
        for i in self.tree_prog.get_children(): self.tree_prog.delete(i)
        conn = sqlite3.connect('fitness_pro_v5.db')
        cur = conn.cursor()
        cur.execute("SELECT id, name FROM program_names")
        for p in cur.fetchall():
            node = self.tree_prog.insert("", tk.END, text=f"[PROG] {p[1]}", values=(p[0], "folder", "---"), open=True)
            cur.execute("SELECT id, name, sets, weight, description FROM program_exercises WHERE prog_id=?", (p[0],))
            for ex in cur.fetchall():
                desc = f" | Заметка: {ex[4]}" if ex[4] else ""
                info = f"{ex[2]} п. / {ex[3]} кг{desc}"
                self.tree_prog.insert(node, tk.END, text=f"  - {ex[1]}", values=(ex[0], "exercise", info))
        conn.close()

    def add_ex_to_prog(self):
        p_name, ex_name = self.prog_selector.get(), self.ent_ex_name.get().strip()
        ex_desc = self.txt_ex_desc.get("1.0", tk.END).strip()
        if not p_name or not ex_name: return
        conn = sqlite3.connect('fitness_pro_v5.db')
        cur = conn.cursor()
        cur.execute("SELECT id FROM program_names WHERE name=?", (p_name,))
        p_id = cur.fetchone()[0]
        cur.execute("INSERT INTO program_exercises (prog_id, name, sets, weight, description) VALUES (?,?,?,?,?)",
                    (p_id, ex_name, self.ent_ex_sets.get(), self.ent_ex_weight.get(), ex_desc))
        conn.commit(); conn.close()
        self.ent_ex_name.delete(0, tk.END); self.txt_ex_desc.delete("1.0", tk.END); self.load_programs()

    def delete_from_programs(self):
        sel = self.tree_prog.selection()
        if not sel: return
        data = self.tree_prog.item(sel[0])
        i_id, i_type = data['values'][0], data['values'][1]
        conn = sqlite3.connect('fitness_pro_v5.db')
        conn.execute("PRAGMA foreign_keys = ON")
        if i_type == "folder":
            if messagebox.askyesno("Подтверждение", "Удалить всю программу?"):
                conn.execute("DELETE FROM program_names WHERE id=?", (i_id,))
        else:
            conn.execute("DELETE FROM program_exercises WHERE id=?", (i_id,))
        conn.commit(); conn.close(); self.load_programs(); self.refresh_selectors()

    def transfer_to_diary(self):
        sel = self.tree_prog.selection()
        if not sel or self.tree_prog.item(sel[0])['values'][1] != "folder":
            return messagebox.showwarning("Внимание", "Выберите папку программы")
        p_id = self.tree_prog.item(sel[0])['values'][0]
        date_now = datetime.now().strftime("%d.%m.%y %H:%M")
        conn = sqlite3.connect('fitness_pro_v5.db')
        cur = conn.cursor()
        cur.execute("SELECT name, sets, weight FROM program_exercises WHERE prog_id=?", (p_id,))
        for ex in cur.fetchall():
            cur.execute("INSERT INTO diary (date, exercise, sets, weight) VALUES (?,?,?,?)", (date_now, ex[0], ex[1], ex[2]))
        conn.commit(); conn.close(); self.load_diary(); messagebox.showinfo("Готово", "Тренировка сохранена")

    def delete_diary_entry(self):
        sel = self.tree_diary.selection()
        if not sel: return
        conn = sqlite3.connect('fitness_pro_v5.db')
        conn.execute("DELETE FROM diary WHERE id=?", (self.tree_diary.item(sel[0])['values'][0],))
        conn.commit(); conn.close(); self.load_diary()

    def create_program_folder(self):
        n = self.ent_new_prog.get().strip()
        if not n: return
        conn = sqlite3.connect('fitness_pro_v5.db')
        try:
            conn.execute("INSERT INTO program_names (name) VALUES (?)", (n,))
            conn.commit(); self.ent_new_prog.delete(0, tk.END); self.refresh_selectors(); self.load_programs()
        except: messagebox.showerror("Ошибка", "Имя программы уже существует")
        finally: conn.close()

    def refresh_selectors(self):
        conn = sqlite3.connect('fitness_pro_v5.db')
        cur = conn.cursor()
        cur.execute("SELECT name FROM program_names ORDER BY name")
        self.prog_selector['values'] = [r[0] for r in cur.fetchall()]
        conn.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = FitnessApp(root)
    root.mainloop()