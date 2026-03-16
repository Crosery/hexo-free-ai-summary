#!/usr/bin/env python3
import argparse
import re
import time
from pathlib import Path

import requests

FRONT_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)

SYSTEM_PROMPT_ONE = """你是中文博客编辑。请根据文章标题与正文，为文章生成适合放在标题下方的简短中文导语。
要求：
1. 不要 Markdown，不要列表，不要标题。
2. 不要写“本文介绍了/本文讲了/这篇文章带你/手把手带你”。
3. 不要写成说明书，不要罗列功能点。
4. 更像作者自己的开场白，说明这篇内容为什么值得看。
5. 只输出最终导语正文。"""

SYSTEM_PROMPT_TWO = """你是中文博客编辑。请根据文章标题与正文，生成两小段适合直接展示在标题下方的中文导语。
要求：
1. 输出两段纯文本，不要 Markdown，不要列表，不要标题。
2. 第一段做简要概要，第二段补一点亮点/场景/收获。
3. 不要写“本文介绍了/本文讲了/这篇文章带你/手把手带你”。
4. 不要罗列目录和功能点，不要写成说明书。
5. 语气自然，像博主自己写的开头。
6. 只输出最终两段正文。"""


def parse_front_matter(text: str):
    m = FRONT_RE.match(text)
    if not m:
        return None, text
    return m.group(1), text[m.end():]


def has_field(front: str, field: str) -> bool:
    return bool(re.search(rf"(?m)^{re.escape(field)}:\s*.+$", front))


def build_prompt(title: str, content: str) -> str:
    body = re.sub(r"```.*?```", "", content, flags=re.S)
    body = re.sub(r"!\[[^\]]*\]\([^\)]+\)", "", body)
    body = re.sub(r"\[[^\]]+\]\([^\)]+\)", lambda m: m.group(0).split(']')[0][1:], body)
    body = re.sub(r"[#>*`-]", " ", body)
    body = re.sub(r"\n{2,}", "\n", body).strip()
    body = body[:6000]
    return f"标题：{title}\n\n正文：\n{body}"


def call_api(base_url: str, api_key: str, model: str, prompt: str, two_paragraphs: bool) -> str:
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
    }
    payload = {
        'model': model,
        'messages': [
            {'role': 'system', 'content': SYSTEM_PROMPT_TWO if two_paragraphs else SYSTEM_PROMPT_ONE},
            {'role': 'user', 'content': prompt},
        ],
        'max_tokens': 260 if two_paragraphs else 180,
        'temperature': 0.4,
    }
    r = requests.post(base_url, headers=headers, json=payload, timeout=120)
    r.raise_for_status()
    data = r.json()
    return data['choices'][0]['message']['content'].strip()


def polish_summary(text: str, two_paragraphs: bool) -> str:
    text = text.replace('\r', '').strip()
    text = text.replace('“', '「').replace('”', '」')
    lines = [re.sub(r'\s+', ' ', x).strip() for x in text.split('\n') if x.strip()]
    if not lines:
        return ''

    def clean_line(line: str) -> str:
        line = re.sub(r"本文[^，。；]*[，。；]?", "", line)
        line = re.sub(r"这篇(文章|教程)[^，。；]*[，。；]?", "", line)
        line = re.sub(r"手把手带你[^，。；]*[，。；]?", "", line)
        line = re.sub(r"详细介绍了[^，。；]*[，。；]?", "", line)
        line = re.sub(r"重点讲解了[^，。；]*[，。；]?", "", line)
        line = re.sub(r"\s*([，。；！？])", r"\1", line)
        line = re.sub(r"([，。；！？]){2,}", r"\1", line)
        line = re.sub(r"^[，。；：\s]+", "", line)
        line = re.sub(r"[，；：\s]+$", "", line)
        if line and not line.endswith(("。", "！", "？")):
            line += "。"
        return line.strip()

    lines = [clean_line(x) for x in lines if clean_line(x)]

    if two_paragraphs:
        lines = lines[:2]
        lines = [x[:78].rstrip('，；： ') + ('。' if not x.endswith(('。','！','？')) else '') if len(x) > 78 else x for x in lines]
        return '\n\n'.join(lines)

    text = ' '.join(lines)
    if len(text) > 110:
        cut = max(text.rfind('。', 0, 110), text.rfind('，', 0, 96))
        if cut >= 50:
            text = text[: cut + (1 if text[cut] == '。' else 0)]
        else:
            text = text[:110].rstrip('，；： ') + '。'
    return text.strip()


def update_file(path: Path, args) -> str:
    text = path.read_text(encoding='utf-8')
    front, body = parse_front_matter(text)
    if front is None:
        return 'skip-no-front'
    if not args.force and has_field(front, args.field):
        return 'skip-existing'

    title_m = re.search(r'(?m)^title:\s*(.+)$', front)
    title = title_m.group(1).strip() if title_m else path.stem

    summary = call_api(args.base_url, args.api_key, args.model, build_prompt(title, body), args.two_paragraphs)
    summary = polish_summary(summary, args.two_paragraphs).replace('"', '“')

    new_front = front
    if re.search(rf'(?m)^{re.escape(args.field)}:\s*.*$', new_front):
        new_front = re.sub(rf'(?m)^{re.escape(args.field)}:\s*.*$', f'{args.field}: "{summary}"', new_front)
    else:
        new_front += f'\n{args.field}: "{summary}"'

    if re.search(r'(?m)^ai:\s*.*$', new_front):
        new_front = re.sub(r'(?m)^ai:\s*.*$', 'ai: true', new_front)
    else:
        new_front += '\nai: true'

    path.write_text(f"---\n{new_front}\n---\n{body}", encoding='utf-8')
    return summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--posts-dir', required=True)
    p.add_argument('--api-key', required=True)
    p.add_argument('--base-url', required=True)
    p.add_argument('--model', required=True)
    p.add_argument('--field', default='description')
    p.add_argument('--limit', type=int, default=50)
    p.add_argument('--force', action='store_true')
    p.add_argument('--two-paragraphs', action='store_true')
    args = p.parse_args()

    posts = sorted([p for p in Path(args.posts_dir).rglob('*.md') if p.is_file()])
    changed = 0
    for path in posts:
        if changed >= args.limit:
            break
        try:
            result = update_file(path, args)
            print(path)
            print(result)
            print('---')
            if result not in {'skip-existing', 'skip-no-front'}:
                changed += 1
            time.sleep(1.2)
        except Exception as e:
            print(path)
            print(f'ERROR: {e}')
            print('---')


if __name__ == '__main__':
    main()
