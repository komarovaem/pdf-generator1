#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Тестовый скрипт для проверки работы с русскими символами
"""

import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def register_fonts():
    """Регистрирует шрифты с поддержкой кириллицы."""
    try:
        # Пытаемся зарегистрировать системные шрифты
        system_fonts = [
            # Windows
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/calibri.ttf",
            "C:/Windows/Fonts/tahoma.ttf",
            # Linux
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            # macOS
            "/System/Library/Fonts/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
        
        for font_path in system_fonts:
            if os.path.exists(font_path):
                try:
                    pdfmetrics.registerFont(TTFont('CyrillicFont', font_path))
                    print(f"Зарегистрирован шрифт: {font_path}")
                    return True
                except:
                    continue
        
        # Если системные шрифты не найдены, используем встроенные
        print("Системные шрифты не найдены, используем встроенные")
        return False
        
    except Exception as e:
        print(f"Ошибка при регистрации шрифтов: {e}")
        return False

def test_russian_pdf():
    """Создает тестовый PDF с русскими символами."""
    # Регистрируем шрифты
    font_registered = register_fonts()
    
    # Создаем PDF документ
    doc = SimpleDocTemplate("test_russian.pdf", pagesize=A4)
    story = []
    
    # Получаем стили
    styles = getSampleStyleSheet()
    
    # Определяем шрифт для использования
    font_name = 'CyrillicFont' if font_registered else 'Helvetica'
    
    # Создаем стиль для заголовка
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontName=font_name,
        fontSize=18,
        spaceAfter=30,
        alignment=1,  # Центрирование
        textColor=colors.darkblue
    )
    
    # Создаем стиль для текста
    text_style = ParagraphStyle(
        'TextStyle',
        parent=styles['Normal'],
        fontName=font_name,
        fontSize=12,
        spaceAfter=15
    )
    
    # Добавляем заголовок
    title = Paragraph("Тест русских символов", title_style)
    story.append(title)
    story.append(Spacer(1, 20))
    
    # Добавляем тестовый текст
    test_texts = [
        "Кофе арабика 250g - Цена: 7.5 USD - Количество: 10",
        "Чай зелёный 100g - Цена: 4.2 USD - Количество: 20",
        "Мёд липовый 500g - Цена: 12.0 USD - Количество: 5",
        "Орехи кешью 200g - Цена: 9.99 USD - Количество: 8",
        "Шоколад тёмный 100g - Цена: 3.3 USD - Количество: 15"
    ]
    
    for text in test_texts:
        paragraph = Paragraph(text, text_style)
        story.append(paragraph)
        story.append(Spacer(1, 10))
    
    # Строим PDF
    doc.build(story)
    print("Тестовый PDF создан: test_russian.pdf")

if __name__ == "__main__":
    test_russian_pdf()

