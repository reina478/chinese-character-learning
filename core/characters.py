import hashlib
import pandas as pd
COLS=['Character','Zhuyin','Pinyin','Meaning','Phrase','Sentence Example']
ALIASES=dict(zip(['漢字','注音','拼音','意思','詞語','例句'],COLS)) | {'字':'Character','sentence':'Sentence Example'}
def normalize(df):
    df=df.copy(); df.columns=[str(c).strip() for c in df.columns]
    df=df.rename(columns={c:ALIASES.get(c,ALIASES.get(c.lower(),next((x for x in COLS if x.lower()==c.lower()),c))) for c in df.columns})
    if any(c not in df for c in COLS): raise ValueError('Required columns: '+', '.join(COLS))
    df=df.fillna('').astype(str); df['Character']=df.Character.str.strip(); df=df[df.Character!=''].reset_index(drop=True)
    if df.empty: raise ValueError('No characters found.')
    return df

def identity(row): return hashlib.sha256('\x1f'.join(str(row[c]) for c in COLS).encode()).hexdigest()[:20]
