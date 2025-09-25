#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Создание простой иконки для программы
"""

try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("PIL не установлен. Иконка не будет создана.")

def create_icon():
    if not PIL_AVAILABLE:
        return
        
    # Создаем изображение 64x64
    size = 64
    img = Image.new('RGBA', (size, size), (76, 175, 80, 255))  # Зеленый фон
    draw = ImageDraw.Draw(img)
    
    # Рисуем белый квадрат (символ товара)
    margin = 12
    draw.rectangle([margin, margin, size-margin, size-margin], 
                  fill=(255, 255, 255, 255), outline=(255, 255, 255, 255))
    
    # Рисуем галочку
    check_color = (76, 175, 80, 255)  # Зеленый
    check_width = 3
    
    # Координаты галочки
    x1, y1 = size//2 - 8, size//2
    x2, y2 = size//2 - 2, size//2 + 6  
    x3, y3 = size//2 + 8, size//2 - 6
    
    # Рисуем галочку
    draw.line([x1, y1, x2, y2], fill=check_color, width=check_width)
    draw.line([x2, y2, x3, y3], fill=check_color, width=check_width)
    
    # Сохраняем иконку
    img.save('icon.png')
    print("Иконка создана: icon.png")

if __name__ == "__main__":
    create_icon()