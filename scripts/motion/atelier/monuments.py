"""Rebuild just the map-specific meshes used by CarvedStone."""
from pathlib import Path
import sys
from frescoes import tides
from relic import sealed,blade

def run(names):
    filters={'tides':tides,'seal':lambda:sealed(True),'haft':sealed,'blade':blade}
    root=Path(__file__).resolve().parents[3]/'mod/src/main/resources/assets/douluoui/architecture'
    for name in names or filters:
        filters[name]().export(root/(name+'.dlb'))

if __name__=='__main__':
    run(sys.argv[1:])
