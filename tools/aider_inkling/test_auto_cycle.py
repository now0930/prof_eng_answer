import unittest
import os
import subprocess
from unittest.mock import patch
from pathlib import Path
import tempfile
import auto_cycle as a

class CycleTests(unittest.TestCase):
    def test_single_model_json_with_cli_preamble(self):
        for text in ('{"review":"PASS"}', 'Inspecting source.\n{"review":"PASS"}',
                     '```json\n{"review":"PASS"}\n```'):
            self.assertEqual(a.parse_model_json(text), {'review':'PASS'})
        for text in ('{"review":"HOLD"}\n{"review":"PASS"}', 'no result',
                     '{"review":"PASS"} trailing explanation'):
            with self.assertRaises(a.json.JSONDecodeError):
                a.parse_model_json(text)

    def test_original_answer_restored_even_after_unexpected_change(self):
        with tempfile.TemporaryDirectory() as d:
            job=Path(d); answer=job/'answer.txt'
            answer.write_bytes(b'unexpected')
            with self.assertRaisesRegex(ValueError,'original restored'):
                a.restore_answer(answer,b'original',b'synthetic',job)
            self.assertEqual(answer.read_bytes(),b'original')
            self.assertEqual((job/'answer_unexpected.local').read_bytes(),b'unexpected')
            answer.unlink()
            with self.assertRaisesRegex(ValueError,'original restored'):
                a.restore_answer(answer,b'original',b'synthetic',job)
            self.assertEqual(answer.read_bytes(),b'original')

    def test_launcher_waits_and_returns_job_failure(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            launcher=root/'start-auto-cycle.sh'
            launcher.write_bytes(Path(__file__).with_name('start-auto-cycle.sh').read_bytes())
            fake=root/'systemd-run'
            fake.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$CAPTURE_ARGS"\nexit 23\n')
            fake.chmod(0o700)
            capture=root/'args.txt'
            result=subprocess.run(['bash',str(launcher),'tool'],capture_output=True,
                env={**os.environ,'PATH':str(root)+os.pathsep+os.environ['PATH'],
                     'CAPTURE_ARGS':str(capture)})
            self.assertEqual(result.returncode,23)
            self.assertIn('--wait',capture.read_text().splitlines())

    def test_normalize_plan(self):
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            (repo/'sample.py').write_text('x=1\n\ny=0\n')
            edit = {'search':'x=1\n\n','replace':'x=2\n\n'}
            plan = {'tasks':[{'files':['sample.py'],'edits':[edit]}]}
            self.assertEqual(a.normalize_plan(plan,repo),1)
            self.assertEqual(edit,{'search':'x=1\n','replace':'x=2\n'})
            edit.update(search='x=1\n\n',replace='x=2\n\n\n')
            with self.assertRaisesRegex(ValueError,'Normalization changes output'):
                a.normalize_plan(plan,repo)

    def test_reuse_plan_skips_model(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            prior = root/'runs/previous'
            prior.mkdir(parents=True)
            original = root/'runs/20261129_091247_037983'
            original.mkdir()
            job = root/'runs/new'
            job.mkdir()
            (root/'repo/tests').mkdir(parents=True)
            (root/'repo/bot.py').write_text('x=1\n')
            (root/'repo/tests/test_final_formatter_feedback_boundary.py').write_text('x=1\n')
            (root/'test_answers').mkdir()
            answer = root/'test_answers/feedback_control.txt'
            answer.write_bytes(b'original')
            (root/'runs/synthetic_ceiling_answer_F03.txt').write_bytes(b'synthetic')
            (prior/'before.patch').write_bytes(b'patch')
            (original/'final.patch').write_bytes(b'patch')
            plan = {'schema_version':'inkling_plan_v6','tasks':[
                {'files':[f],'edits':[{'search':'x=1\n','replace':'x=2\n'}]}
                for f in a.F03]}
            saved = prior/'plan.json'
            saved.write_text(a.json.dumps(plan))
            def git(*args):
                return b'patch' if args[0]=='diff' else b'head'
            with patch.object(a,'ROOT',root), patch.object(a.pub,'inspect',return_value=True),                  patch.object(a,'git',side_effect=git), patch.object(a,'copy_context'),                  patch.object(a,'model') as model,                  patch.object(a,'run',side_effect=ValueError('stop after plan')) as run:
                with self.assertRaisesRegex(ValueError,'stop after plan'):
                    a.repair_f03('develop/aider-inkling',job,saved)
                model.assert_not_called()
                run.assert_called_once()
            self.assertEqual(answer.read_bytes(),b'original')
            self.assertEqual(a.json.loads((job/'plan.normalized.json').read_text()),plan)

    def test_review_hold(self):
        with self.assertRaisesRegex(ValueError,'HOLD'):
            a.clean_review({'review':'HOLD','commit_message':'no'})
    def test_review_pass(self):
        self.assertEqual(a.clean_review({'review':'PASS','commit_message':'fix: sample'}),'fix: sample')
    def test_no_message(self):
        with self.assertRaises(ValueError):
            a.clean_review({'review':'PASS'})
    def test_failed_phase_stops_tool(self):
        with tempfile.TemporaryDirectory() as d, patch.object(a,'ROOT',Path(d)), \
             patch.object(a,'git',side_effect=[b'develop/aider-inkling\n', b'sha\n']), \
             patch.object(a.pub,'remote_head',return_value='sha'), \
             patch.object(a,'repair_with_retry',side_effect=ValueError('test hold')), \
             patch.object(a,'tool_task') as tool, patch('sys.argv',['auto_cycle.py','both']):
            with self.assertRaisesRegex(ValueError,'test hold'):
                a.main()
            tool.assert_not_called()
            self.assertIn('HOLD',next(Path(d).glob('runs/*/status.json')).read_text())

    def test_repair_retries_current_source_and_stops_at_limit(self):
        with tempfile.TemporaryDirectory() as d, patch.object(a,'git',return_value=b'head'), \
             patch.object(a.pub,'inspect',return_value=True), \
             patch.object(a,'repair_f03',side_effect=[a.RepairFailure('failed'), None]) as repair:
            a.repair_with_retry('develop/aider-inkling',Path(d),Path('saved'))
            self.assertEqual(repair.call_count,2)
            self.assertEqual(repair.call_args_list[0].args[2:],(Path('saved'),1))
            self.assertEqual(repair.call_args_list[1].args[2:],(None,2))
        with tempfile.TemporaryDirectory() as d, patch.object(a,'git',return_value=b'head'), \
             patch.object(a.pub,'inspect',return_value=True), \
             patch.object(a,'repair_f03',side_effect=a.RepairFailure('failed')) as repair:
            with self.assertRaises(a.RepairFailure):
                a.repair_with_retry('develop/aider-inkling',Path(d))
            self.assertEqual(repair.call_count,3)

    def test_review_hold_never_retries_repair(self):
        with tempfile.TemporaryDirectory() as d, \
             patch.object(a,'git',return_value=b'head'), \
             patch.object(a,'repair_f03',side_effect=ValueError('AI review HOLD')) as repair:
            with self.assertRaisesRegex(ValueError,'HOLD'):
                a.repair_with_retry('develop/aider-inkling',Path(d))
            self.assertEqual(repair.call_count,1)

if __name__=='__main__': unittest.main()
