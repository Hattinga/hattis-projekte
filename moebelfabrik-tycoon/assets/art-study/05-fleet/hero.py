from pathlib import Path
exec((Path(__file__).parent.parent/'03-line'/'factory.py').read_text(encoding='utf-8-sig'))
exec((root/'atv.py').read_text(encoding='utf-8-sig'))
quad('ATV',0,None)
module('Ground')('Concrete',0,0,-.051,18,18,.10)
sc.cycles.samples=10
finish('ATV',[('ATV',(-3.28,-4.06,2.01),(0,0,.59),2.95),
              ('Side',(-4.5,-.88,1.67),(0,0,.58),2.81)],dict(lenses=dict(ATV=64,Side=55)))

exec((root/'vehicle_only.py').read_text(encoding='utf-8-sig'))
