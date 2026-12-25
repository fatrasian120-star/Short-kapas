import json,os,urllib.request,re
UA={'User-Agent':'short-kapas-render'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
os.makedirs('h/tex',exist_ok=True);os.makedirs('h/model',exist_ok=True);cat=[]
T=json.loads(get('https://api.polyhaven.com/assets?type=textures'));M=json.loads(get('https://api.polyhaven.com/assets?type=models'))
for name,d in (('TEXTURE',T),('MODEL',M)):
    for k,v in sorted(d.items()):
        if re.search(r'ground|dirt|mud|soil|sand|grass|bamboo|roof|thatch|reed|bark|fabric|rock|boulder|plank|wicker|weave|shrub|fern|plant|tree|basket|bucket|can|pot|barrel|crate|leaf|leaves',k):
            cat.append(f"{name} {k} {v.get('polycount','')}")
open('h/katalog.txt','w').write('\n'.join(cat))
for slot,wants in dict(tanah=['dry_ground_01','red_dirt_mud_01','brown_mud_dry','forest_ground_04'],rumput=['leafy_grass','aerial_grass_rock','forrest_ground_01','grass_path_2'],
    anyaman=['bamboo_wall','woven_bamboo','wicker_wall','old_planks_02'],genteng=['roof_tiles_14','clay_roof_tiles_02','clay_roof_tiles','roof_tiles'],
    jerami=['thatch_roof_angled','reed_roof_04','reed_roof_03'],kulit=['bark_brown_02','bark_willow','pine_bark'],papan=['weathered_planks','wood_planks'],
    batu=['rock_boulder_dry','rock_face','mossy_rock'],kain=['denim_fabric','fabric_pattern_05','rough_linen'],goni=['hessian_230']).items():
    for s in wants:
        if s not in T: continue
        try:
            f=json.loads(get('https://api.polyhaven.com/files/'+s))
            for key,suf in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
                if key in f: open(f'h/tex/{slot}_{suf}.jpg','wb').write(get(f[key]['1k']['jpg']['url']))
            print(slot,s);break
        except Exception as e: print('gagal',s,e)
    else: print('TIDAK ADA',slot)
for s in ['rock_07','rock_moss_set_01','namaqualand_boulder_02','grass_medium_01','grass_medium_02','shrub_01','shrub_02','fern_02','wicker_basket_01','wooden_bucket_01','watering_can_metal_01','barrel_03','wooden_crate_01','tree_small_02','island_tree_02']:
    if s not in M: print('tak ada model',s);continue
    try:
        g=json.loads(get('https://api.polyhaven.com/files/'+s))['gltf']['1k']['gltf']
        d=f'h/model/{s}';os.makedirs(d,exist_ok=True);total=g.get('size',0)+sum(i.get('size',0) for i in g['include'].values())
        if total>25e6: print('terlalu besar',s,total);continue
        open(f'{d}/{s}.gltf','wb').write(get(g['url']))
        for p,i in g['include'].items():
            os.makedirs(os.path.dirname(f'{d}/{p}'),exist_ok=True);open(f'{d}/{p}','wb').write(get(i['url']))
        print('model',s,total,M[s].get('polycount'))
    except Exception as e: print('gagal',s,e)
