import datetime as dt
import base64
import urllib.request
import urllib.error
import json
import os
import subprocess
from pathlib import Path

OWNER = 'jamaloukdach'
HUB = OWNER + '/opensource-pilot'
PROJECTS = {
    'useful-scripts': ('Small tools for everyday file management', 'Try folder_report.py on a temporary folder and document an example output.'),
    'projects': ('Desktop utilities for organizing files and finding information', 'Review offline-search and suggest a sample search for its guide.'),
    'sabili': ('A project for students in Imilchil', 'Check the homepage at phone width and report any clipped text.'),
    'ait-hdidou': ('A community website for Ait Hdidou', 'Try navigating the homepage with Tab and report where keyboard focus gets lost.'),
}

def api(path, data=None, token=None):
    env = os.environ.copy()
    if token:
        env['GH_TOKEN'] = token
    args = ['gh','api',path]
    if data is not None:
        args += ['--method','POST','--input','-']
    return json.loads(subprocess.check_output(args, env=env, text=True,
                                              input=json.dumps(data) if data else None))

def spotlight(day):
    available = []
    for name in PROJECTS:
        item = api(f'repos/{OWNER}/{name}')
        if (item['visibility'] == 'public' and not item['archived']
                and item['full_name'] == OWNER+'/'+name):
            available.append(name)
    if not available:
        raise RuntimeError('No eligible projects')
    name = available[day.toordinal() % len(available)]
    repo = OWNER+'/'+name
    commit = api(f'repos/{repo}/commits?per_page=1')[0]
    url = 'https://github.com/'+repo
    summary, task = PROJECTS[name]
    body = (f'{summary}.\n\nWant to help? {task}\n\n{url}\n\n'
            f"Latest default-branch commit ({commit['commit']['committer']['date'][:10]})"
            f"\n{url}/commit/{commit['sha']}")
    return name, body

def model_request(payload, token):
    request = urllib.request.Request(
        'https://models.github.ai/inference/chat/completions',
        data=json.dumps(payload).encode(),
        headers={'Authorization': 'Bearer ' + token,
                 'Content-Type': 'application/json',
                 'Accept': 'application/vnd.github+json',
                 'X-GitHub-Api-Version': '2022-11-28'})
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        raise RuntimeError(f'GitHub Models returned HTTP {error.code}') from None
    except json.JSONDecodeError:
        raise RuntimeError('GitHub Models returned invalid JSON') from None


def propose(name, day):
    # Generate an isolated example or small utility, never execute model output.
    token = os.getenv('MODEL_TOKEN')
    if not token:
        return
    new = day.weekday() == 4
    task = ('Create a standalone Python command line tool for students to plan study time.'
            if new else 'Write a Markdown contributor walkthrough for '+name+
            '. Give reproducible manual test steps for '+PROJECTS[name][1])
    prompt = (task+' Use only Python standard library if coding. No network, shell, '
              'file writes or secrets. Include usage and expected results. Return raw file only.')
    try:
        response = model_request({
            'model': 'openai/gpt-4.1-mini',
            'messages': [{'role': 'user', 'content': prompt}],
            'max_tokens': 1200,
            'stream': False,
        }, token)
        result = response['choices'][0]
    except (RuntimeError, OSError, KeyError, IndexError, TypeError) as error:
        reason = str(error) if isinstance(error, RuntimeError) else type(error).__name__
        print(f'::warning::AI draft skipped ({reason}). Spotlight only.')
        return
    if result['finish_reason'] != 'stop':
        raise ValueError('Incomplete proposal')
    content = result['message']['content'].strip()
    if not content:
        raise ValueError('Empty proposal')
    if new:
        content = content.removeprefix('```python').removesuffix('```').strip()
        compile(content,'study_plan.py','exec')
    path = 'examples/study_plan.py' if new else 'docs/pilot-walkthrough.md'
    Path('out',path.split('/')[-1]+'.txt').write_text(content)
    write = os.getenv('GH_AGENT_TOKEN')
    if not write or os.getenv('GITHUB_REPOSITORY') != HUB:
        return

    repo = HUB if new else OWNER+'/'+name
    root = 'repos/'+repo
    meta = api(root,token=write)
    if meta['visibility'] != 'public' or meta['full_name'] != repo:
        return
    base = meta['default_branch']
    branch = 'pilot/'+path.split('/')[-1]
    if api(root+'/git/matching-refs/heads/'+branch,token=write):
        return
    sha = api(root+'/commits/'+base,token=write)['sha']
    tree = api(root+'/git/trees/'+sha+'?recursive=1',token=write)
    if tree['truncated'] or any(x['path']==path for x in tree['tree']):
        return
    title = 'Propose '+path
    api(root+'/git/refs',{'ref':'refs/heads/'+branch,'sha':sha},write)
    subprocess.run(['gh','api',root+'/contents/'+path,'-X','PUT','--input','-'],
        env=dict(os.environ,GH_TOKEN=write),check=True,stdout=subprocess.DEVNULL,
        input=json.dumps({'message':title,'branch':branch,
                          'content':base64.b64encode(content.encode()).decode()}),text=True)
    api(root+'/pulls',{'title':title,'head':branch,'base':base,'draft':True,
        'body':'AI proposal. Review accuracy and test before merging. No generated code was executed.'},write)

def main():
    day = dt.datetime.now(dt.timezone.utc).date()
    name, body = spotlight(day)
    Path('out').mkdir(exist_ok=True)
    Path('out/post.txt').write_text(name+' — '+str(day)+'\n\n'+body)
    print(body)
    if os.getenv('GITHUB_REPOSITORY') == HUB and os.getenv('GITHUB_EVENT_NAME') == 'schedule':
        root = 'repos/'+HUB+'/issues'
        title = 'Project spotlight · '+name
        issues = api(root+'?state=all&creator=github-actions%5Bbot%5D&per_page=100')
        if not any(i['title']==title for i in issues):
            api(root,{'title':title,'body':body})
        if not any(i['title']=='Daily project board' for i in issues):
            api(root,{'title':'Daily project board','body':body})
        else:
            board = next(i for i in issues if i['title']=='Daily project board')
            if board['state']=='open' and board['body']!=body:
                subprocess.run(['gh','api',root+'/'+str(board['number']),'-X','PATCH',
                                '--input','-'],input=json.dumps({'body':body}),text=True,check=True)
    propose(name,day)

if __name__=='__main__':
    main()
