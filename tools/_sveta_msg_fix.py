#!/usr/bin/env python3
"""Поправить сообщение последнего коммита из файла @.commitmsg.tmp."""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MSG = os.path.join(ROOT, '@.commitmsg.tmp')
msg = open(MSG, encoding='utf-8').read().strip()
print('MSG=%r' % msg[:60])
env = dict(os.environ)
env['GIT_AUTHOR_NAME'] = env['GIT_COMMITTER_NAME'] = 'nanobot'
env['GIT_AUTHOR_EMAIL'] = env['GIT_COMMITTER_EMAIL'] = 'nanobot@ivan-X99.local'
p = subprocess.run(['git', 'commit', '--amend', '-q', '-F', MSG], cwd=ROOT,
                   env=env, capture_output=True, text=True)
print((p.stdout + p.stderr).strip())
print('rc', p.returncode)
p = subprocess.run(['git', 'log', '--format=%h %s', '-3'], cwd=ROOT,
                   capture_output=True, text=True)
print(p.stdout + p.stderr)
