import html, io, random, time, hashlib, uuid
from pathlib import Path
from datetime import datetime, timezone, timedelta
import pandas as pd
import streamlit as st

st.set_page_config(page_title='字習 · Zì Xí', page_icon='字', layout='wide')
ROOT=Path(__file__).parent
COLS=['Character','Zhuyin','Pinyin','Meaning','Phrase','Sentence Example']
ALIASES=dict(zip(['漢字','注音','拼音','意思','詞語','例句'],COLS)) | {'字':'Character','sentence':'Sentence Example'}
S=st.session_state

def normalize(df):
    df=df.copy(); df.columns=[str(c).strip() for c in df.columns]
    df=df.rename(columns={c:ALIASES.get(c,ALIASES.get(c.lower(),next((x for x in COLS if x.lower()==c.lower()),c))) for c in df.columns})
    if any(c not in df for c in COLS): raise ValueError('Required columns: '+', '.join(COLS))
    df=df.fillna('').astype(str); df['Character']=df.Character.str.strip(); df=df[df.Character!=''].reset_index(drop=True)
    if df.empty: raise ValueError('No characters found.')
    return df

def sample(): return normalize(pd.read_csv(ROOT/'sample_characters.csv',encoding='utf-8-sig'))
def esc(x): return html.escape(str(x))
def now(): return datetime.now(timezone.utc)
def identity(row): return hashlib.sha256('\x1f'.join(str(row[c]) for c in COLS).encode()).hexdigest()[:20]
if 'data' not in S:
    S.data=sample(); S.history=[]; S.mastery={}; S.page='Home'; S.active=None; S.upload_key=None; S.participant=uuid.uuid4().hex[:12]

def nav(page): S.page=page

def start(mode, size=None, shuffle=True, ids=None, quiz='Meaning'):
    q=list(range(len(S.data))) if ids is None else list(ids)
    if shuffle: random.shuffle(q)
    if size is not None: q=q[:size]
    if not q: return
    S.active={'id':uuid.uuid4().hex,'mode':mode,'quiz':quiz,'queue':q,'pos':0,'rows':[],'shown':False,'done':False,'clock':time.monotonic(),'options':None}
    nav('Practice')

def answer(value, correct=None):
    a=S.active; r=S.data.iloc[a['queue'][a['pos']]]; key=identity(r)
    item={**r.to_dict(),'Character ID':key,'Participant ID':S.participant,'Session ID':a['id'],'Mode':a['mode'],'Response':value,'Correct':correct,'Response seconds':round(time.monotonic()-a['clock'],2),'Timestamp UTC':now().isoformat(),'Answer revealed':False}
    a['rows'].append(item); S.history.append(item)
    if a['mode']!='Quiz':
        old=S.mastery.get(key,{}); streak=old.get('streak',0)+1 if value=='Know' else 0
        days=min(30,2**(streak-1)) if streak else 0
        S.mastery[key]={'streak':streak,'due':(now()+timedelta(days=days)).isoformat(),'response':value}

def advance():
    a=S.active
    if a['pos']==len(a['queue'])-1: a['done']=True
    else: a['pos']+=1; a['shown']=False; a['clock']=time.monotonic(); a['options']=None

def download(rows,label='Export responses CSV'):
    if rows: st.download_button(label,pd.DataFrame(rows).to_csv(index=False).encode('utf-8-sig'),'zixi_responses.csv','text/csv')

