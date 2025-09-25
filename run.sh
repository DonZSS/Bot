#!/bin/bash
# Скрипт для запуска программы проверки утилизации товаров

echo "Запуск программы проверки утилизации товаров..."
echo "=========================================="

# Проверяем наличие Python
if ! command -v python3 &> /dev/null; then
    echo "Ошибка: Python3 не установлен"
    exit 1
fi

# Проверяем наличие необходимых библиотек
python3 -c "import pandas, openpyxl, tkinter" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Устанавливаем необходимые зависимости..."
    sudo apt update
    sudo apt install -y python3-pandas python3-openpyxl python3-tk
fi

# Создаем пример файла если его нет
if [ ! -f "sample_products.xlsx" ]; then
    echo "Создаем пример Excel файла..."
    python3 sample_products.py
fi

# Запускаем программу
echo "Запускаем программу..."
python3 product_checker.py