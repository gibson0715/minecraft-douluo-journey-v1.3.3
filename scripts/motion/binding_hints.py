"""Migrate hand-written gameplay key hints to vanilla Text.keybind, without touching commands."""
from __future__ import annotations
import argparse
import collections
import json
from pathlib import Path
import re

PACK = Path(__file__).resolve().parents[2] / 'datapack'
CMD = re.compile(r'^(.*?\b(?:tellraw \S+|title \S+ (?:actionbar|title|subtitle))\s+)([\[{].*)$')
BIND = {'G':'wuhun','C':'panel','J':'dialog','K':'quest','B':'soulbone','L':'leave',
        'H':'lesson','I':'focus','R':'wheel','E':'key.inventory','V':'keybinds.combatroll.roll',
        '左键':'key.attack','右键':'key.use','空格':'key.jump','Shift':'key.sneak'}
# GUI clicks (e.g. right-click to remove a tool in an inventory) do not use in-world keys.
TOKEN = re.compile(r'数字键\s*(?:10|[0-9])(?![0-9~～])|(?<=按 )[GCBIRJLKHEV](?![A-Za-z])|'
                   r'(?<=松开 )[RB](?![A-Za-z])|(?<=背包界面（)E(?=）)|G(?= 只控制附体)|'
                   r'左键(?=近战|普攻)|右键(?=调查|使用|拾取|收存|进入|觉醒|交谈|仙草|「魂师徽章」|拔起)|'
                   r'空格(?=起飞)|Shift(?= 降落)')

def expand(text):
    text = text.replace('数字键 1~9、0 直接释放第 1~10 魂技','按魂技栏显示的键位直接释放对应魂技')
    elements, start = [], 0
    for m in TOKEN.finditer(text):
        t=m.group()
        action = 'skill'+str(int(t[3:].strip()) or 10) if t.startswith('数字键') else BIND[t]
        if m.start()>start:
            elements.append({'text':text[start:m.start()]})
        elements.append({'keybind':action if '.' in action else 'key.douluoui.'+action})
        start=m.end()
    if text[start:]:
        elements.append({'text':text[start:]})
    return elements

def rewrite(node):
    if isinstance(node,list):
        return [rewrite(item) for item in node]
    if not isinstance(node,dict):
        return node
    result=dict(node)
    if 'extra' in node:
        result['extra']=rewrite(node['extra'])
    text=node.get('text')
    if isinstance(text,str) and TOKEN.search(text):
        parts=expand(text)
        result['text']=parts.pop(0)['text'] if parts and 'text' in parts[0] else ''
        if parts:
            result['extra']=parts+result.get('extra',[])
    return result

def convert(source):
    lines=[]
    for line in source.splitlines(keepends=True):
        m=CMD.match(line.rstrip()) if not line.lstrip().startswith('#') and TOKEN.search(line) else None
        if m:
            value=json.loads(m[2])
            new=rewrite(value)
            if new!=value:
                assert rewrite(new)==new
                line=m[1]+json.dumps(new,ensure_ascii=False,separators=(',',':'))+line[len(m[0]):]
        lines.append(line)
    return ''.join(lines)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    changes={}
    counts=collections.Counter()
    for path in PACK.rglob('*.mcfunction'):
        data=path.read_bytes().decode('utf-8')
        try:
            new=convert(data)
        except Exception as e:
            raise ValueError(str(path)) from e
        if new!=data:
            changes[path]=new
            counts[path.parent.name]+=1
    print(len(changes),'files',dict(counts))
    if args.write:
        for path,new in changes.items():
            path.write_bytes(new.encode('utf-8'))
if __name__=='__main__':
    main()
