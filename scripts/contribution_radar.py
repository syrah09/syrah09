"""Render the profile radar from GitHub's rolling contribution collection."""
import json
import math
import os
import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

FIELDS = {
    'Commits': 'totalCommitContributions',
    'Issues': 'totalIssueContributions',
    'Pull requests': 'totalPullRequestContributions',
    'Reviews': 'totalPullRequestReviewContributions',
    'Repos created': 'totalRepositoryContributions',
}


def render(stats, date):
    values = [stats[key] for key in FIELDS.values()]
    if not all(type(v) is int and v >= 0 for v in values):
        raise ValueError('Expected nonnegative GitHub counts')
    scale = math.log1p(max(1, *values))

    def point(i, radius):
        angle = math.tau * i / len(values)
        return f'{240 + radius * math.sin(angle):.1f},{150 - radius * math.cos(angle):.1f}'

    def polygon(radii):
        return ' '.join(point(i, radius) for i, radius in enumerate(radii))

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 310" width="480" height="310">',
           '<rect x="1" y="1" width="478" height="308" rx="14" fill="#21192E" stroke="#514268"/>',
           '<g font-family="Arial,sans-serif" fill="#E6DCF6" text-anchor="middle">',
           '<text x="18" y="24" text-anchor="start" font-size="13" font-weight="bold">Past year</text>']
    for r in (20, 40, 60, 80):
        svg.append(f'<polygon points="{polygon([r]*5)}" fill="none" stroke="#514268"/>')
    for i, (label, value) in enumerate(zip(FIELDS, values)):
        x, y = point(i, 80).split(',')
        lx, ly = point(i, 122).split(',')
        svg.extend([f'<line x1="240" y1="150" x2="{x}" y2="{y}" stroke="#514268"/>',
                    f'<text x="{lx}" y="{ly}" font-size="13">{label}</text>',
                    f'<text x="{lx}" y="{float(ly)+18}" font-size="15" fill="#C0C8FF">{value}</text>'])
    shape = polygon([80 * math.log1p(v) / scale for v in values])
    svg.append(f'<polygon points="{shape}" fill="#A6A7F7" fill-opacity=".22" stroke="#B9AEFF" stroke-width="2"/>')
    svg.append(f'<text x="240" y="292" font-size="11" fill="#BDB0D1">Log scale · {date} · Manila</text></g></svg>')
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    query = 'query($login:String!){user(login:$login){contributionsCollection{' + ' '.join(FIELDS.values()) + '}}}'
    raw = subprocess.check_output(['gh', 'api', 'graphql', '-f', 'query=' + query,
                                   '-f', 'login=' + os.environ['GITHUB_REPOSITORY_OWNER']])
    stats = json.loads(raw)['data']['user']['contributionsCollection']
    today = datetime.now(ZoneInfo('Asia/Manila')).date()
    Path('assets/contribution-radar.svg').write_text(render(stats, today), encoding='utf-8')
