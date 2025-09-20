#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF Generator Script

Инструкция по установке зависимостей:
pip install pandas reportlab jinja2

Использование:
python pdf_generator.py --csv products.csv --template product_template.html --output report.pdf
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
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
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
    """
    Читает данные из CSV файла.
    
    Args:
        csv_path (str): Путь к CSV файлу
        
    Returns:
        pandas.DataFrame: Данные из CSV файла
        
    Raises:
        FileNotFoundError: Если файл не найден
        Exception: При ошибке чтения CSV
    """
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
    """
    Читает HTML шаблон.
    
    Args:
        template_path (str): Путь к HTML шаблону
        
    Returns:
        str: Содержимое HTML шаблона
        
    Raises:
        FileNotFoundError: Если файл не найден
    """
    try:
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"HTML шаблон не найден: {template_path}")
        
        with open(template_path, 'r', encoding='utf-8') as f:
            return f.read()
            
    except Exception as e:
        print(f"Ошибка при чтении HTML шаблона: {e}")
        sys.exit(1)


def render_html_cards(df, template_content):
    """
    Рендерит HTML карточки для каждой строки данных.
    
    Args:
        df (pandas.DataFrame): Данные из CSV
        template_content (str): Содержимое HTML шаблона
        
    Returns:
        list: Список отрендеренных HTML карточек
    """
    import re
    
    template = Template(template_content)
    cards = []
    
    for _, row in df.iterrows():
        # Рендерим шаблон с данными
        card_html = template.render(
            product=row['product'],
            price=row['price'],
            qty=row['qty']
        )
        
        # Извлекаем только содержимое div.product с помощью регулярного выражения
        pattern = r'<div class="product">(.*?)</div>'
        match = re.search(pattern, card_html, re.DOTALL)
        
        if match:
            card_content = f'<div class="product">{match.group(1)}</div>'
            cards.append(card_content)
        else:
            # Если не нашли div.product, используем весь контент
            cards.append(card_html)
    
    return cards


def create_pdf_report(html_cards, output_path):
    """
    Создает PDF отчет из HTML карточек.
    
    Args:
        html_cards (list): Список HTML карточек
        output_path (str): Путь для сохранения PDF
    """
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
        fontSize=10,
        spaceAfter=12,
        leftIndent=20,
        rightIndent=20,
        borderWidth=1,
        borderColor=colors.grey,
        borderPadding=10,
        backColor=colors.lightgrey
    )
    
    # Добавляем заголовок
    title = Paragraph("Отчёт по товарам", title_style)
    story.append(title)
    story.append(Spacer(1, 20))
    
    # Добавляем карточки товаров
    for i, card_html in enumerate(html_cards):
        # Конвертируем HTML в формат, понятный ReportLab
        card_text = convert_html_to_reportlab(card_html)
        
        # Создаем параграф
        card_paragraph = Paragraph(card_text, card_style)
        story.append(card_paragraph)
        
        # Добавляем отступ между карточками
        if i < len(html_cards) - 1:
            story.append(Spacer(1, 10))
    
    # Строим PDF
    doc.build(story)


def convert_html_to_reportlab(html_content):
    """
    Конвертирует HTML в формат, понятный ReportLab.
    
    Args:
        html_content (str): HTML содержимое карточки
        
    Returns:
        str: Текст в формате ReportLab
    """
    import re
    
    # Убираем внешний div с классом product
    text = html_content.replace('<div class="product">', '').replace('</div>', '')
    
    # Обрабатываем заголовок товара - заменяем div class="title" на жирный текст
    text = re.sub(r'<div class="title">(.*?)</div>', r'<b>\1</b><br/>', text)
    
    # Обрабатываем остальные div элементы
    text = text.replace('<div>', '').replace('</div>', '<br/>')
    
    # Убираем лишние <br/> в конце
    text = text.rstrip('<br/>')
    
    # Убираем пустые строки
    text = text.strip()
    
    return text


def open_pdf_file(file_path):
    """
    Открывает PDF файл в системной программе по умолчанию.
    
    Args:
        file_path (str): Путь к PDF файлу
    """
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
        description="Генератор PDF отчетов из CSV данных с использованием HTML шаблонов"
    )
    parser.add_argument(
        "--csv",
        required=True,
        help="Путь к CSV файлу с данными о товарах"
    )
    parser.add_argument(
        "--template",
        required=True,
        help="Путь к HTML шаблону"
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
    
    # Читаем HTML шаблон
    print(f"Читаем шаблон из {args.template}...")
    template_content = read_html_template(args.template)
    
    # Рендерим HTML карточки
    print("Генерируем HTML карточки...")
    html_cards = render_html_cards(df, template_content)
    
    # Создаем PDF отчет
    print(f"Создаем PDF отчет: {args.output}...")
    create_pdf_report(html_cards, args.output)
    
    print("PDF отчет успешно создан!")
    
    # Открываем PDF файл
    print("Открываем PDF файл...")
    open_pdf_file(args.output)


if __name__ == "__main__":
    main()

