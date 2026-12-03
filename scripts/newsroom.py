#!/usr/bin/env python3
"""Sync committed newsroom HTML and JSON-LD. No deploy-time or browser dependency."""
import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://luckydomains.io'
NEWS = ORIGIN + '/news/'
ORG = ORIGIN + '/#organization'
PERSON = 'https://kenashe.ai/#ken-ashe'
GROUPS = ('coverage', 'thoughtLeadership', 'releases')


def ref(value):
    return {'@id': value}


def replace(body, name, content):
    start, end = f'<!-- newsroom:{name}:start -->', f'<!-- newsroom:{name}:end -->'
    if body.count(start) != 1 or body.count(end) != 1:
        raise ValueError(f'Expected exactly one block for {name}')
    return re.sub(re.escape(start) + '.*?' + re.escape(end),
                  lambda _: f'{start}\n{content}\n{end}', body, flags=re.S)


def update(path, blocks, check):
    path = ROOT / path
    original = path.read_text(encoding='utf-8')
    generated = original
    for name, content in blocks.items():
        generated = replace(generated, name, content)
    if original != generated:
        if check:
            raise SystemExit(f'{path.relative_to(ROOT)} is stale: run python3 scripts/newsroom.py')
        path.write_text(generated, encoding='utf-8')


def rows(entries):
    result = []
    for item in entries:
        day = date.fromisoformat(item['date'][:10])
        display = f'{day:%B} {day.day}, {day.year}'
        row_class = ' class="news-feature"' if item.get('featured') else ''
        result.append(f'''<li{row_class}>
<p class="news-meta">{escape(item['publication'])} <span aria-hidden="true">·</span> <time datetime="{escape(item['date'])}">{display}</time> <span aria-hidden="true">·</span> {escape(item['classification'])}</p>
<h3><a href="{escape(item['url'])}">{escape(item['title'])}</a></h3>
<p>{escape(item['description'])}</p>
</li>''')
    return '<ul class="pubs news-rows">\n' + '\n'.join(result) + '\n</ul>'


def schema(data, description):
    breadcrumb = NEWS + '#breadcrumb'
    subjects = {'company': [], 'founder': []}
    lists = []
    for group, fragment in zip(GROUPS, ('coverage', 'thought-leadership', 'company-news')):
        elements = []
        for i, entry in enumerate(data[group], 1):
            if group == 'releases':
                item = ref(ORIGIN + entry['url'] + '#article')
                item['url'] = ORIGIN + entry['url']
                item['headline'] = entry['title']
                item['@type'] = 'NewsArticle'
                item['datePublished'] = entry['date']
            else:
                item = {'@type': 'CreativeWork', '@id': entry['url'], 'url': entry['url'],
                        'headline': entry['title'], 'datePublished': entry['date'],
                        'description': entry['description'],
                        'publisher': {'@type': 'Organization', 'name': entry.get('publisher', entry['publication'])}}
                if 'credit' in entry:
                    item[entry['credit']] = ref(PERSON)
                for subject in entry.get('subjects', []):
                    subjects[subject].append(ref(entry['url']))
            elements.append({'@type': 'ListItem', 'position': i, 'item': item})
        lists.append({'@type': 'ItemList', '@id': NEWS + '#' + fragment,
                      'numberOfItems': len(elements), 'itemListOrder': 'https://schema.org/ItemListOrderDescending',
                      'itemListElement': elements})
    graph = [
        {'@type': 'CollectionPage', '@id': NEWS + '#page', 'url': NEWS, 'name': 'News & Media',
         'description': description, 'inLanguage': 'en-US', 'isPartOf': ref(ORIGIN + '/#website'),
         'about': [ref(ORG), ref(PERSON)], 'breadcrumb': ref(breadcrumb), 'mainEntity': lists},
        {'@type': 'BreadcrumbList', '@id': breadcrumb, 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': ORIGIN + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'News & Media', 'item': NEWS}]},
        {'@type': 'Organization', **ref(ORG), 'subjectOf': subjects['company']},
        {'@type': 'Person', **ref(PERSON), 'subjectOf': subjects['founder']},
    ]
    text = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=2)
    return '<script type="application/ld+json">\n' + text.replace('<', '\\u003c') + '\n</script>'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    data = json.loads((ROOT / 'news/entries.json').read_text(encoding='utf-8'))
    seen = set()
    for group in GROUPS:
        data[group].sort(key=lambda item: item['date'][:10], reverse=True)
        for entry in data[group]:
            url = entry['url']
            if url in seen:
                raise ValueError(f'Duplicate newsroom URL: {url}')
            seen.add(url)
            if group == 'releases':
                if not re.fullmatch(r'/news/[a-z0-9-]+/', url) or not (ROOT / url.strip('/') / 'index.html').is_file():
                    raise ValueError(f'Not an existing canonical press release: {url}')
            elif urlsplit(url).scheme != 'https' or not urlsplit(url).netloc:
                raise ValueError(f'External articles must link to their HTTPS originals: {url}')
    publications = '<ul class="news-names">\n' + '\n'.join(f'<li>{escape(name)}</li>' for name in data['publications']) + '\n</ul>'
    profile_links = (f'<a href="{escape(data["profiles"]["council"])}">Forbes Business Council member profile</a>',
                     f'<a href="{escape(data["profiles"]["author"])}">Ken Ashe’s Forbes author page</a>')
    newsroom = (ROOT / 'news/index.html').read_text(encoding='utf-8')
    description = re.search(r'<meta name="description" content="([^"]+)"', newsroom)[1]
    update('news/index.html', {**{group: rows(data[group]) for group in GROUPS}, 'publications': publications,
           'profiles': f'<p class="news-profiles">{profile_links[0]} <span aria-hidden="true">·</span> {profile_links[1]}</p>',
           'bio-profiles': '\n'.join(f'<li>{link}</li>' for link in profile_links),
           'schema': schema(data, description)}, args.check)
    update('index.html', {'publications': publications}, args.check)


if __name__ == '__main__':
    main()
