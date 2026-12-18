"""Offline Mandarin performance takes with an MLX CustomVoice checkpoint.
No microphone, samples of real speakers, service credentials or remote TTS.
"""
from pathlib import Path
import os, sys, time, json, hashlib, argparse, zlib
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
import soundfile as sf
import numpy as np
import mlx.core as mx
from mlx_audio.tts.utils import load_model
from third import ADDED as LINES, BY_ID
from production import ROOT, WORK, save, demand, sha

HOME=WORK/'voice'
SOURCE=HOME/'ensemble'
TAKES=HOME/'takes'

def check():
    tree=json.loads((HOME/'tree.json').read_text())
    for item in tree:
        if item["type"]!="file" or item["path"]==".gitattributes":continue
        path=SOURCE/item["path"]
        demand(path.stat().st_size==item["size"],path)
        if "lfs" in item:
            demand(sha(path)==item["lfs"]["oid"],path)
        else:
            data=path.read_bytes()
            demand(hashlib.sha1(("blob %d"%len(data)).encode()+b'\0'+data).hexdigest()==item["oid"],path)
    print('Speech model checked.',flush=True)

def record(keys,first,count,seed):
    TAKES.mkdir(parents=True,exist_ok=True)
    model=load_model(str(SOURCE))
    print("SPEAKERS",model.supported_speakers,flush=True)
    for attempt in range(first,first+count):
        for name in keys:
            line=BY_ID[name]
            target=TAKES/('%s-%02d.wav'%(name,attempt))
            info=target.with_suffix('.json')
            rseed=(zlib.crc32(name.encode())+seed+attempt*1103)&0xfffffff
            mode=attempt%4
            temp=(.78,.89,.69,.95)[mode]
            style=line.direction
            if attempt>=5:
                style={
                    'hawker':'年轻姑娘高声叫卖，开朗自信，口齿清晰。卖字读第四声，钱字读第二声。街头小贩的叫卖声，节奏明快。',
                    'two':'年轻女孩笑着说，语速稍快，连贯自然，普通话。',
                    'pardon':'中年男子，快速追问，语速快，自然连贯。普通话。',
                    'late':'中年男人赶着上车，大声迅速叫孩子跟上，语速很快，连贯。',
                    'danger':'普通话，女人忽然紧张地大喊，喊得很急很快，一口气说完。',
                    'coil':'年轻男性，标准普通话，语速中等，关切地大声嘱咐妹妹。咬字清楚。',
                    'onlycart':'普通话，年轻女孩轻轻叹气，轻声说话，语速中等，自然。',
                    'yellow':'女人大声叫住一个人，快速热心，标准普通话。',
                    'missing':'年轻女孩疑惑地提问，语速稍快，普通话，语气自然。',
                    'yes':'年轻男声，爽朗地回应妹妹，语速快，干脆利落。',
                    'air':'清脆自然的小男孩，语速稍快，笑着说。',
                }.get(line.key,style)
            req=dict(voice=line.voice,text=line.text,instruct=style,seed=rseed,temperature=temp)
            if target.exists() and info.exists():
                prior=json.loads(info.read_text())
                if prior['params']==req and prior['hash']==sha(target):
                    print('Retained',target.stem,flush=True)
                    continue
            tic=time.monotonic()
            mx.random.seed(rseed)
            audio=[]
            for part in model.generate_custom_voice(text=line.text,speaker=line.voice,language='chinese',
                         instruct=style,max_tokens=max(64,int(line.room*24+22)),temperature=temp,
                         top_k=40,top_p=.94,repetition_penalty=1.055,verbose=False):
                audio.append(np.array(part.audio).reshape(-1).astype('f'))
                sr=part.sample_rate
            y=np.concatenate(audio)
            assert np.isfinite(y).all() and max(abs(y))>.0005
            sf.write(target,y,sr,subtype='FLOAT')
            dur=round(len(y)/sr,4)
            elapsed=round(time.monotonic()-tic,3)
            save(info,dict(params=req,seconds=dur,rate=sr,elapsed=elapsed,hash=sha(target)))
            print('TAKE',target.stem,round(float(np.max(np.abs(y))),3),dur,'s',elapsed,'sec elapsed',line.words,
                  'peak MB',int(mx.get_peak_memory()/1e6),flush=True)
            mx.clear_cache()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--first',default=0,type=int)
    p.add_argument('--count',default=1,type=int)
    p.add_argument('--seed',default=719,type=int)
    p.add_argument('--check',action='store_true')
    p.add_argument('lines',nargs='*')
    a=p.parse_args()
    if a.check:check()
    else:record(a.lines or [l.key for l in LINES],a.first,a.count,a.seed)

