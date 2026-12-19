from pathlib import Path
import json,sys
root=Path(__file__).resolve().parent
streams={
 'flag':(['INI','Click','Django','Git','Pydantic','Marshmallow'],
  ['true','false','off','0','yes','t',' n ','','2','anything','ON','fALSe'],
  ['True','FALSE','on','OFF','1','00','+1','-1','No','YES','Y','N','F','T','yEs','oFf',' true ',' false ',' 1','0 ',' ','enabled','disabled','none']),
 'integer':(['Timedelta','SQLite','Pillow','Node','DuckDB'],
  [-2.5,-1.5,-0.5,0.5,1.5,2.5,-1.75,1.75,-1.25,1.25,0,1],
  [s*x for x in (3,3.25,3.5,3.75,4,4.25,4.5,4.75,9.5,10.5,99.5,100.5) for s in (1,-1)])}
for ids,probe,test in streams.values():
 assert len(set(probe+test))==36 and len(test)==24

def base(family,x):
 if family=='integer': return int(x)
 return {'true':'on','false':'off'}.get(x.lower(),'invalid')
