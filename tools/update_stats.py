#!/usr/bin/env python3
"""Recount the public GitHub numbers into ../stats.json.

Uses the GitHub search API through the `gh` CLI. Every query carries is:public
(or filters on .private), so private repositories are never counted or named.
Run tools/abstract.py afterwards to redraw the figure.
"""
import datetime, json, os, subprocess, time

USER = 'shangshanzhizhe'
HERE = os.path.dirname(os.path.abspath(__file__))

def count(kind, query):
    out = subprocess.check_output(['gh', 'api', '-X', 'GET', 'search/' + kind, '-f', 'q=' + query, '-f', 'per_page=1', '--jq', '.total_count'])
    time.sleep(2)  # the search API allows only a few requests a minute
    return int(out)

def stars():
    out = subprocess.check_output(['gh', 'api', '-X', 'GET', 'search/repositories', '-f', 'q=user:%s is:public fork:false' % USER,
                                   '-f', 'per_page=100', '--jq', '[.items[] | select(.private | not) | .stargazers_count] | add'])
    return int(out)

stats = {
    'as_of': datetime.date.today().isoformat(),
    'pull_requests': count('issues', 'author:%s type:pr is:public' % USER),
    'pull_requests_merged': count('issues', 'author:%s type:pr is:merged is:public' % USER),
    'commits': count('commits', 'author:%s is:public' % USER),
    'stars': stars(),
    'issues': count('issues', 'author:%s type:issue is:public' % USER),
}
json.dump(stats, open(os.path.join(HERE, '..', 'stats.json'), 'w'), indent=2)
print(json.dumps(stats, indent=2))
