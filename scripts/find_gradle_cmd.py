import json
p = r'C:\Users\32088\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.sessions\38461228064444162\agents\m_0cwrzbiQUbT\system\trajectory.jsonl'
lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
for i, l in enumerate(lines):
    if 'BUILD SUCCESSFUL' in l and '"role":"tool"' in l:
        for j in range(max(0, i - 5), i):
            if '"role":"assistant"' in lines[j] and 'tool_calls' in lines[j]:
                try:
                    d = json.loads(lines[j])
                    for tc in d.get('tool_calls', []):
                        a = tc.get('function', {}).get('arguments', '')
                        if 'build' in a or 'gradle' in a:
                            print('--- line', j, '---')
                            print(a[:1200])
                except Exception as e:
                    print('ERR', e)