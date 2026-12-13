from atelier import *
import xml.etree.ElementTree as E
root=Path('SREAI-Onyx07')
def save(name,s):
 dest=root/name;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_text(s)
def build(n,style,d,m):
 line=style=='line';duo=style=='duotone'
 I,A,B,C=('#FAF9F5','#E7BF8D','#895E40','#211C19') if d else ('#22242C','#A46438','#DEB487','#FFFFFF')
 if duo:I,A,B,C=('#F2F6F6','#A3BDBF','#61797F','#111C22') if d else ('#253139','#58777D','#9EB6B8','#FFFFFF')
 if line:I=A=B=C='currentColor'
 W=(2.38 if m else 2.1)-(.18 if len(art[n])>450 else 0)
 size=16 if m else 24
 start=f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" stroke-linejoin="round" stroke-linecap="round" fill="none" stroke="{I}" stroke-width="{W:.2f}">'
 def pen(ds,color=I,w=W):return f'<path d="{ds}" stroke="{color}" stroke-width="{w:.2f}" fill="none"/>'
 def shape(ds,fill=I):return f'<path d="{ds}" stroke="none" fill="{fill}" fill-rule="evenodd"/>'
 def box(x,y,w,h,r,ink=I):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '+('/>' if line else f'fill="{ink}" stroke="none"/>')
 def disc(x,y,r,col=I,solid=False):return f'<circle cx="{x}" cy="{y}" r="{r}" '+('/>' if line and not solid else f'stroke="none" fill="{col}"/>')
 def solid(ds,col=I):return pen(ds) if line else shape(ds,col)
 def group(ds):return ''.join(f'<g transform="rotate({angle} 12 12)">{ds}</g>' for angle in (0,90,180,270))
 g=''
 if n=="agent":
  wt=(2.23 if m else 2.01) if duo else (2.46 if m else 2.24)
  body='M3 12a9 8.6 0 0 1 18 0v1.6q0 6.6-6.6 6.6H9.6Q3 20.2 3 13.6Z'
  return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{I}" stroke-width="{wt}" stroke-linecap="round" stroke-linejoin="round">'+('' if line else f'<g fill="{B}" stroke="none"><path d="{body}"/></g>')+f'<path d="{body}"/><path d="M9 10v3.1M15 10v3.1"/><circle cx="12" cy="4" r="1.55" fill="{I}" stroke="none"/></svg>'
 elif n=='dashboard':
  g=(box(3.2,3.2,6.7,10.5,2.3)+box(14.1,3.2,6.7,4.9,2.1)+box(14.1,12.3,6.7,8.5,2.3)+pen('M4.1 18.8H9')) if line else box(2.1,2.1,8.6,12.6,3)+box(13.3,2.1,8.6,7.1,2.8,A)+box(13.3,11.7,8.6,10.2,3)+box(2.1,17.2,8.6,4.7,2.35,A)
 elif n=='workflow':
  g=pen('M5.1 9V14Q5.1 18.7 9.8 18.7H15M9 5.3h5q4.8 0 4.8 4.7v5',A,W if line else 2.7)
  g+=disc(5.2,5.3,2.85 if line else 3.95)+disc(18.8,18.7,2.85 if line else 3.95)
 elif n=='alert':
  g=solid('M5 11.5C5 1.4 19 1.4 19 11.5V16Q19 17 18 17H6Q5 17 5 16Z')+pen('M4 20.6H20',A,2.4)+pen('M9 11.7Q9 9 11.6 8.4',C,2)+pen('M3 4l1 1M21 4l-1 1',A,2.2)
 elif n in ('metrics','bar-chart'):
  if n=='metrics':
   g=pen('M3 17.4 8.1 10q.9-1.3 2.1-.2l3 3.2q1 1 1.9-.3L17 10',I,2.3 if line else 3.2)+disc(19.7,6.3,2.3 if line else 2.8,A,True)
  else:g=''.join(pen(f'M{x} 19V{y}',col,2.9 if line else 4.7) for x,y,col in [(5,14,A),(12,5,I),(19,10,A)])
 elif n=='logs':
  g=''.join(disc(4.4,y,1.42 if line else 1.85,A,True)+pen(f'M9.5 {y}H{end}',I,W if line else 3) for y,end in [(5.5,20),(12,16),(18.5,19)])
 elif n=='database':
  g=(pen('M4.4 6.3C4.4 2 19.6 2 19.6 6.3S4.4 10.6 4.4 6.3ZM4.4 6.3v11.4c0 4.5 15.2 4.5 15.2 0V6.3M4.4 12c0 4.3 15.2 4.3 15.2 0') if line else shape('M3.4 5.6c0-4.8 17.2-4.8 17.2 0s-17.2 4.8-17.2 0Z',A)+shape('M3.4 9Q12 13.2 20.6 9v3.2c0 4.4-17.2 4.4-17.2 0ZM3.4 15.2Q12 19.4 20.6 15.2v3.1c0 4.6-17.2 4.6-17.2 0Z'))
 elif n=='settings':
  g=pen('M3 7.5H6M13.5 7.5H21M3 16.5h7.5M18 16.5h3',I,W if line else 2.7)+disc(9.6,7.5,2.9 if line else 3.7,A)+disc(14.4,16.5,2.9 if line else 3.7,A)
 elif n=='home':
  g=solid('M3.3 11.4Q3.3 9.3 5.1 8L9.6 4.3Q12 2.3 14.4 4.3L18.9 8Q20.7 9.3 20.7 11.4V17Q20.7 21 16.7 21H7.3Q3.3 21 3.3 17Z')+pen('M9.3 16.7h5.4',C,2.15)
 elif n=='chat':
  g=solid('M12 3.3C6.2 3.3 2.7 7 2.7 11.7Q2.7 14.3 4.2 16.4L3.5 19.3Q3 21.5 5.1 20.8L8.8 19.6C15 21.8 21.3 17.6 21.3 11.7Q21.3 3.3 12 3.3Z')+pen('M8 11h8',C,2.25)
 elif n=='send':
  g=solid('M4 9.4 18.7 3.6Q21.6 2.5 20.5 5.6L15.3 19.8Q14.4 22.1 13.1 19.8L10 14 4 11.7Q1.5 10.6 4 9.4Z')+(pen('M10 14l5.5-5.7') if line else shape('M9.1 13.65 19.5 4.4Q20.8 3.7 19.8 6.2L14.8 19.9Q14.3 21.3 13.5 19.8L10 14Z',A))
 elif n=='search':g=disc(10.3,10.3,7.1 if line else 8,A)+pen('M15.8 15.8l5.1 5.1',I,W if line else 3.2)+(pen('M7 10q0-2.5 2.5-3',C) if not line else '')
 elif n=='folder':
  g=solid('M2.8 7Q2.8 4 6 4h3q1.5 0 2.7 1.5l1.5 1.7h5q3 0 3 3v6.5q0 3.3-3.2 3.3H6Q2.8 20 2.8 16.7Z',A)+(pen('M3 10.6h12') if line else box(2.4,9.6,19.2,10.8,3))
 elif n=='user':g=disc(12,7.2,3.85 if line else 4.55,A)+solid('M4.2 19q.4-5.1 7.8-5.1t7.8 5.1q.1 1.6-1.7 1.6H5.9q-1.8 0-1.7-1.6Z')
 elif n=='server':g=''.join(box(3.2,y,17.6,6.6,2.6,col)+disc(7.4,y+3.3,1.22,C,True) for y,col in [(3.5,A),(13.9,I)])
 elif n=='bell':g=solid('M5.2 10.3c0-9.6 13.6-9.6 13.6 0q0 3 1.5 5.2t-2 2.2H5.7q-3.5 0-2-2.2t1.5-5.2Z')+pen('M10 20.8q2 1 4 0',A,2.3)
 elif n=='root-cause':g=group(pen('M4 9Q4 4 9 4',I,W if line else 3.05))+disc(12,12,3.5 if line else 4,A)
 elif n=='knowledge':
  g=solid('M10.2 6Q7 3 2.8 4.2V18q4.2-1 7.4 2Z',A)+solid('M13.8 6Q17 3 21.2 4.2V18q-4.2-1-7.4 2Z')
 elif n=='terminal':g=box(2.7,4.1,18.6,15.8,3.8)+pen('M7.3 9 10 11.8 7.3 14.6M13 14.6H17',C,2)
 elif n=='rollback':g=pen('M4 9Q5.5 3.7 12 3.7A8.4 8.4 0 1 1 5 16.6M3.5 4v5.8h5.8',I,W if line else 2.7)+pen('M12 8.3v4l2.7 1.8',A,2.1)
 if duo and n in ['dashboard','agent','workflow','metrics','knowledge','server','user','home','folder','alert','database','bell','chat','search','settings','terminal','send']:
  if n=='dashboard':g=box(2.8,2.8,7.6,11.5,2.75,I)+box(13.7,2.8,7.6,6,2.2,A)+box(13.7,12.4,7.6,8.9,2.75,B)+pen('M4 19H9.4',I,2.8)
  if n=='workflow':g=pen('M5.1 9V14Q5.1 18.7 9.8 18.7H15M9 5.3h5q4.8 0 4.8 4.7v5',A,2.6)+disc(5.2,5.3,3,I)+disc(18.8,18.7,3,B)
  if n=='metrics':g=shape('M3 17.4 9 9 14 14 20 6V17Q20 19 18 19H5Q3 19 3 17.4Z',B)+pen('M3 17.4 8.1 10q.9-1.3 2.1-.2l3 3q1 1 1.9-.3L20 6',I,2.35)
  if n=='knowledge':g=shape('M10.2 6Q7 3 2.8 4.2V18q4.2-1 7.4 2Z',B)+pen('M14.2 6Q17 3 21.2 4.2V18q-4.2-1-7 2Z',I,1.95)
  if n=='database':g=shape('M4.4 6.3C4.4 2 19.6 2 19.6 6.3S4.4 10.6 4.4 6.3Z',B)+pen('M4.4 6.3C4.4 2 19.6 2 19.6 6.3S4.4 10.6 4.4 6.3ZM4.4 6.3v11.4c0 4.5 15.2 4.5 15.2 0V6.3M4.4 12c0 4.3 15.2 4.3 15.2 0',I,1.95)
  if n=='alert':g=shape('M5 12A7 7 0 0 1 19 12V16H5Z',B)+pen('M4.5 20h15M5 16v-4a7 7 0 0 1 14 0v4M3 4l1 1M21 4l-1 1')
  if n=='search':g=disc(10.3,10.3,7,B)+pen('M15 15l6 6',I,2.6)
 if g:return start+g+'</svg>' 
 parts=E.fromstring('<g>'+art[n]+'</g>')
 def piece(el,z=1,base=False):
  attrs=dict(el.attrib);t=attrs.pop('class',None)
  if el.tag=='g':
   q=re.search(r'scale\(([.0-9]+)\)',attrs['transform'])
   k=z*float(q[1]) if q else z
   body=''.join(piece(x,k,base) for x in el)
   return f'<g transform="{attrs["transform"]}">{body}</g>' if body else ''
  if base and t!='1':return ''
  if not base:
   if t=='3':attrs.update(fill=A,stroke='none')
   if t=='2':attrs['stroke']=A
   if z<1:attrs['stroke-width']=round(W*(1+.68*(1-z)),2)
   if not line and t=='1' and not duo and el.tag in ['rect','circle'] and float(attrs.get('width',attrs.get('r',9)))<=4:attrs.update(fill=A,stroke=A)
  return '<'+el.tag+' '+' '.join(f'{k}="{v}"' for k,v in attrs.items())+'/>'
 under=''.join(piece(x,1,True) for x in parts)
 if style=='chroma' and under and len(parts)==1 and parts[0].get('class')=='1':
  return start+'<g fill="'+I+'" stroke="'+I+'" stroke-width="1.4">'+under+'</g></svg>'
 if not line:
  if under:start+=f'<g fill="{B}" stroke="none" opacity=".72">'+under+'</g>'
  elif len(parts)>1 and parts[-1].get('class')=='0':parts[-1].set('class','2')
  elif not duo:start=start.replace('stroke="'+I+'"','stroke="'+A+'"')
 return start+''.join(piece(x) for x in parts)+'</svg>'
def gen():
 for style in ['line','chroma','duotone']:
  for m in (0,1):
   for d in ([0] if style=='line' else [0,1]):
    path=style+('/16px' if m else '/svg')+('' if style=='line' else '/dark' if d else '/light')
    for n in art:save(path+'/'+n+'.svg',build(n,style,d,m))
if __name__=='__main__':gen()
