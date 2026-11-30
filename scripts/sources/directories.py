"""Public recruitment directories included in a scheduled refresh."""
import json
from pathlib import Path


FEEDS = json.loads(Path(__file__).with_name('feeds.json').read_text(encoding='utf-8'))
BROWSER = ['byte', 'bycamp', 'ali', 'ac', 'qc', 'tc', 'alicampus', 'ks', 'kst', 'trip', 'tripc',
           *('ag' + str(n) for n in (2, 3, 4, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18)),
           'byte~评测', 'byte~vLLM', 'byte~端侧', 'bycamp~智能体']
MOKA = ['dm', 'km', 'kc', 'zm', 'zc']
DIRECTORIES = [*FEEDS, *BROWSER, *MOKA]
