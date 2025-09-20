#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Тестовый скрипт для проверки конвертации HTML в ReportLab формат
"""

import re

def convert_html_to_reportlab(html_content):
    """
    Конвертирует HTML в формат, понятный ReportLab.
    """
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

# Тестовые данные
test_html = '''<div class="product">
    <div class="title">Кофе арабика 250g</div>
    <div>Цена: 7.5 USD</div>
    <div>Количество: 10</div>
  </div>'''

print("Исходный HTML:")
print(test_html)
print("\n" + "="*50 + "\n")

converted = convert_html_to_reportlab(test_html)
print("Конвертированный текст для ReportLab:")
print(converted)
print("\n" + "="*50 + "\n")

print("Этот текст должен корректно работать в ReportLab Paragraph()")

