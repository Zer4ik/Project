import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

# Класс для работы с базой данных

class Database:
    def __init__(self):
        # Создаем подключение к базе (если файла нет, он создастся сам)
        self.conn = sqlite3.connect('igroteka.db')
        self.cursor = self.conn.cursor()
        self.create_tables()
    
    def create_tables(self):
        # Создаем таблицу с играми, если её нет
        # Кароче полный sql запрос как на парах учили
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                genre TEXT NOT NULL,
                age_rating TEXT NOT NULL,
                rating REAL NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()
        
        # Проверяем, есть ли вообще игры в базе
        self.cursor.execute("SELECT COUNT(*) FROM games")
        count = self.cursor.fetchone()[0]
        
        # Если база пустая, добавляем начальные игры (чтоб не показывать пустой список)
        if count == 0:
            self.add_initial_games()
    
    def add_initial_games(self):
        # Добавляем стартовые игры как в прошлой версии
        initial_games = [
            ("The Witcher 3: Wild Hunt", "RPG", "18+", 9.5, "«Ведьмак 3: Дикая Охота» (The Witcher 3: Wild Hunt) — третья игра одноимённой серии, заключительная часть трилогии. Разработана польской компанией CD Projekt RED по мотивам серии романов «Ведьмак» польского писателя Анджея Сапковского."),
            ("Minecraft", "Sandbox", "7+", 9.0, "Minecraft — игра-песочница с процедурно генерируемым миром из блоков. Разработана компанией Mojang Studios."),
            ("Grand Theft Auto V", "Action", "18+", 9.3, "Grand Theft Auto V (GTA 5, GTA V) — компьютерная игра из серии Grand Theft Auto в жанре action-adventure. Это пятнадцатая игра в серии, следующая крупная после Grand Theft Auto IV, выпущенной в 2008 году."),
            (" Cyberpunk 2077", "RPG", "18+", 8.2, "Описание антиутопического мира будущего, в котором развитые информационные технологии, виртуальная реальность, киборгизация, искусственный интеллект сочетаются с социальным упадком."),
            ("Heavy Rain", "drama", "18+", 9.2, "Heavy Rain (с англ. — «Ливень») — приключенческая компьютерная игра («интерактивная драма»), разработанная французской студией Quantic Dream. Вышла компанией Sony Computer Entertainment для PlayStation 3 в 2010 году, в последующие годы — для PlayStation 4 и Windows.")
        ]
        
        self.cursor.executemany('''
            INSERT INTO games (name, genre, age_rating, rating, description)
            VALUES (?, ?, ?, ?, ?)
        ''', initial_games)
        self.conn.commit()
    
    # CRUD операции (Create, Read, Update, Delete)
    
    def get_all_games(self):
        """Получить все игры"""
        self.cursor.execute("SELECT * FROM games ORDER BY name")
        return self.cursor.fetchall()
    
    def get_game_by_id(self, game_id):
        """Получить игру по ID"""
        self.cursor.execute("SELECT * FROM games WHERE id = ?", (game_id,))
        return self.cursor.fetchone()
    
    def add_game(self, name, genre, age_rating, rating, description):
        """Добавить новую игру"""
        self.cursor.execute('''
            INSERT INTO games (name, genre, age_rating, rating, description)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, genre, age_rating, rating, description))
        self.conn.commit()
        return self.cursor.lastrowid
    
    def update_game(self, game_id, name, genre, age_rating, rating, description):
        """Обновить игру"""
        self.cursor.execute('''
            UPDATE games 
            SET name = ?, genre = ?, age_rating = ?, rating = ?, description = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (name, genre, age_rating, rating, description, game_id))
        self.conn.commit()
    
    def delete_game(self, game_id):
        """Удалить игру"""
        self.cursor.execute("DELETE FROM games WHERE id = ?", (game_id,))
        self.conn.commit()
    
    def search_games(self, search_term):
        """Поиск игр по названию"""
        self.cursor.execute("SELECT * FROM games WHERE name LIKE ? ORDER BY name", (f'%{search_term}%',))
        return self.cursor.fetchall()
    
    def filter_games(self, genre=None, age=None):
        """Фильтрация игр по жанру и возрасту"""
        query = "SELECT * FROM games WHERE 1=1"
        params = []
        
        if genre and genre != "Все":
            query += " AND genre = ?"
            params.append(genre)
        
        if age and age != "Все":
            query += " AND age_rating = ?"
            params.append(age)
        
        query += " ORDER BY name"
        
        self.cursor.execute(query, params)
        return self.cursor.fetchall()
    
    def get_unique_genres(self):
        """Получить все уникальные жанры"""
        self.cursor.execute("SELECT DISTINCT genre FROM games ORDER BY genre")
        return [row[0] for row in self.cursor.fetchall()]
    
    def get_unique_age_ratings(self):
        """Получить все уникальные возрастные рейтинги"""
        self.cursor.execute("SELECT DISTINCT age_rating FROM games ORDER BY age_rating")
        return [row[0] for row in self.cursor.fetchall()]
    
    def close(self):
        """Закрыть соединение с БД"""
        self.conn.close()

