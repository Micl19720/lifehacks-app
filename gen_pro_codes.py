#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Генератор кодов активации Pro-версии для «Лайфхаки для жизни».
# Код: 10-символьный токен + 6-символьная контрольная сумма.
# Приложение проверяет код по той же формуле (PRO_SECRET в MainActivity.java).
#
# Использование:
#   python3 gen_pro_codes.py          -> 5 кодов
#   python3 gen_pro_codes.py 20       -> 20 кодов
import hashlib
import secrets
import string
import sys

# ВАЖНО: секрет должен совпадать с PRO_SECRET в MainActivity.java
SECRET = "LifehacksPro2026#dsh"


def make_code():
    token = "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(10))
    sig = hashlib.sha256((SECRET + token).encode("utf-8")).hexdigest()[:6].upper()
    return token + sig


def is_valid(code):
    c = "".join(ch for ch in code.upper() if ch.isalnum())
    if len(c) != 16:
        return False
    token, sig = c[:10], c[10:]
    return hashlib.sha256((SECRET + token).encode("utf-8")).hexdigest()[:6].upper() == sig


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    print("Коды активации Pro-версии (продавай их покупателям):\n")
    for i in range(n):
        code = make_code()
        # самопроверка
        assert is_valid(code), "ошибка генерации"
        print(f"{i+1:2d}. {code}")


if __name__ == "__main__":
    main()
