#!/usr/bin/env python3
"""Коммит всего дерева с сообщением из файла @.commitmsg.tmp (проверяет результат)."""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MSG = os.path.join(ROOT, '@.commitmsg.tmp')

env = dict(os.environ)
env['GIT_AUTHOR_NAME'] = env['GIT_COMMITTER_NAME'] = 'nanobot'
env['GIT_AUTHOR_EMAIL'] = env['GIT_COMMITTER_EMAIL'] = 'nanobot@ivan-X99.local'


def git(*args):
    p = subprocess.run(('git',) + args, cwd=ROOT, env=env,
                       capture_output=True, text=True)
    out = (p.stdout + p.stderr).strip()
    if out:
        print(out)
    if p.returncode:
        raise SystemExit('rc=%d: git %s' % (p.returncode, ' '.join(args)))
    return p.stdout


msg = open(MSG, encoding='utf-8').read().strip()
git('add', '-A')
git('commit', '-q', '-F', MSG)
head = git('log', '--format=%h %s', '-1').strip()
print('HEAD:', head)
if not head.split(' ', 1)[1].startswith(msg.splitlines()[0][:40]):
    raise SystemExit('сообщение не совпало с файлом!')
print('status:')
print(git('status', '--short') or '  (чисто)')