# Класс нашего приложения
class GameLibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Игротека v2.3 (финальная версия)")
        self.root.geometry("900x700")
        
        # Подключаемся к базе данных
        self.db = Database()
        
        # Цвета для красоты (как на втором курсе учат)
        self.root.configure(bg='#2c3e50')
        
        # Переменная для хранения выбранной игры
        self.selected_game_id = None
        
        # Создаем виджеты
        self.create_widgets()
        
        # Показываем все игры при старте
        self.load_games()
    
    def create_widgets(self):
        # Заголовок
        title_label = tk.Label(
            self.root,
            text="ИГРОТЕКА RENDI",
            font=("Arial", 20, "bold"),
            bg='#2c3e50',
            fg='white'
        )
        title_label.pack(pady=10)
        
        # Фрейм для кнопок управления (CRUD)
        control_frame = tk.Frame(self.root, bg='#34495e', relief=tk.RAISED, bd=2)
        control_frame.pack(pady=5, padx=20, fill=tk.X)
        
        # Кнопки CRUD
        add_btn = tk.Button(
            control_frame,
            text="➕ Добавить игру",
            bg='#27ae60',
            fg='white',
            command=self.show_add_dialog,
            font=("Arial", 10, "bold"),
            width=15
        )
        add_btn.grid(row=0, column=0, padx=5, pady=5)
        
        edit_btn = tk.Button(
            control_frame,
            text="✏️ Редактировать",
            bg='#f39c12',
            fg='white',
            command=self.show_edit_dialog,
            font=("Arial", 10, "bold"),
            width=15
        )
        edit_btn.grid(row=0, column=1, padx=5, pady=5)
        
        delete_btn = tk.Button(
            control_frame,
            text="🗑️ Удалить",
            bg='#e74c3c',
            fg='white',
            command=self.delete_game,
            font=("Arial", 10, "bold"),
            width=15
        )
        delete_btn.grid(row=0, column=2, padx=5, pady=5)
        
        refresh_btn = tk.Button(
            control_frame,
            text="🔄 Обновить",
            bg='#3498db',
            fg='white',
            command=self.load_games,
            font=("Arial", 10, "bold"),
            width=15
        )
        refresh_btn.grid(row=0, column=3, padx=5, pady=5)
        
        # Фрейм для фильтров и поиска
        filter_frame = tk.Frame(self.root, bg='#34495e', relief=tk.RAISED, bd=2)
        filter_frame.pack(pady=10, padx=20, fill=tk.X)
        
        # Поиск
        search_label = tk.Label(
            filter_frame,
            text="Поиск игры:",
            bg='#34495e',
            fg='white',
            font=("Arial", 10)
        )
        search_label.grid(row=0, column=0, padx=5, pady=5, sticky='w')
        
        self.search_entry = tk.Entry(filter_frame, width=30, font=("Arial", 10))
        self.search_entry.grid(row=0, column=1, padx=5, pady=5)
        
        search_btn = tk.Button(
            filter_frame,
            text="Найти",
            bg='#3498db',
            fg='white',
            command=self.search_game,
            font=("Arial", 10, "bold")
        )
        search_btn.grid(row=0, column=2, padx=5, pady=5)
        
        # Кнопка сброса поиска
        reset_search_btn = tk.Button(
            filter_frame,
            text="Сбросить поиск",
            bg='#e74c3c',
            fg='white',
            command=self.reset_search,
            font=("Arial", 10, "bold")
        )
        reset_search_btn.grid(row=0, column=3, padx=5, pady=5)
        
        # Фильтр по жанру
        genre_label = tk.Label(
            filter_frame,
            text="Жанр:",
            bg='#34495e',
            fg='white',
            font=("Arial", 10)
        )
        genre_label.grid(row=1, column=0, padx=5, pady=5, sticky='w')
        
        # Список жанров из базы данных
        self.genres = ["Все"] + self.db.get_unique_genres()
        self.genre_var = tk.StringVar(value="Все")
        self.genre_menu = ttk.Combobox(
            filter_frame,
            textvariable=self.genre_var,
            values=self.genres,
            state="readonly",
            width=20
        )
        self.genre_menu.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Фильтр по возрасту (теперь динамический из базы!)
        age_label = tk.Label(
            filter_frame,
            text="Возраст:",
            bg='#34495e',
            fg='white',
            font=("Arial", 10)
        )
        age_label.grid(row=1, column=2, padx=15, pady=5, sticky='w')
        
        # Получаем уникальные возрастные рейтинги из базы
        self.age_ratings = ["Все"] + self.db.get_unique_age_ratings()
        self.age_var = tk.StringVar(value="Все")
        self.age_menu = ttk.Combobox(
            filter_frame,
            textvariable=self.age_var,
            values=self.age_ratings,
            state="readonly",
            width=10
        )
        self.age_menu.grid(row=1, column=3, padx=5, pady=5, sticky='w')
        
        # Кнопка применения фильтров
        filter_btn = tk.Button(
            filter_frame,
            text="Применить фильтры",
            bg='#2ecc71',
            fg='white',
            command=self.apply_filters,
            font=("Arial", 10, "bold")
        )
        filter_btn.grid(row=2, column=0, columnspan=4, pady=10)
        
        # Фрейм для списка игр
        list_frame = tk.Frame(self.root, bg='#ecf0f1', relief=tk.SUNKEN, bd=2)
        list_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Scrollbar для списка
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Listbox для отображения названий игр
        self.games_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=("Arial", 12),
            bg='white',
            selectbackground='#3498db',
            height=15
        )
        self.games_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar.config(command=self.games_listbox.yview)
        
        # Привязываем выбор игры к отображению информации
        self.games_listbox.bind('<<ListboxSelect>>', self.show_game_info)
        
        # Фрейм для информации об игре
        info_frame = tk.Frame(self.root, bg='#34495e', relief=tk.RAISED, bd=2)
        info_frame.pack(pady=10, padx=20, fill=tk.X)
        
        # Текстовое поле для информации
        self.info_text = tk.Text(
            info_frame,
            height=8,
            font=("Arial", 11),
            wrap=tk.WORD,
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        self.info_text.pack(padx=10, pady=10, fill=tk.BOTH)
        
        # Статус бар
        self.status_label = tk.Label(
            self.root,
            text="Готов к работе. Используется SQLite",
            bg='#2c3e50',
            fg='white',
            font=("Arial", 9, "italic")
        )
        self.status_label.pack(side=tk.BOTTOM, pady=5)
    
    def load_games(self):
        """Загрузить все игры из БД"""
        games = self.db.get_all_games()
        self.update_games_list(games)
        self.status_label.config(text=f"Загружено игр: {len(games)}")
    
    def update_games_list(self, games):
        """Обновление списка игр в listbox"""
        self.games_listbox.delete(0, tk.END)
        self.games_dict = {}  # Словарь для хранения id игр
        
        if not games:
            self.games_listbox.insert(tk.END, "Игры не найдены :(")
        else:
            for game in games:
                # game = (id, name, genre, age_rating, rating, description, created_at, updated_at)
                display_text = f"{game[1]} ({game[3]})"  # Название (возраст)
                self.games_listbox.insert(tk.END, display_text)
                self.games_dict[display_text] = game[0]  # Сохраняем id
        
        # Очищаем информацию
        self.info_text.delete(1.0, tk.END)
        self.selected_game_id = None
    
    def update_filter_lists(self):
        """Обновить списки фильтров из базы данных"""
        # Обновляем жанры
        self.genres = ["Все"] + self.db.get_unique_genres()
        self.genre_menu['values'] = self.genres
        
        # Обновляем возрастные рейтинги
        self.age_ratings = ["Все"] + self.db.get_unique_age_ratings()
        self.age_menu['values'] = self.age_ratings
    
    def show_game_info(self, event):
        """Показ информации о выбранной игре"""
        selection = self.games_listbox.curselection()
        if not selection:
            return
        
        # Получаем название выбранной игры
        selected_display = self.games_listbox.get(selection[0])
        
        # Получаем ID игры из словаря
        game_id = self.games_dict.get(selected_display)
        if not game_id:
            return
        
        self.selected_game_id = game_id
        
        # Получаем полную информацию об игре из БД
        game = self.db.get_game_by_id(game_id)
        if game:
            # Формируем текст с информацией
            info = f"ID: {game[0]}\n"
            info += f"Название: {game[1]}\n"
            info += f"Жанр: {game[2]}\n"
            info += f"Возрастной рейтинг: {game[3]}\n"
            info += f"Оценка: {game[4]}/10\n"
            info += f"Описание: {game[5]}\n"
            info += f"Добавлена: {game[6]}\n"
            info += f"Обновлена: {game[7]}"
            
            # Обновляем текстовое поле
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(1.0, info)
    
    def search_game(self):
        """Поиск игры по названию"""
        search_term = self.search_entry.get().strip()
        
        if not search_term:
            self.load_games()
            return
        
        # Сбрасываем фильтры
        self.genre_var.set("Все")
        self.age_var.set("Все")
        
        # Ищем в базе
        games = self.db.search_games(search_term)
        self.update_games_list(games)
        
        if games:
            self.status_label.config(text=f"Найдено по запросу '{search_term}': {len(games)}")
        else:
            self.status_label.config(text=f"По запросу '{search_term}' ничего не найдено")
    
    def reset_search(self):
        """Сброс поиска и фильтров"""
        self.search_entry.delete(0, tk.END)
        self.genre_var.set("Все")
        self.age_var.set("Все")
        self.load_games()
        self.status_label.config(text="Поиск и фильтры сброшены")
    
    def apply_filters(self):
        """Применение фильтров жанра и возраста"""
        selected_genre = self.genre_var.get()
        selected_age = self.age_var.get()
        
        # Применяем фильтры через БД
        games = self.db.filter_games(
            genre=None if selected_genre == "Все" else selected_genre,
            age=None if selected_age == "Все" else selected_age
        )
        
        self.update_games_list(games)
        self.status_label.config(text=f"Фильтры: жанр={selected_genre}, возраст={selected_age}")
    
    def show_add_dialog(self):
        """Показать диалог добавления игры"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить новую игру")
        dialog.geometry("500x450")
        dialog.configure(bg='#34495e')
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Поля ввода
        fields = [
            ("Название игры:", "entry_name"),
            ("Жанр:", "entry_genre"),
            ("Возрастной рейтинг:", "combo_age"),  # Теперь комбобокс!
            ("Рейтинг (0-10):", "entry_rating"),
            ("Описание:", "text_description")
        ]
        
        entries = {}
        
        for i, (label_text, field_name) in enumerate(fields):
            label = tk.Label(dialog, text=label_text, bg='#34495e', fg='white', font=("Arial", 10))
            label.grid(row=i, column=0, padx=10, pady=5, sticky='w')
            
            if field_name == "text_description":
                text = tk.Text(dialog, height=5, width=30, font=("Arial", 10))
                text.grid(row=i, column=1, padx=10, pady=5)
                entries[field_name] = text
            elif field_name == "combo_age":
                # Создаем выпадающий список для возраста
                age_values = [f"{i}+" for i in range(0, 19)]  # 0+, 1+, 2+, ..., 18+
                age_var = tk.StringVar(value="18+")  # По умолчанию 18+
                age_combo = ttk.Combobox(
                    dialog, 
                    textvariable=age_var, 
                    values=age_values,
                    state="readonly",  # Только для чтения, нельзя вводить свое
                    width=27
                )
                age_combo.grid(row=i, column=1, padx=10, pady=5)
                entries[field_name] = age_var
            else:
                entry = tk.Entry(dialog, width=30, font=("Arial", 10))
                entry.grid(row=i, column=1, padx=10, pady=5)
                entries[field_name] = entry
        
        def save_game():
            try:
                name = entries["entry_name"].get().strip()
                genre = entries["entry_genre"].get().strip()
                age = entries["combo_age"].get().strip()  # Получаем из комбобокса
                rating = float(entries["entry_rating"].get().strip())
                description = entries["text_description"].get(1.0, tk.END).strip()
                
                if not all([name, genre, age, description]):
                    messagebox.showerror("Ошибка", "Заполните все поля!")
                    return
                
                if rating < 0 or rating > 10:
                    messagebox.showerror("Ошибка", "Рейтинг должен быть от 0 до 10!")
                    return
                
                # Добавляем в БД
                self.db.add_game(name, genre, age, rating, description)
                
                # Обновляем списки фильтров
                self.update_filter_lists()
                
                self.load_games()
                dialog.destroy()
                messagebox.showinfo("Успех", f"Игра успешно добавлена с возрастным рейтингом '{age}'!")
                
            except ValueError:
                messagebox.showerror("Ошибка", "Рейтинг должен быть числом!")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка: {e}")
        
        # Кнопки
        btn_frame = tk.Frame(dialog, bg='#34495e')
        btn_frame.grid(row=len(fields)+1, column=0, columnspan=2, pady=20)
        
        save_btn = tk.Button(btn_frame, text="Сохранить", bg='#27ae60', fg='white', 
                            command=save_game, font=("Arial", 10, "bold"), width=10)
        save_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = tk.Button(btn_frame, text="Отмена", bg='#e74c3c', fg='white', 
                              command=dialog.destroy, font=("Arial", 10, "bold"), width=10)
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def show_edit_dialog(self):
        """Показать диалог редактирования игры"""
        if not self.selected_game_id:
            messagebox.showwarning("Предупреждение", "Выберите игру для редактирования!")
            return
        
        # Получаем данные игры
        game = self.db.get_game_by_id(self.selected_game_id)
        if not game:
            messagebox.showerror("Ошибка", "Игра не найдена в базе данных!")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Редактировать игру")
        dialog.geometry("500x450")
        dialog.configure(bg='#34495e')
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Поля ввода
        fields = [
            ("Название игры:", "entry_name"),
            ("Жанр:", "entry_genre"),
            ("Возрастной рейтинг:", "combo_age"),  # Теперь комбобокс!
            ("Рейтинг (0-10):", "entry_rating"),
            ("Описание:", "text_description")
        ]
        
        entries = {}
        
        for i, (label_text, field_name) in enumerate(fields):
            label = tk.Label(dialog, text=label_text, bg='#34495e', fg='white', font=("Arial", 10))
            label.grid(row=i, column=0, padx=10, pady=5, sticky='w')
            
            if field_name == "text_description":
                text = tk.Text(dialog, height=5, width=30, font=("Arial", 10))
                text.insert(1.0, game[5])
                text.grid(row=i, column=1, padx=10, pady=5)
                entries[field_name] = text
            elif field_name == "combo_age":
                # Создаем выпадающий список для возраста
                age_values = [f"{i}+" for i in range(0, 19)]  # 0+, 1+, 2+, ..., 18+
                age_var = tk.StringVar(value=game[3])  # Текущее значение из базы
                age_combo = ttk.Combobox(
                    dialog, 
                    textvariable=age_var, 
                    values=age_values,
                    state="readonly",  # Только для чтения
                    width=27
                )
                age_combo.grid(row=i, column=1, padx=10, pady=5)
                entries[field_name] = age_var
            elif field_name == "entry_genre":
                entry = tk.Entry(dialog, width=30, font=("Arial", 10))
                entry.insert(0, game[2])  # genre
                entry.grid(row=i, column=1, padx=10, pady=5)
                entries[field_name] = entry
            elif field_name == "entry_name":
                entry = tk.Entry(dialog, width=30, font=("Arial", 10))
                entry.insert(0, game[1])  # name
                entry.grid(row=i, column=1, padx=10, pady=5)
                entries[field_name] = entry
            else:  # entry_rating
                entry = tk.Entry(dialog, width=30, font=("Arial", 10))
                entry.insert(0, str(game[4]))  # rating
                entry.grid(row=i, column=1, padx=10, pady=5)
                entries[field_name] = entry
        
        def update_game():
            try:
                name = entries["entry_name"].get().strip()
                genre = entries["entry_genre"].get().strip()
                age = entries["combo_age"].get().strip()  # Получаем из комбобокса
                rating = float(entries["entry_rating"].get().strip())
                description = entries["text_description"].get(1.0, tk.END).strip()
                
                if not all([name, genre, age, description]):
                    messagebox.showerror("Ошибка", "Заполните все поля!")
                    return
                
                if rating < 0 or rating > 10:
                    messagebox.showerror("Ошибка", "Рейтинг должен быть от 0 до 10!")
                    return
                
                # Обновляем в БД
                self.db.update_game(self.selected_game_id, name, genre, age, rating, description)
                
                # Обновляем списки фильтров
                self.update_filter_lists()
                
                self.load_games()
                dialog.destroy()
                messagebox.showinfo("Успех", "Игра успешно обновлена!")
                
            except ValueError:
                messagebox.showerror("Ошибка", "Рейтинг должен быть числом!")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка: {e}")
        
        # Кнопки
        btn_frame = tk.Frame(dialog, bg='#34495e')
        btn_frame.grid(row=len(fields)+1, column=0, columnspan=2, pady=20)
        
        update_btn = tk.Button(btn_frame, text="Обновить", bg='#f39c12', fg='white', 
                              command=update_game, font=("Arial", 10, "bold"), width=10)
        update_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = tk.Button(btn_frame, text="Отмена", bg='#e74c3c', fg='white', 
                              command=dialog.destroy, font=("Arial", 10, "bold"), width=10)
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def delete_game(self):
        """Удаление игры"""
        if not self.selected_game_id:
            messagebox.showwarning("Предупреждение", "Выберите игру для удаления!")
            return
        
        # Подтверждение удаления
        result = messagebox.askyesno("Подтверждение", "Вы точно хотите удалить эту игру?")
        if result:
            self.db.delete_game(self.selected_game_id)
            
            # Обновляем списки фильтров
            self.update_filter_lists()
            
            self.load_games()
            messagebox.showinfo("Успех", "Игра удалена!")
    
    def __del__(self):
        """Деструктор - закрываем соединение с БД"""
        if hasattr(self, 'db'):
            self.db.close()

# Запуск программы
if __name__ == "__main__":
    root = tk.Tk()
    app = GameLibraryApp(root)
    root.mainloop()