st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@600&display=swap');
.block-container{max-width:1050px;padding-top:2rem} .brand{font-size:2rem;font-weight:750;letter-spacing:-.04em;color:#26836b}.sub{font-size:.85rem;opacity:.7;letter-spacing:.06em}.hero{border:1px solid #91b5a6;border-radius:22px;padding:25px;margin:15px 0;background:rgba(60,140,110,.06)}.glyph{font-family:'Noto Serif TC','Songti TC',serif;text-align:center;line-height:1.4}.prompt{text-align:center;opacity:.8}.stButton button{border-radius:12px;min-height:2.8rem} [data-testid=stMetric]{border:1px solid #91b5a655;border-radius:14px;padding:14px} @media(max-width:600px){.block-container{padding:1rem}.hero{padding:12px}}
</style><div class="brand">字習 · Zì Xí</div><div class="sub">CHINESE CHARACTER LEARNING STUDIO</div>''',unsafe_allow_html=True)
with st.sidebar:
    st.header('Study settings')
    upload=st.file_uploader('Import CSV / Excel',type=['csv','xlsx'])
    if upload:
        key=hashlib.sha256(upload.getvalue()).hexdigest()
        if key!=S.upload_key:
            try:
                data=normalize(pd.read_csv(io.BytesIO(upload.getvalue()),encoding='utf-8-sig') if upload.name.lower().endswith('.csv') else pd.read_excel(io.BytesIO(upload.getvalue())))
                S.data=data; S.active=None; S.upload_key=key; nav('Home'); st.success('Dataset loaded')
            except Exception as e: st.error(str(e))
    if st.button('Use sample dataset'):
        S.data=sample(); S.active=None; nav('Home'); st.rerun()
    st.caption(f'{len(S.data)} characters available')
    font=st.slider('Character size',80,200,150,10)
    notation=st.selectbox('Pronunciation display',['Both','Pinyin','Zhuyin'])
    st.caption('History is temporary. Export before closing the browser.')

pages=['Home','Practice','Library','Progress']
cols=st.columns(4)
for c,p in zip(cols,pages):
    c.button(p,key='nav_'+p,type='primary' if S.page==p else 'secondary',use_container_width=True,on_click=nav,args=(p,))
st.divider()

def details(r):
    with st.container(border=True):
        st.subheader(str(r['Character']))
        if notation in ('Both','Zhuyin'): st.write('**注音 · Zhuyin:** '+r['Zhuyin'])
        if notation in ('Both','Pinyin'): st.write('**拼音 · Pinyin:** '+r['Pinyin'])
        st.write('**Meaning:** '+r['Meaning']); st.write('**詞語 · Phrase:** '+r['Phrase']); st.write('**例句 · Example:** '+r['Sentence Example'])
        for c in ['Radical','Stroke Count','Simplified','Japanese','Translation']:
            if c in r and r[c]: st.write(f'**{c}:** {r[c]}')
        # Browser-native speech; voice availability depends on the device.
        import streamlit.components.v1 as components
        import json
        text=json.dumps(str(r['Character']),ensure_ascii=False).replace('<','\\u003c')
        components.html(f'''<button style="border:1px solid #91b5a6;border-radius:10px;padding:9px;background:white;color:#235b4b;cursor:pointer" onclick="speak()">▶ Hear pronunciation</button><span id="msg" style="font:12px sans-serif"></span><script>function speak(){{if(!window.speechSynthesis){{document.getElementById('msg').textContent=' Audio unavailable';return;}}let u=new SpeechSynthesisUtterance({text});u.lang='zh-TW';u.onerror=()=>document.getElementById('msg').textContent=' Audio unavailable';speechSynthesis.cancel();speechSynthesis.speak(u);}}</script>''',height=50)

def due_ids():
    return [i for i,r in S.data.iterrows() if identity(r) in S.mastery and S.mastery[identity(r)]['due']<=now().isoformat()]

if S.page=='Home':
    st.title('Ready to learn?'); st.write('Build your Chinese character knowledge, one character at a time.')
    a,b,c=st.columns(3); a.metric('Characters studied',len(S.mastery)); b.metric('Due for review',len(due_ids())); c.metric('Responses recorded',len(S.history))
    size=st.number_input('Characters per session',1,len(S.data),min(20,len(S.data))); shuffle=st.checkbox('Shuffle characters',True)
    a,b=st.columns(2)
    with a:
        with st.container(border=True):
            st.subheader('學習 · Learn'); st.write('Recognize characters and reveal the answer after responding.'); st.button('Start learning',type='primary',use_container_width=True,on_click=start,args=('Learning',size,shuffle))
        with st.container(border=True):
            st.subheader('複習 · Review'); st.write('Practice previously studied characters due for review.'); st.button('Review due characters',disabled=not due_ids(),use_container_width=True,on_click=start,args=('Review',None,shuffle,due_ids()))
    with b:
        with st.container(border=True):
            st.subheader('測驗 · Test'); st.write('Record recognition without seeing answers until the end.'); st.button('Start test',use_container_width=True,on_click=start,args=('Test',size,shuffle))
        with st.container(border=True):
            st.subheader('挑戰 · Quiz'); q=st.selectbox('Quiz type',['Meaning','Pinyin','Zhuyin']); st.button('Start quiz',use_container_width=True,on_click=start,args=('Quiz',size,shuffle,None,q))
elif S.page=='Practice':
    a=S.active
    if not a: st.info('Choose a learning activity on Home.'); st.button('Go home',on_click=nav,args=('Home',))
    elif a['done']:
        st.title('練習完成！ Session complete'); rows=a['rows']; quiz=a['mode']=='Quiz'; n=sum(x['Correct'] is True if quiz else x['Response']=='Know' for x in rows)
        st.metric('Quiz accuracy' if quiz else 'Self-reported recognition',f'{n/len(rows):.0%}'); st.dataframe(pd.DataFrame(rows)[COLS+['Response','Response seconds']],hide_index=True,use_container_width=True); download(rows)
        missed=[i for i,x in zip(a['queue'],rows) if (not x['Correct'] if quiz else x['Response']!='Know')]
        st.button('Review unfamiliar characters',disabled=not missed,on_click=start,args=('Review',None,False,missed)); st.button('Back to home',on_click=nav,args=('Home',))
    else:
        r=S.data.iloc[a['queue'][a['pos']]]; answered=len(a['rows'])>a['pos']; st.caption(f"{a['mode'].upper()} · Character {a['pos']+1} of {len(a['queue'])}"); st.progress(len(a['rows'])/len(a['queue']))
        st.markdown(f'<div class="hero"><div class="glyph" style="font-size:{font}px">{esc(r.Character)}</div><div class="prompt">{("Choose the correct "+a["quiz"]) if a["mode"]=="Quiz" else "你認識這個字嗎？ · Do you recognize this character?"}</div></div>',unsafe_allow_html=True)
        if not answered:
            if a['mode']=='Quiz':
                field=a['quiz']; correct=r[field]
                if a['options'] is None:
                    others=list(set(S.data[field])-{'',correct}); a['options']=[correct]+random.sample(others,min(3,len(others))); random.shuffle(a['options'])
                if len(a['options'])<2 or not correct:
                    st.warning('Not enough distinct answers for this character.'); st.button('Record as skipped',on_click=answer,args=('Skipped',False))
                else:
                    for opt in a['options']: st.button(opt,key='option_'+str(a['pos'])+'_'+str(a['options'].index(opt)),use_container_width=True,on_click=answer,args=(opt,opt==correct))
            else:
                x,y=st.columns(2); x.button('不認識 · Don’t know',use_container_width=True,on_click=answer,args=("Don't know",)); y.button('認識 · Know',type='primary',use_container_width=True,on_click=answer,args=('Know',))
        else:
            last=a['rows'][-1]; st.info('Recorded: '+last['Response'] if a['mode']!='Quiz' else ('Correct!' if last['Correct'] else 'Correct answer: '+r[a['quiz']]))
            if a['mode']!='Test':
                def reveal():
                    a['shown']=not a['shown']
                    if a['shown']: last['Answer revealed']=True
                st.button('Hide answer' if a['shown'] else 'Show answer',on_click=reveal)
                if a['shown']: details(r)
        if a['mode']=='Test': st.caption('Answers remain hidden until completion.')
        st.button('Finish session' if a['pos']==len(a['queue'])-1 else 'Next character →',type='primary',disabled=not answered,on_click=advance,use_container_width=True)
        if a['mode']!='Quiz':
            x,y,z=st.columns(3); x.metric('Know',sum(v['Response']=='Know' for v in a['rows'])); y.metric('Don’t know',sum(v['Response']=="Don't know" for v in a['rows'])); z.metric('Remaining',len(a['queue'])-len(a['rows']))
elif S.page=='Library':
    st.title('Character library')
    if S.active and S.active['mode']=='Test' and not S.active['done']: st.warning('Library locked during an active test.')
    else:
        query=st.text_input('Search character, meaning or pronunciation'); matches=S.data[S.data[COLS].apply(lambda row:any(query.casefold() in v.casefold() for v in row),axis=1)]
        st.caption(f'{len(matches)} matches'); st.dataframe(matches[COLS],hide_index=True,use_container_width=True)
        if not matches.empty:
            idx=st.selectbox('Explore a character',matches.index,format_func=lambda i:S.data.iloc[i].Character+' · '+S.data.iloc[i].Pinyin); details(S.data.iloc[idx])
elif S.page=='Progress':
    st.title('Learning progress')
    if not S.history: st.info('Complete a practice activity to see your progress.')
    elif S.active and S.active['mode']=='Test' and not S.active['done']: st.warning('Progress and exports are locked during an active test.')
    else:
        df=pd.DataFrame(S.history); rec=df[df.Mode!='Quiz']; quiz=df[df.Mode=='Quiz']; a,b,c=st.columns(3); a.metric('Recognition',f"{(rec.Response=='Know').mean():.0%}" if len(rec) else '—'); b.metric('Quiz accuracy',f"{quiz.Correct.eq(True).mean():.0%}" if len(quiz) else '—'); c.metric('Median response time',f"{df['Response seconds'].median():.1f}s")
        if len(rec):
            rates=rec.assign(Known=rec.Response.eq('Know').astype(int)).groupby('Session ID',sort=False).Known.mean().reset_index(drop=True); rates.index+=1; st.subheader('Recognition by session'); st.line_chart(rates.rename('Recognition rate'))
            st.subheader('Characters needing practice'); st.dataframe(rec[rec.Response!="Know"].groupby('Character').size().rename('Unfamiliar responses').sort_values(ascending=False),use_container_width=True)
        st.subheader('Response history'); st.dataframe(df[['Character','Mode','Response','Response seconds','Answer revealed','Timestamp UTC']],hide_index=True,use_container_width=True); download(S.history,'Export all session history')
st.caption('Zì Xí · Prototype v3 · Self-reported recognition is distinct from quiz accuracy. No central data collection.')
