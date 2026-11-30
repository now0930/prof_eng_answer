"""Offline publication guard tests; real Git, disposable local remotes, fake validators."""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import publish_task as pub


class PublishTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.root = self.home / 'aider_inkling'
        self.repo = self.root / 'repo'
        self.remote = self.home / 'remote.git'
        self.repo.mkdir(parents=True)
        (self.root / 'runs').mkdir()
        self.env = patch.dict(os.environ, {'HOME': str(self.home)})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.origins = patch.object(pub, 'ORIGINS', {str(self.remote).removesuffix('.git')})
        self.origins.start()
        self.addCleanup(self.origins.stop)
        self.git('init', '-q', '-b', 'main')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.file('bot.py', 'x = 1\n')
        self.file(pub.TOOL + 'example.py', 'x = 1\n')
        self.file(pub.TOOL + 'test_workflow.sh', 'exit 0\n')
        self.git('add', '--', 'bot.py', 'tools')
        self.git('commit', '-qm', 'baseline')
        subprocess.run(['git', 'clone', '-q', '--bare', str(self.repo), str(self.remote)], check=True)
        self.git('remote', 'add', 'origin', str(self.remote))
        self.git('switch', '-qc', 'develop/aider-inkling')
        self.git('push', '-q', '-u', 'origin', 'develop/aider-inkling')
        self.head = self.git('rev-parse', 'HEAD').strip()
        python = self.home / 'hermes/validation/.venv-xdist/bin/python'
        python.parent.mkdir(parents=True)
        python.write_text('#!/bin/sh\ncase "$*" in *pytest*) test "${FAIL_TEST:-0}" != 1;; *) exit 0;; esac\n')
        python.chmod(0o700)

    def git(self, *args):
        return pub.git(self.repo, *args).decode()

    def file(self, path, content):
        p = self.repo / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)

    def invoke(self, action, kind, files, *extra):
        args = ['publish_task.py', action, '--branch', 'develop/aider-inkling',
                '--kind', kind, *(['--files', *files] if files else []), *extra]
        with patch.object(sys, 'argv', args), contextlib.redirect_stdout(io.StringIO()):
            pub.main()

    def staged(self):
        path = pub.TOOL + 'example.py'
        self.file(path, 'x = 2\n')
        self.invoke('stage', 'tool', [path])
        return path, self.git('write-tree').strip()

    def remote_head(self):
        return subprocess.check_output(['git', '--git-dir', str(self.remote), 'rev-parse',
                                        'refs/heads/develop/aider-inkling'], text=True).strip()

    def test_tool_commit_and_push(self):
        path, tree = self.staged()
        self.invoke('publish', 'tool', [path], '--reviewed-tree', tree, '--message', 'tool: fixture')
        self.assertNotEqual(self.git('rev-parse', 'HEAD').strip(), self.head)
        self.assertEqual(self.remote_head(), self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(self.git('status', '--porcelain'), '')

    def test_mixed_and_main_are_rejected(self):
        self.file('bot.py', 'x = 2\n')
        self.file(pub.TOOL + 'example.py', 'x = 3\n')
        with self.assertRaisesRegex(ValueError, 'Forbidden path'):
            self.invoke('stage', 'grading', ['bot.py', pub.TOOL + 'example.py'])
        self.assertEqual(self.git('diff', '--cached'), '')
        with self.assertRaisesRegex(ValueError, 'designated'):
            pub.inspect(self.repo, 'main', 'grading', ['bot.py'], False)

    def test_changed_tree_rejected(self):
        path, tree = self.staged()
        self.file(path, 'x = 3\n')
        self.git('add', '--', path)
        with self.assertRaisesRegex(ValueError, 'Staged tree changed'):
            self.invoke('publish', 'tool', [path], '--reviewed-tree', tree, '--message', 'test')
        self.assertEqual(self.remote_head(), self.head)

    def test_failed_test_no_commit_or_push(self):
        path, tree = self.staged()
        with patch.dict(os.environ, {'FAIL_TEST': '1'}), self.assertRaises(subprocess.CalledProcessError):
            self.invoke('publish', 'tool', [path], '--reviewed-tree', tree, '--message', 'test')
        self.assertEqual(self.git('rev-parse', 'HEAD').strip(), self.head)
        self.assertEqual(self.remote_head(), self.head)

    def test_push_failure_keeps_local_commit(self):
        path, tree = self.staged()
        hook = self.remote / 'hooks/pre-receive'
        hook.write_text('#!/bin/sh\nexit 1\n')
        hook.chmod(0o700)
        with self.assertRaises(subprocess.CalledProcessError):
            self.invoke('publish', 'tool', [path], '--reviewed-tree', tree, '--message', 'test')
        self.assertNotEqual(self.git('rev-parse', 'HEAD').strip(), self.head)
        self.assertEqual(self.remote_head(), self.head)

    def test_transport_retries_but_rejection_does_not(self):
        transient = subprocess.CalledProcessError(128,['git'],output=b'Could not resolve host')
        with patch.object(pub.time,'sleep'), patch.object(pub.subprocess,'check_output',
                side_effect=[transient,b'abc refs/heads/develop/aider-inkling']) as call:
            self.assertEqual(pub.remote_head(self.repo,'develop/aider-inkling'),'abc')
            self.assertEqual(call.call_count,2)
        with patch.object(pub.time,'sleep'), patch.object(pub.subprocess,'check_output',
                side_effect=subprocess.CalledProcessError(1,['git'],output=b'Authentication failed')) as call:
            with self.assertRaises(subprocess.CalledProcessError):
                pub.remote_head(self.repo,'develop/aider-inkling')
            self.assertEqual(call.call_count,1)

    def test_resume_push_without_duplicate_commit(self):
        path, tree = self.staged()
        hook = self.remote/'hooks/pre-receive'
        hook.write_text('#!/bin/sh\nexit 1\n')
        hook.chmod(0o700)
        with self.assertRaises(subprocess.CalledProcessError):
            self.invoke('publish','tool',[path],'--reviewed-tree',tree,'--message','fixture')
        sha = self.git('rev-parse','HEAD').strip()
        logdir = next((self.root/'runs').glob('publish_*'))
        hook.unlink()
        self.invoke('resume','tool',[],'--publication-dir',str(logdir))
        self.assertEqual(self.remote_head(),sha)
        self.assertEqual(self.git('rev-parse','HEAD').strip(),sha)
        self.invoke('resume','tool',[],'--publication-dir',str(logdir))
        self.assertEqual(self.git('rev-parse','HEAD').strip(),sha)

    def test_resume_rejects_changed_content(self):
        path, tree = self.staged()
        with patch.object(pub,'finish_push',side_effect=ValueError('interrupt')):
            with self.assertRaisesRegex(ValueError,'interrupt'):
                self.invoke('publish','tool',[path],'--reviewed-tree',tree,'--message','fixture')
        logdir = next((self.root/'runs').glob('publish_*'))
        self.file(path,'changed after commit\n')
        with self.assertRaisesRegex(ValueError,'Resume content changed'):
            self.invoke('resume','tool',[],'--publication-dir',str(logdir))
        self.assertEqual(self.remote_head(),self.head)

    def test_v6_patch_and_receipt(self):
        self.file('bot.py', 'x = 2\n')
        self.invoke('stage', 'grading', ['bot.py'])
        run = self.root / 'runs' / 'v6_fixture'
        run.mkdir()
        patch_data = pub.git(self.repo, 'diff', '--cached', '--binary', 'HEAD')
        digest = hashlib.sha256(patch_data).hexdigest()
        (run / 'final.patch').write_bytes(patch_data)
        (run / 'plan.json').write_text(json.dumps({'tasks': [{'files': ['bot.py']}]}))
        (run / 'grade_comparison.json').write_text(json.dumps({'before': {'input_sha256': 'input'},
            'after': {'input_sha256': 'input', 'dirty_diff_sha256': digest}}))
        for label in ('before', 'after'):
            (run / f'grade_{label}.log').write_text('자동 재채점 검증: PASS\n외부 API 호출: 0\n')
        (run / 'pytest_full.log').write_text('fixture\n')
        self.assertFalse(pub.validate_v6_run(self.repo, run, ['bot.py']))
        (run / 'validation_receipt.json').write_text(json.dumps({'head': self.head,
            'patch_sha256': digest, 'pytest_exit': 0}))
        self.assertTrue(pub.validate_v6_run(self.repo, run, ['bot.py']))
        inherited = b'diff --git a/tests/old.py b/tests/old.py\nfixture\n'
        combined = patch_data + inherited
        (run / 'final.patch').write_bytes(combined)
        (run / 'before.patch').write_bytes(inherited)
        with patch.object(pub, 'git', side_effect=lambda repo,*args:
                          combined if args[0]=='diff' else self.head.encode()):
            with self.assertRaisesRegex(ValueError,'Regrade patch mismatch'):
                pub.validate_v6_run(self.repo,run,['bot.py','tests/old.py'])
            (run / 'before.patch').write_bytes(inherited.replace(b'fixture',b'changed'))
            with self.assertRaisesRegex(ValueError,'Unplanned file changed'):
                pub.validate_v6_run(self.repo,run,['bot.py','tests/old.py'])
        (run / 'final.patch').write_bytes(b'not the validated patch')
        with self.assertRaisesRegex(ValueError, 'Staged patch differs'):
            pub.validate_v6_run(self.repo, run, ['bot.py'])


if __name__ == '__main__':
    unittest.main()
