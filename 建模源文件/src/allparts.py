from core import *
from wheels import wheels
from front import fork
from chassis import chassis,engine
from rear import rear,stand
from seat import tail,saddle
from fairing import fairing
from nose import nose
from race_number import side_numbers
from exhaust import detail
def complete():
    wheels();fork();chassis();engine();rear();stand();tail();saddle();fairing();side_numbers();nose();detail()
if __name__=='__main__':
    complete()
    inspect()
    export_scene(WORK/'running.glb')
    (WORK/'scene.json').write_text(json.dumps({n:[p.title,p.colour,p.group] for n,p in parts.items()},ensure_ascii=False))
