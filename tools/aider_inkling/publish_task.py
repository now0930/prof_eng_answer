"""Publish one reviewed V6 task from the isolated checkout, never main."""
import argparse
import hashlib
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from datetime import datetime

TOOL = 'tools/aider_inkling/'
BRANCH = re.compile(r'develop/aider-inkling(?:-[0-9]+)?\Z')
ORIGINS = {'https://github.com/now0930/prof_eng_answer',
           'git@github.com:now0930/prof_eng_answer',
           'ssh://git@github.com/now0930/prof_eng_answer'}
GRADING = ('grading/', 'tests/', 'scripts/', 'rubrics/', 'master_topic_packs/',
           'schemas/', 'calibration/', 'ontology/')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def allowed(path, kind):
    p = Path(path)
    if kind == 'tool' and path in {TOOL + '.gitignore', TOOL + '.aider.model.settings.yml'}:
        return True
    if (p.is_absolute() or '..' in p.parts or p.as_posix() != path
            or any(x.startswith('.') for x in p.parts)
            or p.suffix not in {'.py', '.sh', '.md', '.json', '.yaml', '.yml', '.toml', '.csv'}):
        return False
    if kind == 'tool':
        return path.startswith(TOOL) and len(p.parts) == 3
    return path in {'bot.py', 'grading_agents.py'} or path.startswith(GRADING)


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])


def rows(repo):
    return {os.fsdecode(x[3:]): x[:2].decode('ascii') for x in git(
        repo, 'status', '--porcelain=v1', '-z', '--untracked-files=all',
        '--no-renames').split(b'\0') if x}


def inspect(repo, branch, kind, files, staged):
    require(BRANCH.fullmatch(branch), 'Only designated development branches are allowed')
    require(git(repo, 'branch', '--show-current').decode().strip() == branch,
            'Wrong branch or detached HEAD')
    changes = rows(repo)
    require(files and len(files) == len(set(files)) and set(changes) == set(files),
            'Changed paths must exactly match the explicit file list')
    for f, status in changes.items():
        require(allowed(f, kind) and (repo / f).is_file() and not (repo / f).is_symlink()
                and (repo / f).resolve().is_relative_to(repo), f'Forbidden path: {f}')
        require(status in ({'M ', 'A '} if staged else {' M', '??'}),
                f'Unexpected index/worktree status {status}: {f}')
    for args in [('remote', 'get-url', '--all', 'origin'),
                 ('remote', 'get-url', '--push', '--all', 'origin')]:
        urls = git(repo, *args).decode().splitlines()
        require(len(urls) == 1 and urls[0].removesuffix('.git') in ORIGINS,
                'Unexpected origin URL')
    return git(repo, 'rev-parse', 'HEAD').decode().strip()


def validate_v6_run(repo, run_dir, files):
    run = run_dir.resolve()
    require(run.is_relative_to((repo.parent / 'runs').resolve()), 'Use a local V6 run directory')
    patch = git(repo, 'diff', '--cached', '--binary', 'HEAD')
    require(patch == (run / 'final.patch').read_bytes(), 'Staged patch differs from V6 final patch')
    plan = json.loads((run / 'plan.json').read_text())
    planned = {f for t in plan['tasks'] for f in t['files']}
    require(planned and planned <= set(files), 'V6 plan scope mismatch')
    if planned != set(files):
        # A resumed plan can edit only part of an existing, fully validated patch.
        # Any file outside the plan must be byte-identical to its pre-run patch.
        before = (run / 'before.patch').read_bytes()
        def section(data, path):
            require(re.fullmatch(r'[A-Za-z0-9_./-]+', path), 'Unsupported inherited path')
            marker = f'diff --git a/{path} b/{path}\n'.encode()
            blocks = [b'diff --git ' + part for part in data.split(b'diff --git ')[1:]]
            matches = [block for block in blocks if block.startswith(marker)]
            require(len(matches) == 1, 'Missing or ambiguous inherited patch')
            return matches[0]
        for path in set(files) - planned:
            require(section(before, path) == section(patch, path),
                    'Unplanned file changed during V6 run')
    grades = json.loads((run / 'grade_comparison.json').read_text())
    require(grades['before']['input_sha256'] == grades['after']['input_sha256'], 'Answer hash changed')
    require(grades['after']['dirty_diff_sha256'] == hashlib.sha256(patch).hexdigest(), 'Regrade patch mismatch')
    for label in ('before', 'after'):
        output = (run / f'grade_{label}.log').read_text()
        require('자동 재채점 검증: PASS' in output and '외부 API 호출: 0' in output,
                f'Regrade did not pass offline: {label}')
    require((run / 'pytest_full.log').is_file(), 'V6 regression log missing')
    receipt = run / 'validation_receipt.json'
    if not receipt.is_file():
        return False  # Legacy run: repeat full regression on current HEAD.
    evidence = json.loads(receipt.read_text())
    return (evidence.get('head') == git(repo, 'rev-parse', 'HEAD').decode().strip()
            and evidence.get('patch_sha256') == hashlib.sha256(patch).hexdigest()
            and evidence.get('pytest_exit') == 0)



