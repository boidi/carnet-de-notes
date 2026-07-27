import requests

base = 'http://127.0.0.1:8000'
cat = requests.post(base + '/categories', json={'name': 'Demo', 'description': 'demo category'}, timeout=5)
print('category', cat.status_code, cat.text)
tag = requests.post(base + '/tags', json={'name': 'DemoTag'}, timeout=5)
print('tag', tag.status_code, tag.text)
note = requests.post(base + '/notes', json={'title': 'Demo note', 'content': 'Saved content', 'summary': 'summary', 'category_id': 1, 'tag_ids': [1]}, timeout=5)
print('note', note.status_code, note.text)
print('notes', requests.get(base + '/notes', timeout=5).text)
