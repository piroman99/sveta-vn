#!/usr/bin/env python3
"""Текущее время: локальное (ноутбук, МСК) и UTC."""
import datetime
import time

now = datetime.datetime.now()
utc = datetime.datetime.now(datetime.timezone.utc)
print('локально: %s  tz=%s' % (now.strftime('%Y-%m-%d %H:%M:%S'), time.tzname))
print('UTC:      %s' % utc.strftime('%Y-%m-%d %H:%M:%S'))