RETRY_ATTEMPTS = 3
TRANSIENT = ('could not resolve', 'temporary failure', 'connection timed out',
             'connection reset', 'connection refused', 'remote end hung up',
             'http 502', 'http 503', 'http 504', 'tls connection', 'network is unreachable')


def retry_network(operation):
    """Retry transport failures only; never retry rejected history or authorization."""
    for attempt in range(1, RETRY_ATTEMPTS + 1):
        try:
            return operation()
        except subprocess.CalledProcessError as exc:
            output = exc.output or b''
            if isinstance(output, bytes):
                output = output.decode(errors='replace')
            if attempt == RETRY_ATTEMPTS or not any(t in output.lower() for t in TRANSIENT):
                raise
            print(f'RETRY transport {attempt}/{RETRY_ATTEMPTS}', flush=True)
            time.sleep(attempt * 2)


def remote_head(repo, branch):
    rows = retry_network(lambda: subprocess.check_output(
        ['git', '-C', str(repo), 'ls-remote', '--heads', 'origin', 'refs/heads/' + branch],
        stderr=subprocess.STDOUT, env={**os.environ, 'GIT_TERMINAL_PROMPT': '0'})).split()
    return rows[0].decode() if rows else None


def publication_env():
    env = {k: v for k, v in os.environ.items() if not (k.startswith('VALIDATION_') or k in {
        'GEMINI_API_KEY', 'GOOGLE_API_KEY', 'GOOGLE_GENERATIVE_AI_API_KEY', 'CLOVA_API_KEY',
        'CLOVA_APIGW_API_KEY', 'OPENAI_API_KEY', 'ANTHROPIC_API_KEY'})}
    env.update(VALIDATION_LIVE_API='0', QUALITATIVE_DE_MODE='off', PROMOTE_GENERATED='0',
               RUN_SMOKE_TOPIC_PACKS='0', GIT_TERMINAL_PROMPT='0')
    return env


def finish_push(repo, logdir, env):
    state = json.loads((logdir / 'pending_push.json').read_text())
    branch, sha = state['branch'], state['sha']
    require(BRANCH.fullmatch(branch), 'Invalid resume branch')
    require(git(repo, 'branch', '--show-current').decode().strip() == branch
            and git(repo, 'rev-parse', 'HEAD').decode().strip() == sha
            and git(repo, 'rev-parse', 'HEAD^').decode().strip() == state['parent']
            and git(repo, 'rev-parse', 'HEAD^{tree}').decode().strip() == state['tree']
            and not rows(repo), 'Resume content changed')
    for mode in ([], ['--push']):
        urls = git(repo, 'remote', 'get-url', *mode, '--all', 'origin').decode().splitlines()
        require(len(urls) == 1 and urls[0].removesuffix('.git') in ORIGINS, 'Unexpected origin URL')
    require(remote_head(repo, branch) in {state['parent'], sha}, 'Remote moved; no push')
    python = Path.home() / 'hermes/validation/.venv-xdist/bin/python'
    # These guards must also pass when resuming after a post-commit failure.
    command(repo, logdir, 'grading_guard', [python, '-B', 'scripts/check_existing_grading_contract.py',
            '--base', state['main'], '--topic-checks'], env)
    command(repo, logdir, 'private_tree', [python, '-B', 'scripts/check_private_paths.py', '--tree', sha], env)
    retry_network(lambda: command(repo, logdir, 'push', ['git', 'push', '--no-follow-tags',
                  '--recurse-submodules=no', 'origin', sha + ':refs/heads/' + branch], env))
    require(remote_head(repo, branch) == sha, 'Remote publication not verified')
    (logdir / 'published.txt').write_text(f'{branch} {sha}\n')
    print(f'PUBLISHED {branch} {sha}', flush=True)


def command(repo, logdir, name, args, env):
    with (logdir / (name + '.log')).open('w') as out:
        result = subprocess.run(list(map(str, args)), cwd=repo, env=env, stdout=out,
                       stderr=subprocess.STDOUT)
    if result.returncode:
        raise subprocess.CalledProcessError(result.returncode, list(map(str, args)),
                                            output=(logdir / (name + '.log')).read_bytes())
    print(f'PASS {name}', flush=True)


