# -*- coding: utf-8 -*-
"""Exemplo de reprodução do recorte municipal (GDAL/OGR).
Preparado com assistência de IA para o portfólio; conferir antes de reutilizar.
Uso: python recorte_alertas.py alertas.shp limite.gpkg saida.csv
O limite deve ser o município IBGE 3550605 (São Roque), malha 2024.
A base esperada possui codealerta, anodetec e datadetec.
"""
import argparse, csv, re
from pathlib import Path
from osgeo import ogr, osr, gdal

def srs(x):
    if x is None: raise ValueError("CRS ausente")
    x=x.Clone(); x.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER); return x

def polygon(g):
    result=ogr.Geometry(ogr.wkbMultiPolygon)
    def add(x):
        t=ogr.GT_Flatten(x.GetGeometryType())
        if t==ogr.wkbPolygon:
            y=x.Clone(); y.FlattenTo2D(); result.AddGeometry(y)
        elif t in (ogr.wkbMultiPolygon,ogr.wkbGeometryCollection):
            for i in range(x.GetGeometryCount()): add(x.GetGeometryRef(i))
    if g is not None and not g.IsEmpty(): add(g)
    return result if result.GetGeometryCount() else None

def fix(g):
    if g is None or g.IsEmpty(): raise ValueError("Geometria vazia")
    repaired=not bool(g.IsValid()); p=polygon(g.MakeValid() if repaired else g)
    if p is None or not p.IsValid(): raise ValueError("Geometria poligonal inválida")
    return p,repaired

def yr(value):
    v=str(value or '').strip()
    if re.fullmatch(r'\d{4}(?:\.0+)?',v): return int(float(v))
    if re.match(r'^\d{4}[-/]',v): return int(v[:4])
    m=re.match(r'^\d{1,2}[-/]\d{1,2}[-/](\d{4})(?:\b|$)',v)
    return int(m.group(1)) if m else None

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('alertas'); p.add_argument('limite'); p.add_argument('saida'); args=p.parse_args()
    gdal.UseExceptions(); ogr.UseExceptions()
    ad=ogr.Open(args.alertas); bd=ogr.Open(args.limite)
    if ad is None or bd is None: raise RuntimeError('Entrada não encontrada')
    if bd.GetLayerCount()!=1: raise ValueError('Forneça GPKG com uma camada municipal')
    a=ad.GetLayer(0); b=bd.GetLayer(0)
    if b.GetFeatureCount()!=1: raise ValueError('Limite deve conter um único município')
    target=osr.SpatialReference(); target.ImportFromEPSG(31983); target=srs(target)
    origin=srs(a.GetSpatialRef()); af=b.GetNextFeature(); geom=af.GetGeometryRef().Clone()
    geom.Transform(osr.CoordinateTransformation(srs(b.GetSpatialRef()),target)); geom,repaired=fix(geom)
    if repaired: raise ValueError('Limite municipal requer revisão')
    fields={a.GetLayerDefn().GetFieldDefn(i).GetName() for i in range(a.GetLayerDefn().GetFieldCount())}
    if not {'codealerta','anodetec','datadetec'}<=fields: raise ValueError('Esquema divergente')
    # Caixa ampliada em 5 km, densificada antes de transformar para CRS da fonte.
    x0,x1,y0,y1=geom.GetEnvelope(); ring=ogr.Geometry(ogr.wkbLinearRing)
    for x,y in [(x0-5000,y0-5000),(x1+5000,y0-5000),(x1+5000,y1+5000),(x0-5000,y1+5000),(x0-5000,y0-5000)]: ring.AddPoint_2D(x,y)
    box=ogr.Geometry(ogr.wkbPolygon); box.AddGeometry(ring); box.Segmentize(100)
    box.Transform(osr.CoordinateTransformation(target,origin)); x0,x1,y0,y1=box.GetEnvelope(); a.SetSpatialFilterRect(x0,y0,x1,y1)
    transform=osr.CoordinateTransformation(origin,target); groups={}; repairs=[]; candidates=0
    for f in a:
        candidates+=1; code=str(f.GetField('codealerta') or '').strip(); raw=f.GetGeometryRef()
        if raw is None: raise ValueError('Geometria ausente: '+code)
        raw=raw.Clone(); raw.Transform(transform); g,repaired=fix(raw)
        if repaired: repairs.append(code)
        if not g.Intersects(geom): continue
        cut=polygon(g.Intersection(geom))
        if cut is None or cut.GetArea()<=0: continue
        cut,rep=fix(cut)
        if rep: repairs.append(code)
        y1=yr(f.GetField('anodetec')); y2=yr(f.GetField('datadetec'))
        if not code or (y1 is not None and y2 is not None and y1!=y2) or (y1 is None and y2 is None): raise ValueError('Identidade/ano inconsistente')
        y=y1 if y1 is not None else y2
        if not 2019<=y<=2025: continue
        if code in groups:
            old_y,old_g=groups[code]
            if old_y!=y: raise ValueError('Ano divergente para '+code)
            cut,_=fix(old_g.Union(cut))
        groups[code]=(y,cut)
    sums={y:[0,0.] for y in range(2019,2026)}
    for y,g in groups.values(): sums[y][0]+=1; sums[y][1]+=g.GetArea()/10000
    with Path(args.saida).open('x',encoding='utf-8',newline='') as f:
        w=csv.writer(f); w.writerow(['ano_deteccao','alertas_unicos','soma_area_recortada_ha']); w.writerows((y,n,round(v,6)) for y,(n,v) in sums.items())
    print('Candidatos:',candidates,'Reparos:',repairs,'Alertas no período:',len(groups))

if __name__=='__main__': main()
