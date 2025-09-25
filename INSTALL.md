# Инструкция по установке

## Быстрая установка (Ubuntu/Debian)

```bash
# Клонируйте или скачайте проект
cd /path/to/project

# Запустите скрипт установки
chmod +x run.sh
./run.sh
```

## Ручная установка

### 1. Установка зависимостей

#### Ubuntu/Debian:
```bash
sudo apt update
sudo apt install python3-pandas python3-openpyxl python3-tk
```

#### CentOS/RHEL/Fedora:
```bash
sudo yum install python3-pandas python3-openpyxl python3-tkinter
# или для новых версий:
sudo dnf install python3-pandas python3-openpyxl python3-tkinter
```

#### Windows:
```bash
pip install pandas openpyxl
# tkinter обычно уже установлен с Python
```

#### macOS:
```bash
pip3 install pandas openpyxl
# tkinter обычно уже установлен с Python
```

### 2. Создание примера данных

```bash
python3 sample_products.py
```

### 3. Запуск программы

```bash
python3 product_checker.py
```

## Проверка установки

Выполните следующую команду для проверки всех зависимостей:

```bash
python3 -c "import pandas, openpyxl, tkinter; print('Все зависимости установлены успешно!')"
```

## Возможные проблемы

### Ошибка "ModuleNotFoundError: No module named 'pandas'"

**Решение:**
```bash
# Ubuntu/Debian
sudo apt install python3-pandas

# Или через pip
pip3 install pandas
```

### Ошибка "ModuleNotFoundError: No module named 'openpyxl'"

**Решение:**
```bash
# Ubuntu/Debian  
sudo apt install python3-openpyxl

# Или через pip
pip3 install openpyxl
```

### Ошибка "ModuleNotFoundError: No module named 'tkinter'"

**Решение:**
```bash
# Ubuntu/Debian
sudo apt install python3-tk

# CentOS/RHEL/Fedora
sudo yum install python3-tkinter
```

### Программа не запускается в графическом режиме

**Возможные причины:**
1. Отсутствует X11 сервер (для удаленных подключений)
2. Не установлен tkinter
3. Проблемы с правами доступа

**Решение:**
```bash
# Для удаленных подключений по SSH
ssh -X username@hostname

# Проверка X11
echo $DISPLAY

# Установка X11 (если нужно)
sudo apt install xorg
```

## Системные требования

- **ОС:** Linux, Windows, macOS
- **Python:** 3.7 или выше
- **RAM:** минимум 512 MB
- **Место на диске:** 50 MB
- **Разрешение экрана:** минимум 1024x768

## Дополнительные возможности

### Автозапуск при загрузке системы

Создайте desktop файл:

```bash
cat > ~/.local/share/applications/product-checker.desktop << EOF
[Desktop Entry]
Name=Product Checker
Comment=Программа проверки утилизации товаров
Exec=/path/to/project/run.sh
Icon=/path/to/project/icon.png
Terminal=false
Type=Application
Categories=Office;
EOF
```

### Создание ярлыка на рабочем столе

```bash
cp ~/.local/share/applications/product-checker.desktop ~/Desktop/
chmod +x ~/Desktop/product-checker.desktop
```