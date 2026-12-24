# -*- coding: utf-8 -*-
import zipfile, sys, re

jar = sys.argv[1]
z = zipfile.ZipFile(jar)
for target in ['net/minecraft/server/command/TellrawCommand.class',
               'net/minecraft/server/PlayerManager.class',
               'net/minecraft/server/network/ServerPlayerEntity.class']:
    try:
        data = z.read(target)
    except KeyError:
        print('missing', target)
        continue
    if target.endswith('PlayerManager.class'):
        # find broadcast methods
        strs = re.findall(rb'[\x20-\x7e]{4,}', data)
        hits = [s.decode('ascii', 'replace') for s in strs if b'broadcast' in s or b'sendMessage' in s or b'GameMessage' in s]
        print('==', target, 'hits:', hits[:15])
    elif target.endswith('TellrawCommand.class'):
        strs = re.findall(rb'[\x20-\x7e]{4,}', data)
        hits = [s.decode('ascii', 'replace') for s in strs if b'sendMessage' in s or b'broadcast' in s or b'GameMessage' in s or b'format' in s]
        print('==', target, 'hits:', hits[:20])