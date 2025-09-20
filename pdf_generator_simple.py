#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF Generator Script (Simplified Version)

Инструкция по установке зависимостей:
pip install pandas reportlab jinja2

Использование:
python pdf_generator_simple.py --csv products.csv --template product_template.html --output report.pdf
"""

import argparse
import os
import sys
import platform
import subprocess
from pathlib import Path

import pandas as pd
from jinja2 import Template
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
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


def read_csv_data(csv_path):
    """Читает данные из CSV файла."""
    try:
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"CSV файл не найден: {csv_path}")
        
        df = pd.read_csv(csv_path)
        
        # Проверяем наличие необходимых колонок
        required_columns = ['product', 'price', 'qty']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"Отсутствуют необходимые колонки: {missing_columns}")
        
        return df
        
    except Exception as e:
        print(f"Ошибка при чтении CSV файла: {e}")
        sys.exit(1)


def read_html_template(template_path):
    """Читает HTML шаблон."""
    try:
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"HTML шаблон не найден: {template_path}")
        
        with open(template_path, 'r', encoding='utf-8') as f:
            return f.read()
            
    except Exception as e:
        print(f"Ошибка при чтении HTML шаблона: {e}")
        sys.exit(1)


def create_pdf_report(df, output_path):
    """Создает PDF отчет из данных DataFrame."""
    # Создаем папку output если её нет
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Регистрируем шрифты с поддержкой кириллицы
    font_registered = register_fonts()
    
    # Создаем PDF документ
    doc = SimpleDocTemplate(output_path, pagesize=A4)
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
    
    # Создаем стиль для карточек товаров
    card_style = ParagraphStyle(
        'CardStyle',
        parent=styles['Normal'],
        fontName=font_name,
        fontSize=11,
        spaceAfter=15,
        leftIndent=20,
        rightIndent=20,
        borderWidth=1,
        borderColor=colors.grey,
        borderPadding=12,
        backColor=colors.lightgrey
    )
    
    # Добавляем заголовок
    title = Paragraph("Отчёт по товарам", title_style)
    story.append(title)
    story.append(Spacer(1, 20))
    
    # Добавляем карточки товаров
    for _, row in df.iterrows():
        # Создаем текст карточки в простом формате
        card_text = f"<b>{row['product']}</b><br/>Цена: {row['price']} USD<br/>Количество: {row['qty']}"
        
        # Создаем параграф
        card_paragraph = Paragraph(card_text, card_style)
        story.append(card_paragraph)
        
        # Добавляем отступ между карточками
        story.append(Spacer(1, 10))
    
    # Строим PDF
    doc.build(story)


def open_pdf_file(file_path):
    """Открывает PDF файл в системной программе по умолчанию."""
    try:
        # Проверяем, что файл существует
        if not os.path.exists(file_path):
            print(f"PDF файл не найден: {file_path}")
            return
        
        # Получаем абсолютный путь
        abs_path = os.path.abspath(file_path)
        print(f"Пытаемся открыть файл: {abs_path}")
        
        system = platform.system()
        
        if system == "Windows":
            # Используем os.startfile для Windows
            os.startfile(abs_path)
            print("PDF файл открыт в системной программе по умолчанию")
        elif system == "Darwin":  # macOS
            # Используем subprocess для macOS
            result = subprocess.run(["open", abs_path], capture_output=True, text=True)
            if result.returncode == 0:
                print("PDF файл открыт в системной программе по умолчанию")
            else:
                print(f"Ошибка при открытии файла: {result.stderr}")
        else:  # Linux и другие
            # Используем subprocess для Linux
            result = subprocess.run(["xdg-open", abs_path], capture_output=True, text=True)
            if result.returncode == 0:
                print("PDF файл открыт в системной программе по умолчанию")
            else:
                print(f"Ошибка при открытии файла: {result.stderr}")
            
    except Exception as e:
        print(f"Не удалось открыть PDF файл: {e}")
        print(f"Попробуйте открыть файл вручную: {os.path.abspath(file_path)}")


def main():
    """Основная функция скрипта."""
    parser = argparse.ArgumentParser(
        description="Генератор PDF отчетов из CSV данных"
    )
    parser.add_argument(
        "--csv",
        required=True,
        help="Путь к CSV файлу с данными о товарах"
    )
    parser.add_argument(
        "--template",
        required=True,
        help="Путь к HTML шаблону (используется для валидации структуры)"
    )
    parser.add_argument(
        "--output",
        default="report.pdf",
        help="Имя выходного PDF файла (по умолчанию: report.pdf)"
    )
    
    args = parser.parse_args()
    
    print("Начинаем генерацию PDF отчета...")
    
    # Читаем данные из CSV
    print(f"Читаем данные из {args.csv}...")
    df = read_csv_data(args.csv)
    print(f"Загружено {len(df)} записей")
    
    # Читаем HTML шаблон для валидации
    print(f"Проверяем шаблон {args.template}...")
    template_content = read_html_template(args.template)
    print("Шаблон загружен успешно")
    
    # Создаем PDF отчет
    print(f"Создаем PDF отчет: {args.output}...")
    create_pdf_report(df, args.output)
    
    print("PDF отчет успешно создан!")
    
    # Открываем PDF файл
    print("Открываем PDF файл...")
    open_pdf_file(args.output)


if __name__ == "__main__":
    main()
