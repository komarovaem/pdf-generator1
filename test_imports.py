#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Тестовый скрипт для проверки импортов
"""

try:
    import pandas as pd
    print("✓ pandas импортирован успешно")
except ImportError as e:
    print(f"✗ Ошибка импорта pandas: {e}")

try:
    import jinja2
    print("✓ jinja2 импортирован успешно")
except ImportError as e:
    print(f"✗ Ошибка импорта jinja2: {e}")

try:
    import reportlab
    print("✓ reportlab импортирован успешно")
except ImportError as e:
    print(f"✗ Ошибка импорта reportlab: {e}")

print("\nДля установки зависимостей выполните:")
print("pip install pandas reportlab jinja2")


