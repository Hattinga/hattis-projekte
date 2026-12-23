"""Shared parts of OP_Goods3. Uses ../stations/lib.py unchanged, output goes to this folder."""
import sys; from pathlib import Path
sys.dont_write_bytecode=True
ME=Path(__file__).resolve().parent; OP=ME.parent; ST=OP/'stations'; sys.path.append(str(ST))
import lib; from lib import *
lib.HERE=ME                  # finish() and verify() write here
COL['Teal']='00aeb2'         # chair colour: lacquer, straps, tray and carton band
def cells():
    c={}
    for p in(ST/'manifest-goods.json',OP/'line-b/manifest-goods2.json',ME/'manifest-goods3.json'): c|=json.loads(p.read_text(encoding='utf8'))['cells']
    return c
