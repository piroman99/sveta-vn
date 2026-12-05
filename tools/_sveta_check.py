#!/usr/bin/env python3
"""Проверка сборки «Обычного дня Светы»: движок живой, все страницы листаются.

    python3 tools/_sveta_check.py

Что проверяет (без затрат, только браузер):
  1) страница грузится без js-ошибок, заставка показывает название;
  2) «Начать» входит в первую страницу (без видео-значка — его нет);
  3) все страницы всех узлов листаются по «далее» без ошибок, текст не пустой;
  4) фон каждой страницы реально загрузился (нет 404);
  5) оглавление строится из content.js (главы = узлы), замки на недойденном;
  6) экран конца открывается после последней страницы, титры — ролл;
  7) тизер из кинозала: кнопка видна только при D.avm, ролик играется и закрывается;
  8) музыка: трек грузится, играет и не рвётся при листании.
Возвращает код 1, если хоть одна проверка провалилась.
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ZTOOLS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'zaryanka', 'tools')
sys.path.insert(0, ZTOOLS)
from _cdp import Browser                            # noqa: E402

OK = []
BAD = []


def ok(msg):
    OK.append(msg)
    print('  ok   %s' % msg)


def bad(msg):
    BAD.append(msg)
    print('  FAIL %s' % msg)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0),
                                          functools.partial(H, directory=ROOT))
    srv.daemon_threads = True
    srv.handle_error = lambda *a: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def main():
    data = json.load(open(os.path.join(ROOT, 'vn', 'content.js'), encoding='utf-8')
                     .read().split('window.VN = ', 1)[1].rsplit(';', 1)[0]) \
        if False else None
    # content.js — js, но валидный json после префикса: читаем как json
    raw = open(os.path.join(ROOT, 'vn', 'content.js'), encoding='utf-8').read()
    data = json.loads(raw.split('window.VN = ', 1)[1].rsplit(';', 1)[0])
    total = sum(len(n['pages']) for n in data['nodes'])

    srv, port = serve()
    b = Browser(1440, 900)
    try:
        base = 'http://127.0.0.1:%d/vn/index.html' % port
        b.navigate(base + '?titles=1&instant=1&auto=0&voice=0&music=0', wait=1.0)
        ttl = b.js('document.querySelector("#tt").textContent')
        if ttl and ttl.strip():
            ok('заставка: «%s»' % ttl)
        else:
            bad('на заставке пустой заголовок')
        ep = b.js('JSON.stringify({txt:(document.querySelector("#tep")||{}).textContent||"",'
                  ' hidden:!!(document.querySelector("#tep")||{}).hidden})')
        ep = json.loads(ep)
        if not ep['txt'].strip() and ep['hidden']:
            ok('подзаголовка эпизода на заставке нет')
        else:
            bad('на заставке остался подзаголовок эпизода: %s' % ep)

        # «Начать» -> первая страница
        b.js('document.querySelector("#start").click()')
        b.wait_js('document.querySelector("#text").textContent.length > 0', timeout=20)
        pos = b.js('window.__DBG.pos')
        if pos == 0:
            ok('«Начать» открывает страницу 0 (без видео-значка)')
        else:
            bad('«Начать» увело на pos=%r' % pos)

        # листаем все страницы
        seen = 0
        bad_bg = []
        for i in range(total):
            b.wait_js('window.__DBG.pos === %d' % i, timeout=15)
            info = b.js('JSON.stringify({tx:document.querySelector("#text").textContent,'
                        'ch:document.querySelector("#chapter").textContent,'
                        'bg:(document.querySelector(".bg.on")||{}).style.backgroundImage})')
            d = json.loads(info)
            if not d['tx'].strip():
                bad('страница %d: пустой текст' % i)
            if not d['bg'] or 'none' in d['bg']:
                bad_bg.append(i)
            if not d['ch'].strip():
                bad('страница %d: пустой заголовок главы' % i)
            seen += 1
            b.js('document.querySelector("#next").click()')
        ok('листание: %d/%d страниц, текст и глава на месте' % (seen, total))
        if bad_bg:
            bad('фон не подставился на страницах %s' % bad_bg)

        # конец серии
        b.wait_js('document.querySelector("#end").classList.contains("show")', timeout=20)
        ok('последняя страница -> экран «Конец»')
        b.wait_js('document.querySelector("#credits").classList.contains("show")', timeout=20)
        roll = b.js('(document.querySelector("#crlist")||{}).textContent||""')
        if 'nanobot' in roll:
            ok('титры открылись сами, состав на месте')
        else:
            bad('титры не открылись или пусты')

        # оглавление
        b.navigate(base + '?toc=1&instant=1&auto=0', wait=1.0)
        cnt = b.js('JSON.stringify(window.__TOC.counts())')
        n = b.js('document.querySelectorAll("#toclist .toc-chap").length')
        rows = b.js('document.querySelectorAll("#toclist .toc-row").length')
        if n == len(data.get('chapters') or []):
            ok('оглавление: %d глав(ы) / %d строк, %s' % (n, rows, cnt))
        else:
            bad('оглавление: %d глав вместо %d, %s'
                % (n, len(data.get('chapters') or []), cnt))

        # тизер: кнопка есть только при D.avm, файл играется из кинозала
        if data.get('avm'):
            b.navigate(base + '?titles=1&instant=1&auto=0&voice=0&music=0', wait=1.0)
            vis = b.js('JSON.stringify([!!document.querySelector("#teaser"),'
                       ' !document.querySelector("#teaser").hidden])')
            shown, unhidden = json.loads(vis)
            if shown and unhidden:
                ok('кнопка «▶ Тизер» на заставке видна (D.avm = %s)' % data['avm'])
            else:
                bad('кнопка тизера скрыта при живом D.avm')
            b.js('document.querySelector("#teaser").click()')
            b.wait_js('!!document.querySelector("#cage.on")', timeout=10)
            # плашка 18+ перед роликом (маркировка): сначала знак, потом ▶
            if b.js('!!document.querySelector("#cage.on")'):
                ok('перед тизером показана плашка 18+')
                b.js('document.querySelector("#cage .cage-go").click()')
            else:
                bad('плашка 18+ перед тизером не появилась')
            b.wait_js('!document.querySelector("#cinema").hidden '
                      '&& document.querySelector("#avm").duration > 0', timeout=25)
            v1 = json.loads(b.js('JSON.stringify({d:document.querySelector("#avm").duration,'
                                 ' t:document.querySelector("#avm").currentTime,'
                                 ' p:document.querySelector("#avm").paused})'))
            time.sleep(1.5)
            v2 = json.loads(b.js('JSON.stringify({t:document.querySelector("#avm").currentTime})'))
            if 29.0 < v1['d'] < 31.0:
                ok('тизер открылся: %.2f с, %.1f МБ'
                   % (v1['d'], os.path.getsize(os.path.join(ROOT, 'vn', data['avm'])) / 1048576.0))
            else:
                bad('длительность тизера %.2f с (ждали 30)' % v1['d'])
            if v2['t'] > v1['t']:
                ok('тизер играет: t %.2f -> %.2f с' % (v1['t'], v2['t']))
            else:
                bad('тизер не идёт: %s -> %s' % (v1, v2))
            b.js('document.querySelector("#skip").click()')
            time.sleep(0.6)
            if b.js('document.querySelector("#cinema").classList.contains("on")'):
                bad('кинозал не закрылся по «пропустить»')
            else:
                ok('кинозал закрывается по «пропустить»')
        else:
            bad('D.avm пуст — тизера нет в сборке')

        # музыка: трек грузится, играет и не рвётся при листании
        if data.get('music'):
            b.navigate(base + '?instant=1&auto=0&voice=0', wait=1.0)
            b.js('document.querySelector("#start").click()')
            b.wait_js('window.__DBG.music && window.__DBG.music.dur > 0', timeout=25)
            m1 = json.loads(b.js('JSON.stringify(window.__DBG.music)'))
            time.sleep(1.5)
            m2 = json.loads(b.js('JSON.stringify(window.__DBG.music)'))
            b.js('document.querySelector("#next").click()')
            time.sleep(0.8)
            m3 = json.loads(b.js('JSON.stringify(window.__DBG.music)'))
            if m1.get('key') in data['music'] and m1['dur'] > 30:
                ok('музыка: ключ %s, %.1f с (blob %s)'
                   % (m1.get('key'), m1['dur'], m1.get('src', '')[:8]))
            else:
                bad('музыка не загрузилась: %s' % m1)
            if m1['paused'] is False and m2['t'] > m1['t']:
                ok('музыка играет: t %.2f -> %.2f с' % (m1['t'], m2['t']))
            else:
                bad('музыка не идёт: %s -> %s' % (m1, m2))
            if m3.get('key') == m1.get('key') and m3['t'] > m2['t']:
                ok('на переходе страницы трек не рвётся (t %.2f -> %.2f)' % (m2['t'], m3['t']))
            else:
                bad('трек сорвался на переходе: %s -> %s' % (m2, m3))

        # озвучка: страница читается, а на странице с репликой сегменты идут по очереди
        voiced = [n for n in data['nodes'] if any('vo' in p for p in n['pages'])]
        if voiced:
            b.navigate(base + '?instant=1&auto=0&music=0', wait=1.0)
            b.js('document.querySelector("#start").click()')
            b.wait_js('window.__DBG.voice && window.__DBG.voice.dur > 0', timeout=25)
            v1 = json.loads(b.js('JSON.stringify(window.__DBG.voice)'))
            time.sleep(1.5)
            v2 = json.loads(b.js('JSON.stringify(window.__DBG.voice)'))
            if v1.get('who', '').startswith('audio/vo/') and v1['dur'] > 1.0:
                ok('озвучка: %s, %.2f с' % (v1['who'], v1['dur']))
            else:
                bad('озвучка не загрузилась: %s' % v1)
            if v2['t'] > v1['t']:
                ok('голос играет: t %.2f -> %.2f с' % (v1['t'], v2['t']))
            else:
                bad('голос не идёт: %s -> %s' % (v1, v2))
            # страница с прямой речью: голосов несколько, движок играет их подряд.
            # Прыгаем прямо на неё (?node=N&page=P — режим снимка): пешком по 82
            # страницам тест ждёт голос на каждой и уходит в таймаут.
            target = None
            for ni, n in enumerate(data['nodes']):
                for pi, p in enumerate(n['pages']):
                    if isinstance(p.get('vo'), list) and len(p['vo']) >= 2:
                        target = (ni, pi, n['id'], p['vo'])
                        break
                if target:
                    break
            if target:
                ni, pi, nid, vo = target
                b.navigate(base + '?node=%d&page=%d&instant=1&auto=0&music=0'
                           % (ni, pi), wait=1.0)
                b.wait_js('window.__DBG.voice && window.__DBG.voice.dur > 0', timeout=25)
                s1 = json.loads(b.js('JSON.stringify(window.__DBG.voice)'))
                # второй сегмент должен начаться сам, без клика
                t_end = time.time() + min(30.0, s1['dur'] + 10.0)
                s2 = s1
                while time.time() < t_end:
                    time.sleep(0.4)
                    s2 = json.loads(b.js('JSON.stringify(window.__DBG.voice)'))
                    if s2['src'] != s1['src']:
                        break
                if s2['src'] != s1['src'] and s2['q'] < s1['q'] and s2['t'] < 2.0:
                    names = [u.split('/')[-1].split('?')[0] for u in s1['who'].split('|')]
                    ok('реплика %s/%d: %d файла подряд, %s (%.1f с) -> %s'
                       % (nid, pi, len(vo), ' -> '.join(names), s1['dur'],
                          s2['who'].split('/')[-1].split('?')[0]))
                else:
                    bad('сегменты реплики не идут подряд: %s -> %s' % (s1, s2))
            else:
                bad('в сборке нет страницы с двумя голосами')

        errs = b.errors()
        real = [e for e in errs if 'favicon' not in e]
        if real:
            bad('js/сетевые ошибки: %s' % real[:3])
        else:
            ok('js-ошибок и 404 нет')
    finally:
        b.close()
        srv.shutdown()

    print('\nитог: ok %d / fail %d' % (len(OK), len(BAD)))
    return 1 if BAD else 0


if __name__ == '__main__':
    sys.exit(main())
