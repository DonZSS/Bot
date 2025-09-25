#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Программа для проверки утилизации товаров
Desktop application for product utilization checking
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
from datetime import datetime
import os
from typing import Dict, List, Optional
from history_manager import HistoryManager


class ProductChecker:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Проверка утилизации товаров")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Данные
        self.products_data: Optional[pd.DataFrame] = None
        self.checked_products: List[Dict] = []
        self.current_file_path: Optional[str] = None
        self.current_session_id: Optional[str] = None
        
        # Менеджер истории
        self.history_manager = HistoryManager()
        
        # Переменные интерфейса
        self.file_status_var = tk.StringVar(value="Файл не загружен")
        self.scanner_status_var = tk.StringVar(value="COM не подключен")
        self.barcode_var = tk.StringVar()
        self.search_var = tk.StringVar()
        self.checked_count_var = tk.StringVar(value="Проверено товаров: 0 из 0")
        self.inspector_name_var = tk.StringVar(value="")
        
        # Настройки цветов
        self.colors = {
            'primary': '#4CAF50',
            'secondary': '#2196F3', 
            'danger': '#f44336',
            'warning': '#FF9800',
            'success': '#4CAF50',
            'background': '#f0f0f0',
            'white': '#ffffff'
        }
        
        self.setup_ui()
        self.setup_bindings()
        
    def setup_ui(self):
        """Создание пользовательского интерфейса"""
        # Заголовок
        title_frame = tk.Frame(self.root, bg='#f0f0f0')
        title_frame.pack(fill='x', padx=10, pady=5)
        
        title_label = tk.Label(title_frame, text="Проверка утилизации товаров", 
                              font=('Arial', 16, 'bold'), bg='#f0f0f0')
        title_label.pack(side='left')
        
        # Верхняя панель с кнопками
        top_frame = tk.Frame(self.root, bg='#f0f0f0')
        top_frame.pack(fill='x', padx=10, pady=5)
        
        # Кнопка загрузки Excel
        load_btn = tk.Button(top_frame, text="Загрузить Excel", 
                           command=self.load_excel_file,
                           bg=self.colors['primary'], fg='white', font=('Arial', 10, 'bold'),
                           padx=20, pady=5, relief='flat', cursor='hand2')
        load_btn.pack(side='left', padx=(0, 10))
        
        # Статус файла
        file_status_label = tk.Label(top_frame, textvariable=self.file_status_var,
                                   font=('Arial', 10), bg='#f0f0f0')
        file_status_label.pack(side='left', padx=(0, 20))
        
        # ФИО проверяющего
        inspector_frame = tk.Frame(top_frame, bg='#f0f0f0')
        inspector_frame.pack(side='left', padx=(0, 10))
        
        inspector_label = tk.Label(inspector_frame, text="ФИО проверяющего:",
                                 font=('Arial', 10), bg='#f0f0f0')
        inspector_label.pack(side='left')
        
        self.inspector_entry = tk.Entry(inspector_frame, textvariable=self.inspector_name_var,
                                      font=('Arial', 10), width=20)
        self.inspector_entry.pack(side='left', padx=(5, 0))
        
        # Кнопка подключения сканера
        connect_btn = tk.Button(top_frame, text="Подключить сканер",
                              command=self.connect_scanner,
                              bg=self.colors['secondary'], fg='white', font=('Arial', 10),
                              padx=15, pady=5, relief='flat', cursor='hand2')
        connect_btn.pack(side='left', padx=(10, 5))
        
        scanner_status_label = tk.Label(top_frame, textvariable=self.scanner_status_var,
                                      font=('Arial', 10), bg='#f0f0f0')
        scanner_status_label.pack(side='left', padx=(5, 10))
        
        # Кнопка истории проверок
        history_btn = tk.Button(top_frame, text="История проверок",
                              command=self.show_history,
                              bg=self.colors['secondary'], fg='white', font=('Arial', 10),
                              padx=15, pady=5, relief='flat', cursor='hand2')
        history_btn.pack(side='right')
        
        # Панель ввода штрихкода
        barcode_frame = tk.Frame(self.root, bg='#f0f0f0')
        barcode_frame.pack(fill='x', padx=10, pady=10)
        
        barcode_label = tk.Label(barcode_frame, text="Ввод штрихкода:",
                               font=('Arial', 12, 'bold'), bg='#f0f0f0')
        barcode_label.pack(anchor='w')
        
        barcode_input_frame = tk.Frame(barcode_frame, bg='#f0f0f0')
        barcode_input_frame.pack(fill='x', pady=(5, 0))
        
        self.barcode_entry = tk.Entry(barcode_input_frame, textvariable=self.barcode_var,
                                    font=('Arial', 12), width=30)
        self.barcode_entry.pack(side='left', padx=(0, 10))
        
        add_barcode_btn = tk.Button(barcode_input_frame, text="Добавить штрихкод",
                                  command=self.add_barcode,
                                  bg=self.colors['warning'], fg='white', font=('Arial', 10),
                                  padx=15, pady=5, relief='flat', cursor='hand2')
        add_barcode_btn.pack(side='left')
        
        # Основная рабочая область
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Левая панель - список товаров
        left_frame = tk.Frame(main_frame, bg='white', relief='raised', bd=1)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        # Поиск
        search_frame = tk.Frame(left_frame, bg='white')
        search_frame.pack(fill='x', padx=10, pady=10)
        
        search_label = tk.Label(search_frame, text="Поиск:", font=('Arial', 10), bg='white')
        search_label.pack(anchor='w')
        
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                                   font=('Arial', 10))
        self.search_entry.pack(fill='x', pady=(5, 0))
        
        # Таблица товаров
        columns = ('Штрихкод', 'Наименование', 'Кол-во', 'Статус')
        self.products_tree = ttk.Treeview(left_frame, columns=columns, show='headings', height=15)
        
        # Настройка колонок
        self.products_tree.heading('Штрихкод', text='Штрихкод')
        self.products_tree.heading('Наименование', text='Наименование')
        self.products_tree.heading('Кол-во', text='Кол-во')
        self.products_tree.heading('Статус', text='Статус')
        
        self.products_tree.column('Штрихкод', width=120)
        self.products_tree.column('Наименование', width=300)
        self.products_tree.column('Кол-во', width=80)
        self.products_tree.column('Статус', width=100)
        
        # Скроллбар для таблицы
        tree_scrollbar = ttk.Scrollbar(left_frame, orient='vertical', command=self.products_tree.yview)
        self.products_tree.configure(yscrollcommand=tree_scrollbar.set)
        
        self.products_tree.pack(side='left', fill='both', expand=True, padx=(10, 0), pady=(0, 10))
        tree_scrollbar.pack(side='right', fill='y', padx=(0, 10), pady=(0, 10))
        
        # Кнопка удаления выбранного
        delete_btn = tk.Button(left_frame, text="Удалить выбранное",
                             command=self.delete_selected,
                             bg=self.colors['danger'], fg='white', font=('Arial', 10),
                             padx=15, pady=5, relief='flat', cursor='hand2')
        delete_btn.pack(pady=(0, 10))
        
        # Правая панель - информация о проверке
        right_frame = tk.Frame(main_frame, bg='white', relief='raised', bd=1)
        right_frame.pack(side='right', fill='y', padx=(5, 0))
        right_frame.configure(width=300)
        
        # Счетчик проверенных товаров
        count_label = tk.Label(right_frame, textvariable=self.checked_count_var,
                             font=('Arial', 12, 'bold'), bg='white')
        count_label.pack(pady=20)
        
        # Кнопка проверить
        check_btn = tk.Button(right_frame, text="Проверить",
                            command=self.check_products,
                            bg=self.colors['success'], fg='white', font=('Arial', 12, 'bold'),
                            padx=30, pady=10, relief='flat', cursor='hand2')
        check_btn.pack(pady=10)
        
        # Кнопка экспорта
        export_btn = tk.Button(right_frame, text="Экспорт в Excel",
                             command=self.export_to_excel,
                             bg=self.colors['secondary'], fg='white', font=('Arial', 12, 'bold'),
                             padx=20, pady=10, relief='flat', cursor='hand2')
        export_btn.pack(pady=(50, 10))
        
    def setup_bindings(self):
        """Настройка привязок событий"""
        self.barcode_entry.bind('<Return>', lambda e: self.add_barcode())
        self.search_entry.bind('<KeyRelease>', self.filter_products)
        
    def load_excel_file(self):
        """Загрузка Excel файла"""
        file_path = filedialog.askopenfilename(
            title="Выберите Excel файл",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                self.products_data = pd.read_excel(file_path)
                self.current_file_path = file_path
                
                # Проверяем наличие необходимых колонок
                required_columns = ['Штрихкод', 'Наименование', 'Количество']
                missing_columns = [col for col in required_columns if col not in self.products_data.columns]
                
                if missing_columns:
                    messagebox.showerror("Ошибка", f"В файле отсутствуют колонки: {', '.join(missing_columns)}")
                    return
                
                # Добавляем колонку статуса если её нет
                if 'Статус' not in self.products_data.columns:
                    self.products_data['Статус'] = 'Не проверен'
                
                self.file_status_var.set(f"Загружен: {os.path.basename(file_path)}")
                self.update_products_display()
                self.update_count_display()
                
                # Создаем новую сессию проверки
                inspector_name = self.inspector_name_var.get() or "Не указан"
                self.current_session_id = self.history_manager.add_check_session(
                    inspector_name, 
                    os.path.basename(file_path),
                    len(self.products_data),
                    0
                )
                
                messagebox.showinfo("Успех", f"Загружено {len(self.products_data)} товаров")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {str(e)}")
    
    def connect_scanner(self):
        """Подключение сканера (имитация)"""
        # В реальном приложении здесь была бы логика подключения к COM порту
        self.scanner_status_var.set("COM подключен")
        messagebox.showinfo("Сканер", "Сканер успешно подключен")
    
    def add_barcode(self):
        """Добавление штрихкода"""
        barcode = self.barcode_var.get().strip()
        if not barcode:
            return
            
        if self.products_data is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите Excel файл")
            return
        
        # Поиск товара по штрихкоду
        product_found = False
        product_name = ""
        for idx, row in self.products_data.iterrows():
            if str(row['Штрихкод']) == barcode:
                self.products_data.at[idx, 'Статус'] = 'Проверен'
                product_name = row['Наименование']
                product_found = True
                break
        
        if product_found:
            # Записываем в историю
            if self.current_session_id:
                self.history_manager.add_checked_item(self.current_session_id, barcode, product_name)
            
            self.update_products_display()
            self.update_count_display()
            self.barcode_var.set("")  # Очищаем поле ввода
            messagebox.showinfo("Успех", f"Товар со штрихкодом {barcode} отмечен как проверенный")
        else:
            messagebox.showwarning("Товар не найден", f"Товар со штрихкодом {barcode} не найден в списке")
    
    def update_products_display(self):
        """Обновление отображения товаров"""
        if self.products_data is None:
            return
            
        # Очищаем таблицу
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)
        
        # Заполняем таблицу
        for idx, row in self.products_data.iterrows():
            status_color = 'green' if row['Статус'] == 'Проверен' else 'black'
            item = self.products_tree.insert('', 'end', values=(
                row['Штрихкод'],
                row['Наименование'],
                row['Количество'],
                row['Статус']
            ))
            
            # Окрашиваем проверенные товары
            if row['Статус'] == 'Проверен':
                self.products_tree.set(item, 'Статус', '✓ Проверен')
    
    def filter_products(self, event=None):
        """Фильтрация товаров по поисковому запросу"""
        if self.products_data is None:
            return
            
        search_term = self.search_var.get().lower()
        
        # Очищаем таблицу
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)
        
        # Фильтруем и отображаем товары
        for idx, row in self.products_data.iterrows():
            if (search_term in str(row['Штрихкод']).lower() or 
                search_term in str(row['Наименование']).lower()):
                
                item = self.products_tree.insert('', 'end', values=(
                    row['Штрихкод'],
                    row['Наименование'],
                    row['Количество'],
                    row['Статус']
                ))
                
                if row['Статус'] == 'Проверен':
                    self.products_tree.set(item, 'Статус', '✓ Проверен')
    
    def update_count_display(self):
        """Обновление счетчика проверенных товаров"""
        if self.products_data is None:
            self.checked_count_var.set("Проверено товаров: 0 из 0")
            return
            
        total = len(self.products_data)
        checked = len(self.products_data[self.products_data['Статус'] == 'Проверен'])
        self.checked_count_var.set(f"Проверено товаров: {checked} из {total}")
    
    def check_products(self):
        """Проверка товаров"""
        if self.products_data is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите Excel файл")
            return
            
        checked = len(self.products_data[self.products_data['Статус'] == 'Проверен'])
        total = len(self.products_data)
        
        messagebox.showinfo("Результат проверки", 
                          f"Проверено {checked} из {total} товаров\n"
                          f"Процент выполнения: {(checked/total*100):.1f}%")
    
    def delete_selected(self):
        """Удаление выбранного товара"""
        selected_items = self.products_tree.selection()
        if not selected_items:
            messagebox.showwarning("Предупреждение", "Выберите товар для удаления")
            return
            
        if messagebox.askyesno("Подтверждение", "Удалить выбранные товары?"):
            for item in selected_items:
                values = self.products_tree.item(item, 'values')
                barcode = values[0]
                
                # Удаляем из DataFrame
                self.products_data = self.products_data[self.products_data['Штрихкод'] != barcode]
                
                # Удаляем из таблицы
                self.products_tree.delete(item)
            
            self.update_count_display()
            messagebox.showinfo("Успех", "Выбранные товары удалены")
    
    def export_to_excel(self):
        """Экспорт результатов в Excel"""
        if self.products_data is None:
            messagebox.showwarning("Предупреждение", "Нет данных для экспорта")
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Сохранить результаты",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                # Добавляем информацию о проверке
                export_data = self.products_data.copy()
                export_data['Дата проверки'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                export_data['Проверяющий'] = self.inspector_name_var.get() or "Не указан"
                
                # Создаем сводную информацию
                total_items = len(export_data)
                checked_items = len(export_data[export_data['Статус'] == 'Проверен'])
                completion_rate = (checked_items / total_items * 100) if total_items > 0 else 0
                
                # Сохраняем в Excel с дополнительным листом статистики
                with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                    export_data.to_excel(writer, sheet_name='Товары', index=False)
                    
                    # Создаем лист со статистикой
                    stats_data = pd.DataFrame({
                        'Параметр': [
                            'Общее количество товаров',
                            'Проверено товаров', 
                            'Не проверено товаров',
                            'Процент выполнения',
                            'Дата экспорта',
                            'Проверяющий'
                        ],
                        'Значение': [
                            total_items,
                            checked_items,
                            total_items - checked_items,
                            f"{completion_rate:.1f}%",
                            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            self.inspector_name_var.get() or "Не указан"
                        ]
                    })
                    stats_data.to_excel(writer, sheet_name='Статистика', index=False)
                
                messagebox.showinfo("Успех", 
                                  f"Результаты сохранены в {file_path}\n"
                                  f"Проверено: {checked_items} из {total_items} товаров ({completion_rate:.1f}%)")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {str(e)}")
    
    def show_history(self):
        """Показать историю проверок"""
        history_window = tk.Toplevel(self.root)
        history_window.title("История проверок")
        history_window.geometry("800x600")
        history_window.configure(bg='#f0f0f0')
        
        # Создаем фрейм для таблицы истории
        main_frame = tk.Frame(history_window, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Заголовок
        title_label = tk.Label(main_frame, text="История проверок", 
                              font=('Arial', 16, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=(0, 10))
        
        # Таблица истории
        columns = ('Дата', 'Проверяющий', 'Файл', 'Всего', 'Проверено', 'Процент')
        history_tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=15)
        
        # Настройка колонок
        history_tree.heading('Дата', text='Дата')
        history_tree.heading('Проверяющий', text='Проверяющий')
        history_tree.heading('Файл', text='Файл')
        history_tree.heading('Всего', text='Всего товаров')
        history_tree.heading('Проверено', text='Проверено')
        history_tree.heading('Процент', text='Процент')
        
        history_tree.column('Дата', width=150)
        history_tree.column('Проверяющий', width=150)
        history_tree.column('Файл', width=200)
        history_tree.column('Всего', width=100)
        history_tree.column('Проверено', width=100)
        history_tree.column('Процент', width=100)
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=history_tree.yview)
        history_tree.configure(yscrollcommand=scrollbar.set)
        
        history_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Заполняем таблицу данными
        recent_sessions = self.history_manager.get_recent_sessions(50)
        for session in recent_sessions:
            date_str = datetime.fromisoformat(session['date']).strftime("%Y-%m-%d %H:%M")
            history_tree.insert('', 'end', values=(
                date_str,
                session['inspector'],
                session['file_name'],
                session['total_items'],
                session['checked_items'],
                f"{session['completion_rate']:.1f}%"
            ))
        
        # Фрейм для статистики
        stats_frame = tk.Frame(history_window, bg='#f0f0f0')
        stats_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        # Получаем и отображаем статистику
        stats = self.history_manager.get_statistics()
        stats_text = f"""Общая статистика:
• Всего сессий: {stats['total_sessions']}
• Всего проверено товаров: {stats['total_items_checked']}
• Средний процент выполнения: {stats['average_completion_rate']:.1f}%
• Самый активный проверяющий: {stats['most_active_inspector']}"""
        
        stats_label = tk.Label(stats_frame, text=stats_text, 
                              font=('Arial', 10), bg='#f0f0f0', justify='left')
        stats_label.pack(anchor='w')
        
        # Кнопка закрытия
        close_btn = tk.Button(history_window, text="Закрыть",
                            command=history_window.destroy,
                            bg=self.colors['secondary'], fg='white', font=('Arial', 10),
                            padx=20, pady=5, relief='flat', cursor='hand2')
        close_btn.pack(pady=10)
    
    def run(self):
        """Запуск приложения"""
        self.root.mainloop()


if __name__ == "__main__":
    app = ProductChecker()
    app.run()