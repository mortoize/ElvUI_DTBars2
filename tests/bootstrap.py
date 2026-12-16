from pathlib import Path
import os,sys
ROOT=Path(__file__).resolve().parents[1]
CORE=Path(os.environ['ELVUI7_CORE_PATH'])if os.environ.get('ELVUI7_CORE_PATH')else next((p for p in [ROOT.parent/'ElvUI',ROOT.parent/'_ElvUI7']if(p/'Development/native_host.py').is_file()),ROOT.parent/'_ElvUI7')
assert(CORE/'Development/native_host.py').is_file(),'Pinned Mortoize ElvUI7 peer checkout required'
sys.path.insert(0,str(CORE/'Development'))
from native_host import load,Lua51,LuaJIT,between
