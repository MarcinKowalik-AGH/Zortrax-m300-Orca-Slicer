"""Current profile/source/table contracts. No printer connection."""
import json,unittest,sys,struct,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from catalog import build
from validate import validate
class CurrentProfileTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.outputs,cls.tables=build();cls.vendor=json.loads((ROOT/'profiles/Zortrax.json').read_text())
 def test_full_repository_contract(self):self.assertEqual(validate()['status'],'PASS')
 def test_all_152_source_rows_once(self):
  ids=[r['source_id'] for r in self.tables['mapped']];self.assertEqual(len(ids),152);self.assertEqual(len(set(ids)),152)
 def test_only_oem_classic_point_four(self):self.assertEqual({r['zsuite_nozzle_mm'] for r in self.tables['mapped']},{.4})
 def test_recovered_labels_not_overwritten(self):
  rs=[r for r in self.tables['mapped'] if r['zsuite_displayed_layer_mm']==.19];self.assertTrue(rs);self.assertTrue(all(r['zsuite_SliceThickness_mm']==.2 for r in rs))
 def test_thirty_processes_and_104_filaments(self):self.assertEqual((len(self.tables['processes']),len(self.tables['filaments'])),(30,104))
 def test_19_zortrax_and_7_generic_per_nozzle(self):
  for d in ('0.2','0.3','0.4','0.6'):
   rs=[r for r in self.tables['filaments'] if r['nozzle_mm']==d];self.assertEqual(sum(r['material'].startswith('Z-') for r in rs),19);self.assertEqual(sum(r['material'].startswith('Generic ') for r in rs),7)
 def test_normal_pla_pro_six_speed_matches(self):
  rs=[r for r in self.tables['speeds'] if r['zsuite_quality']=='Normal'];self.assertEqual(len(rs),6);self.assertTrue(all(r['same_numeric_speed'] for r in rs))
 def test_high_quality_is_not_source_high(self):self.assertTrue(any(not r['same_numeric_speed'] for r in self.tables['speeds'] if r['zsuite_quality']=='High'))
 def test_no_false_point_39_profile(self):
  rs=[r for r in self.tables['mapped'] if r['zsuite_displayed_layer_mm']==.39];self.assertEqual(len(rs),2);self.assertTrue(all(r['orca_process']=='No supplied process for 0.4 mm nozzle' for r in rs))
 def test_shell_not_automatically_converted(self):
  rs=[r for r in self.tables['mapped'] if r['zsuite_infill_mode']=='Shell'];self.assertEqual(len(rs),75);self.assertTrue(all('no automatic Shell conversion' in r['required_manual_changes'] for r in rs))
 def test_no_invented_pcabs_generic(self):
  rs=[r for r in self.tables['mapped'] if r['zsuite_material']=='PCABS-based filament'];self.assertTrue(all('No direct' in r['orca_filament'] for r in rs))
 def test_pla_point_four_current_and_source_bed(self):
  r=next(r for r in self.tables['filaments'] if r['filament']=='Z-PLA @Zortrax M300 0.4')
  self.assertEqual(r['source_bed_c'],30)
  self.assertEqual((r['initial_hotend_c'],r['initial_bed_c']),('230','70'))
  self.assertEqual((r['hotend_c'],r['bed_c']),('210','50'))
  for name in ('Z-PLA','Z-PLA Pro','Generic PLA'):
   for nozzle in ('0.2','0.3','0.4','0.6'):
    x=next(r for r in self.tables['filaments'] if r['filament']==name+' @Zortrax M300 '+nozzle)
    expected=('220','65') if name=='Generic PLA' else ('230','70')
    self.assertEqual((x['initial_hotend_c'],x['initial_bed_c']),expected)
    if name=='Generic PLA':
     self.assertEqual((x['hotend_c'],x['bed_c']),('210','60'))
     f=json.loads((ROOT/'profiles/Zortrax/filament'/('Generic PLA @Zortrax M300 '+nozzle+'.json')).read_text())
     first={k:v for k,v in f.items() if k.endswith('_plate_temp_initial_layer')}
     regular={k:v for k,v in f.items() if k.endswith('_plate_temp')}
     self.assertEqual(len(first),6)
     self.assertTrue(all(v==['65'] for v in first.values()))
     self.assertEqual(len(regular),6)
     self.assertTrue(all(v==['60'] for v in regular.values()))
     self.assertEqual(f['nozzle_temperature_initial_layer'],['220'])
     self.assertEqual(f['nozzle_temperature'],['210'])
 def test_only_below_floor_materials_are_raised(self):
  changed=('Z-SEMIFLEX','Z-GLASS','Z-PETG')
  preserved={'Z-PHA':'55','Generic TPU':'50','Z-FLEX':'50','Z-ASA Pro':'65','Z-ULTRAT Plus':'100'}
  for nozzle in ('0.2','0.3','0.4','0.6'):
   for name in changed:
    r=next(r for r in self.tables['filaments'] if r['filament']==name+' @Zortrax M300 '+nozzle)
    self.assertEqual((r['initial_bed_c'],r['bed_c']),('40','35'))
   for name,temperature in preserved.items():
    r=next(r for r in self.tables['filaments'] if r['filament']==name+' @Zortrax M300 '+nozzle)
    self.assertEqual((r['initial_bed_c'],r['bed_c']),(temperature,temperature))
 def test_high_temperature_reference_not_marked_qualified(self):
  rs=[r for r in self.tables['filaments'] if r['material'] in ('Z-PEEK','Z-PEI 1010','Z-PEI 9085')];self.assertEqual(len(rs),12);self.assertTrue(all('do not print' in r['host_305c_status'] for r in rs))
 def test_generated_docs_are_current(self):
  for name,text in self.outputs.items():self.assertEqual((ROOT/name).read_bytes(),text.encode())
 def test_m300_bed_texture_asset_exists(self):
  model=json.loads((ROOT/'profiles/Zortrax/machine/Zortrax M300 Classic.json').read_text())
  self.assertEqual(model['bed_texture'],'model/Zortrax_M300_Classic_bed.svg')
  asset=ROOT/'profiles/Zortrax'/model['bed_texture']
  self.assertTrue(asset.is_file())
  drawing=ET.fromstring(asset.read_bytes())
  self.assertEqual(drawing.tag,'{http://www.w3.org/2000/svg}svg')
  circles=[e for e in drawing.iter('{http://www.w3.org/2000/svg}circle') if e.get('r')=='2.9']
  self.assertEqual(len(circles),10200)
  xs=sorted({float(e.get('cx')) for e in circles})
  ys=sorted({float(e.get('cy')) for e in circles})
  self.assertEqual((len(xs),len(ys)),(100,102))
  self.assertTrue(all(abs(xs[i+1]-xs[i]-12)<1e-8 for i in range(len(xs)-1)))
  self.assertTrue(all(abs(ys[i+1]-ys[i]-12)<1e-8 for i in range(len(ys)-1)))
 def test_bed_texture_gold_pads_hex_and_full_bleed(self):
  ns='{http://www.w3.org/2000/svg}'
  svg=ET.fromstring((ROOT/'profiles/Zortrax/model/Zortrax_M300_Classic_bed.svg').read_bytes())
  children=list(svg)
  base=next(e for e in children if e.get('id')=='full-bleed-opaque-base')
  self.assertEqual(tuple(base.get(k) for k in ('x','y','width','height')),('0','0','1200','1220'))
  self.assertEqual(base.get('fill'),'url(#metal)')
  pads=next(e for e in children if e.get('id')=='five-flush-gold-pads')
  grid=next(e for e in children if e.get('id')=='all-perforations-including-gold')
  self.assertEqual(len(pads),5)
  self.assertLess(children.index(pads),children.index(grid))
  # 60mm pads with 210mm clear inner gap on the measured 360mm sheet.
  # The SVG is the X=30..330, Y=30..335 printable crop; rear pads
  # must touch y=0 with NO silver strip between gold and excluded metal.
  coords=[tuple(float(p.get(a)) for a in ('x','y','width','height')) for p in pads]
  self.assertEqual(coords,[(0,0,180,200),(1020,0,180,200),
                           (0,1040,180,180),(1020,1040,180,180),
                           (500,520,200,200)])
  self.assertEqual(coords[0][1],0)
  self.assertEqual(coords[1][1],0)
  whole=ET.fromstring((ROOT/'docs/Zortrax_M300_360mm_plate_layout.svg').read_bytes())
  group=next(g for g in whole if g.get('id')=='five-flush-gold-pads')
  physical=[tuple(float(p.get(a)) for a in ('x','y','width','height')) for p in group]
  self.assertEqual(physical,[(60,60,240,240),(1140,60,240,240),
                             (60,1140,240,240),(1140,1140,240,240),
                             (620,620,200,200)])
  self.assertEqual((1140-60-240)/4,210) # physical X gap
  self.assertEqual((1140-60-240)/4,210) # physical Y gap
  coords=[(float(c.get('cx')),float(c.get('cy'))) for c in grid]
  self.assertEqual(len(coords),10200)
  for pad in pads:
   x,y,w,h=(float(pad.get(k)) for k in ('x','y','width','height'))
   self.assertGreater(sum(x<cx<x+w and y<cy<y+h for cx,cy in coords),200)
  bolts=[g for g in svg.iter(ns+'g') if g.get('class')=='allen-bolt']
  collars=[g for g in svg.iter(ns+'g') if g.get('class')=='centre-hole-free-collar']
  self.assertEqual(len(bolts),2)
  self.assertEqual(len(collars),2)
  self.assertTrue(all(len([e for e in g if e.tag==ns+'path' and ' L' in e.get('d','')])==1 for g in bolts))
  self.assertTrue(all(children.index(g)>children.index(grid) for g in collars))

 def test_measured_360mm_visual_bed_and_300x305_printable_limit(self):
  from tools.bed_geometry import (
   PHYSICAL_MM,PRINTABLE_MM,PRINTABLE_PHYSICAL_BOUNDS_MM,
   PERFORATED_PHYSICAL_BOUNDS_MM,PAD_CORNER_MM,PAD_CENTRE_MM,
   PLATE_THICKNESS_MM,TOP_Z,BOTTOM_Z,REAR_CONNECTOR_CENTER_X_MM,
   REAR_CONNECTOR_SHELL_WIDTH_MM,REAR_CONNECTOR_TOTAL_WIDTH_MM,
   REAR_CONNECTOR_PROTRUSION_MM,REAR_CONNECTOR_INBOARD_MM,
   REAR_CONNECTOR_BODY_HEIGHT_MM,REAR_CONNECTOR_SHELL_BOUNDS_MM,
   FRAME_SCREW_EDGE_MM,FRAME_SCREWS,generate_visual_stl)
  self.assertEqual(PHYSICAL_MM,(360.,360.))
  self.assertEqual(PRINTABLE_MM,(300.,305.))
  self.assertEqual(PRINTABLE_PHYSICAL_BOUNDS_MM,(30.,330.,30.,335.))
  self.assertEqual(PERFORATED_PHYSICAL_BOUNDS_MM,(14.,346.,15.,344.))
  self.assertEqual(PAD_CORNER_MM,(60.,60.))
  self.assertEqual(PAD_CENTRE_MM,(50.,50.))
  self.assertEqual(PLATE_THICKNESS_MM,3.0)
  self.assertAlmostEqual(TOP_Z-BOTTOM_Z,3.0,places=6)
  self.assertEqual(REAR_CONNECTOR_CENTER_X_MM,148.0)
  self.assertEqual(REAR_CONNECTOR_SHELL_WIDTH_MM,8.5)
  self.assertEqual(REAR_CONNECTOR_TOTAL_WIDTH_MM,12.0)
  self.assertEqual(REAR_CONNECTOR_INBOARD_MM,5.4)
  self.assertEqual(REAR_CONNECTOR_PROTRUSION_MM,1.6)
  self.assertEqual(REAR_CONNECTOR_BODY_HEIGHT_MM,3.2)
  self.assertEqual(REAR_CONNECTOR_SHELL_BOUNDS_MM,(143.75,354.6,152.25,361.6))
  self.assertEqual(FRAME_SCREW_EDGE_MM,(6.,93.,180.,267.,354.))
  self.assertEqual(len(FRAME_SCREWS),16)
  self.assertEqual(len(set(FRAME_SCREWS)),16)
  # Photograph-based edge locations, not a mistaken 17 mm inset.
  self.assertTrue(all(min(x,y,360-x,360-y)==6. for x,y in FRAME_SCREWS))
  self.assertTrue(all((x<30 or x>330 or y<30 or y>335)
                      for x,y in FRAME_SCREWS))
  for d in ('0.2','0.3','0.4','0.6'):
   m=json.loads((ROOT/'profiles/Zortrax/machine'/('Zortrax M300 Classic '+d+' nozzle.json')).read_text())
   self.assertEqual(m['printable_area'],['0x0','300x0','300x305','0x305'])
   self.assertEqual(m['bed_custom_model'],'')
   self.assertEqual(m['bed_custom_texture'],'')
  data=generate_visual_stl()
  self.assertTrue(data.startswith(b'Zortrax M300 Classic'))
  count=struct.unpack_from('<I',data,80)[0]
  self.assertEqual(len(data),84+50*count)
  self.assertGreater(count,40000)
  # In the local STL coordinates the real 360x360 bed is centred 2.5 mm
  # toward the front of the 300x305 printable rectangle.
  vertices=(v for tri in struct.iter_unpack('<12fH',data[84:])
             for v in (tri[3:6],tri[6:9],tri[9:12]))
  xs=[];ys=[];zs=[]
  external_connector_vertices=0
  centre_backing_vertices=0
  for vertex in vertices:
   x,y,z=vertex
   xs.append(x);ys.append(y);zs.append(z)
   if y>177.5 and -40<x<-25 and z>TOP_Z:
    external_connector_vertices+=1
   if abs(x+150)<.001 and abs(y+152.5)<.001 and abs(z-TOP_Z)<.001:
    centre_backing_vertices+=1
  self.assertAlmostEqual(min(xs),-180.,places=3)
  self.assertAlmostEqual(max(xs),180.,places=3)
  self.assertAlmostEqual(min(ys),-182.5,places=3)
  self.assertAlmostEqual(max(ys),179.1,places=3)
  self.assertAlmostEqual(min(zs),BOTTOM_Z,places=3)
  self.assertAlmostEqual(max(zs),TOP_Z+3.98,places=3)
  self.assertGreater(external_connector_vertices,6)
  self.assertGreater(centre_backing_vertices,0)
 def test_profile_names_preserved(self):
  self.assertTrue(any(e['name']=='Z-PLA Pro @Zortrax M300 0.4' for e in self.vendor['filament_list']));self.assertTrue(any(e['name']=='0.20mm Standard @Zortrax M300 Classic 0.4 nozzle' for e in self.vendor['process_list']))
if __name__=='__main__':unittest.main()