def main():
    root = Path.home() / "aider_inkling"
    with (root / ".develop.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        execute()


def execute():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['stage', 'publish', 'resume'])
    parser.add_argument('--branch', required=True)
    parser.add_argument('--kind', choices=['grading', 'tool'], required=True)
    parser.add_argument('--files', nargs='+', default=[])
    parser.add_argument('--publication-dir', type=Path)
    parser.add_argument('--reviewed-tree')
    parser.add_argument('--message')
    parser.add_argument('--run-dir', type=Path)
    args = parser.parse_args()
    repo = (Path.home() / 'aider_inkling/repo').resolve()
    require(Path(os.fsdecode(git(repo, 'rev-parse', '--show-toplevel')).strip()).resolve() == repo,
            'Not the isolated grading checkout')
    if args.action == 'resume':
        logdir = args.publication_dir.resolve() if args.publication_dir else None
        require(logdir is not None and logdir.parent == (repo.parent / 'runs').resolve()
                and logdir.name.startswith('publish_'), 'Invalid publication directory')
        state = json.loads((logdir / 'pending_push.json').read_text())
        require(state['branch'] == args.branch, 'Resume branch mismatch')
        finish_push(repo, logdir, publication_env())
        return
    head = inspect(repo, args.branch, args.kind, args.files, args.action == 'publish')
    if args.action == 'stage':
        git(repo, '--literal-pathspecs', 'add', '--', *args.files)
        git(repo, 'diff', '--cached', '--check')
        print('REVIEW_TREE=' + git(repo, 'write-tree').decode().strip())
        print('Review git diff --cached and all outgoing content before publish.')
        return

    require(args.message and args.reviewed_tree, 'AI review summary and reviewed tree required')
    require(git(repo, 'write-tree').decode().strip() == args.reviewed_tree, 'Staged tree changed')
    reuse_pytest = False
    if args.kind == 'grading':
        require(args.run_dir is not None, 'Grading publication requires a completed V6 run')
        reuse_pytest = validate_v6_run(repo, args.run_dir, args.files)
    logdir = repo.parent / 'runs' / ('publish_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    logdir.mkdir(mode=0o700, parents=True)
    print(f'Publication logs: {logdir}', flush=True)
    env = publication_env()
    python = Path.home() / 'hermes/validation/.venv-xdist/bin/python'
    require(python.is_file(), 'Validation Python missing')
    env['PATH'] = str(python.parent) + os.pathsep + env.get('PATH', '')
    run = lambda name, cmd: command(repo, logdir, name, cmd, env)
    retry_network(lambda: run('fetch', ['git', 'fetch', 'origin']))
    remote_sha = remote_head(repo, args.branch)
    main = git(repo, 'rev-parse', 'origin/main').decode().strip()
    require(remote_sha == head or (remote_sha is None and head == main),
            'Unpublished local history or remote moved; review before retry')
    run('base', ['git', 'merge-base', '--is-ancestor', main, head])
    run('private_paths', [python, '-B', 'scripts/check_private_paths.py'])
    run('diff_check', ['git', 'diff', '--cached', '--check'])
    if args.kind == 'tool':
        run('tool_workflow', ['bash', TOOL + 'test_workflow.sh'])
        run('tool_unit', [python, '-B', '-m', 'unittest', 'discover', '-s', TOOL, '-p', 'test_*.py'])
    else:
        run('release', ['bash', 'scripts/validate_release.sh'])
        run('rubric_validate', [python, '-B', 'scripts/rubric_manager.py', 'validate-all'])
    if reuse_pytest:
        (logdir / 'pytest_reused.txt').write_text(str(args.run_dir.resolve()) + '\n')
        print('PASS full pytest reused for identical HEAD and patch', flush=True)
    else:
        run('pytest_full', [python, '-m', 'pytest', '-n', '6', '--dist', 'loadfile', '-q'])
    require(inspect(repo, args.branch, args.kind, args.files, True) == head
            and git(repo, 'write-tree').decode().strip() == args.reviewed_tree,
            'Validated content changed')
    run('commit', ['git', 'commit', '-m', args.message])
    sha = git(repo, 'rev-parse', 'HEAD').decode().strip()
    require(git(repo, 'rev-parse', 'HEAD^').decode().strip() == head
            and git(repo, 'rev-parse', 'HEAD^{tree}').decode().strip() == args.reviewed_tree
            and not rows(repo), 'Unexpected commit or dirty worktree; no push')
    (logdir / 'commit_sha.txt').write_text(sha + '\n')
    (logdir / 'pending_push.json').write_text(json.dumps({
        'branch': args.branch, 'sha': sha, 'parent': head, 'tree': args.reviewed_tree, 'main': main,
    }, indent=2))
    finish_push(repo, logdir, env)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        sys.exit(f'Publication stopped: {exc}')
