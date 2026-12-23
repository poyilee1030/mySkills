"""離線語音辨識核對旁白：把每一場的語音轉回文字，和念法用拼音（不看聲調）比對，只印對不上的片段。用法 asr_check.py <章> [場名…]"""
import difflib, hashlib, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from faster_whisper import WhisperModel
from pypinyin import lazy_pinyin
from common import chapter, scenes as load, heavy
from saynum import zh
DIR,NARR=chapter(sys.argv[1]); os.chdir(DIR); SCENES=load(NARR)
import wave, numpy as np
TL={s["name"]:s for s in json.load(open("build/timeline.json"))["scenes"]}
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=3,num_workers=5)
w=wave.open("build/raw.wav"); R=w.getframerate(); A=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
D="零一二三四五六七八九"
def toks(s):
    s=re.sub(r"(\d)[,，](\d{3})",r"\1\2",s); s=s.replace("MHz"," megahertz").replace("ms","毫秒").replace("兩","二").replace("两","二")
    s=re.sub(r"([\d.]+)\s*[%％]",r"百分之\1",s); s=re.sub(r"(\d)\s*(毫?)(?:欧姆|Ω|ohms?)",r"\1\2歐姆",s); s=re.sub(r"(\d)\s*[Ww](?![a-z])",r"\1瓦",s); s=re.sub(r"(\d)\s*[Aa](?![a-z])",r"\1安培",s); s=re.sub(r"(\d)\s*[Vv](?![a-z])",r"\1伏特",s)
    s=re.sub(r"(\d+)\.(\d+)",lambda m:zh(m[1]).replace("兩","二")+"點"+"".join(D[int(c)] for c in m[2]),s)
    s=re.sub(r"\d+",lambda x:zh(x.group()).replace("兩","二"),s); out=[]
    for x in re.findall(r"[A-Za-z]+|[\u4e00-\u9fff]+",s): out+=lazy_pinyin(x) if x[0]>"z" else ([*x.lower()] if x.isupper() or len(x)<2 else [x.lower()])
    return out
def one(s):
    t=TL[s[0]]; a=A[int(t["start"]*R):int((t["start"]+t["dur"])*R)]; a=np.interp(np.arange(0,len(a),R/16000),np.arange(len(a)),a).astype(np.float32)
    g,_=m.transcribe(a,language="zh",beam_size=2); h="".join(x.text for x in g); src="".join(c[1] for c in s[3] if c[0]!="PAUSE"); x,y=toks(src),toks(h); d=[]
    for op,i,j,k,l in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes():
        if op!="equal": d.append(" ".join(x[i:j])+" → "+" ".join(y[k:l]))
    return s[0],d,h
pick=[s for s in SCENES if len(sys.argv)<3 or s[0] in sys.argv[2:]]
with heavy('語音辨識'), ThreadPoolExecutor(5) as ex:
    for n,d,h in ex.map(one,pick): print(f"[{n}]"," ｜ ".join(d) or "全部相符",flush=True)
