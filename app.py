import io
from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(page_title='字習 · Zì Xí', page_icon='📖', layout='centered', initial_sidebar_state='collapsed')

st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@500;700&family=DM+Sans:wght@400;500;600;700&display=swap');
html, body, [class*="css"], [data-testid="stApp"] {font-family:'DM Sans',sans-serif;}
[data-testid="stAppViewContainer"] {background:linear-gradient(145deg,#f7f7f2,#eef4f1);}
.block-container {max-width:820px;padding-top:2rem;padding-bottom:3rem;}
h1,h2,h3 {color:#193b34;}
.brand {font-weight:700;font-size:1.65rem;color:#163d35;letter-spacing:-.04em;}
.brand small {font-weight:500;font-size:.82rem;color:#6d8079;letter-spacing:0;margin-left:.6rem;}
.card {background:#fff;border:1px solid #e0e9e3;border-radius:22px;padding:1.3rem 1.5rem;margin:1rem 0;box-shadow:0 12px 30px rgba(24,65,53,.04);}
.hanzi {font-family:'Noto Serif TC','Songti TC',serif;text-align:center;font-size:clamp(7rem,19vw,11rem);line-height:1.45;color:#193b34;padding:1.5rem 0 .2rem;}
.prompt {text-align:center;color:#61776e;margin-bottom:1.5rem;font-size:1.02rem;}
.eyebrow {font-size:.73rem;letter-spacing:.13em;text-transform:uppercase;color:#789087;font-weight:700;}
.answer-label {color:#72857e;font-size:.77rem;font-weight:700;letter-spacing:.05em;}
.answer-value {color:#193b34;font-size:1.17rem;font-weight:600;margin:.3rem 0 1rem;}
.sentence {background:#f2f6f3;padding:1rem;border-radius:12px;font-size:1.14rem;color:#21453b;}
[data-testid="stMetric"] {background:white;border:1px solid #e0e9e3;border-radius:14px;padding:12px 16px;}
div.stButton>button[kind="primary"] {background:#206a58;border-color:#206a58;}
div.stButton>button {border-radius:12px;min-height:3rem;font-weight:600;}
[data-testid="stProgressBar"] > div > div {background-color:#277e69;}
</style>''', unsafe_allow_html=True)

SAMPLE = [
    ('學','ㄒㄩㄝˊ','xué','to learn; to study','學習','我每天都學習中文。'),
    ('認','ㄖㄣˋ','rèn','to recognize','認識','我認識這個漢字。'),
    ('書','ㄕㄨ','shū','book','讀書','我喜歡在圖書館讀書。'),
    ('愛','ㄞˋ','ài','love','愛心','她是一個很有愛心的人。'),
    ('水','ㄕㄨㄟˇ','shuǐ','water','喝水','運動後要記得喝水。'),
    ('語','ㄩˇ','yǔ','language; speech','語言','我正在學習新的語言。'),
    ('家','ㄐㄧㄚ','jiā','home; family','家人','我的家人住在台北。'),
    ('時','ㄕˊ','shí','time; hour','時間','今天沒有很多時間。'),
]
COLS=['Character','Zhuyin','Pinyin','Meaning','Phrase','Sentence Example']

def normalize(df):
    df=df.copy()
    df.columns=[str(c).strip() for c in df.columns]
    aliases={'character':'Character','zhuyin':'Zhuyin','pinyin':'Pinyin','meaning':'Meaning','phrase':'Phrase','sentence example':'Sentence Example','sentence':'Sentence Example'}
    df=df.rename(columns={c:aliases.get(c.lower(),c) for c in df.columns})
    missing=[c for c in COLS if c not in df.columns]
    if missing: raise ValueError('Missing columns: '+', '.join(missing))
    df=df[COLS].fillna('').astype(str)
    df=df[df['Character'].str.strip()!=''].reset_index(drop=True)
    if df.empty: raise ValueError('The file contains no characters.')
    return df

def reset_session(indices=None):
    st.session_state.queue=list(range(len(st.session_state.dataset))) if indices is None else indices
    st.session_state.pos=0
    st.session_state.responses={}
    st.session_state.revealed=False
    st.session_state.finished=False
    st.session_state.reviewing=indices is not None
    st.session_state.started_at=datetime.now().isoformat(timespec='seconds')

if 'dataset' not in st.session_state:
    st.session_state.dataset=normalize(pd.DataFrame(SAMPLE,columns=COLS))
    st.session_state.mode='Learning'
    reset_session()

st.markdown('<div class="brand">字習 <small>ZÌ XÍ · CHARACTER PRACTICE</small></div>',unsafe_allow_html=True)
st.caption('Build confidence in Traditional Chinese, one character at a time.')

with st.sidebar:
    st.header('⚙️ Study settings')
    uploaded=st.file_uploader('Import your character dataset',type=['csv','xlsx'],help='Columns: Character, Zhuyin, Pinyin, Meaning, Phrase, Sentence Example')
    if uploaded is not None:
        try:
            raw=pd.read_csv(uploaded,encoding='utf-8-sig') if uploaded.name.lower().endswith('.csv') else pd.read_excel(uploaded)
            incoming=normalize(raw)
            file_key=(uploaded.name,uploaded.size)
            if st.session_state.get('file_key')!=file_key:
                st.session_state.dataset=incoming
                st.session_state.file_key=file_key
                reset_session()
                st.success(f'Loaded {len(incoming)} characters.')
        except Exception as e:
            st.error(f'Unable to import file: {e}')
    if st.button('Use sample dataset',use_container_width=True):
        st.session_state.dataset=normalize(pd.DataFrame(SAMPLE,columns=COLS))
        st.session_state.file_key=None
        reset_session()
        st.rerun()
    st.caption('Progress is kept for this browser session. Download results to save them.')

left,right=st.columns([1.2,1])
with left:
    st.markdown('#### Daily character practice')
    st.caption(f'{len(st.session_state.dataset)} characters available')
with right:
    new_mode=st.segmented_control('Mode',options=['Learning','Test'],default=st.session_state.mode,label_visibility='collapsed')
    if new_mode and new_mode!=st.session_state.mode:
        st.session_state.mode=new_mode
        reset_session()
        st.rerun()

queue=st.session_state.queue
responses=st.session_state.responses
pos=st.session_state.pos
finished=st.session_state.finished
completed=len(responses)
known=sum(v=='Know' for v in responses.values())
unknown=sum(v=="Don't know" for v in responses.values())

if not finished:
    st.caption(f'{"REVIEW SESSION" if st.session_state.reviewing else "PRACTICE SESSION"} · Character {pos+1} of {len(queue)}')
    st.progress(completed/len(queue))
    row_id=queue[pos]
    record=st.session_state.dataset.iloc[row_id]
    st.markdown(f'<div class="card"><div class="eyebrow">Character recognition</div><div class="hanzi">{record["Character"]}</div><div class="prompt">你認識這個字嗎？<br><small>Do you recognize this character?</small></div></div>',unsafe_allow_html=True)
    if row_id not in responses:
        a,b=st.columns(2)
        with a:
            if st.button('✕  不認識 · Don’t know',use_container_width=True):
                responses[row_id]="Don't know"
                st.rerun()
        with b:
            if st.button('✓  認識 · Know',type='primary',use_container_width=True):
                responses[row_id]='Know'
                st.rerun()
    else:
        st.success('Response recorded: '+responses[row_id])
    if st.session_state.mode=='Learning' and row_id in responses:
        if st.button('🙈 Hide answer' if st.session_state.revealed else '👁 Show answer',use_container_width=True):
            st.session_state.revealed=not st.session_state.revealed
            st.rerun()
        if st.session_state.revealed:
            st.markdown('#### Character details')
            c1,c2=st.columns(2)
            with c1:
                st.markdown(f'<div class="answer-label">注音 · ZHUYIN</div><div class="answer-value">{record["Zhuyin"]}</div>',unsafe_allow_html=True)
            with c2:
                st.markdown(f'<div class="answer-label">拼音 · PINYIN</div><div class="answer-value">{record["Pinyin"]}</div>',unsafe_allow_html=True)
            st.markdown(f'<div class="answer-label">MEANING</div><div class="answer-value">{record["Meaning"]}</div><div class="answer-label">詞語 · PHRASE</div><div class="answer-value">{record["Phrase"]}</div>',unsafe_allow_html=True)
            st.markdown('**例句 · Example sentence**')
            st.info(record['Sentence Example'])
    elif st.session_state.mode=='Test':
        st.caption('🔒 Answers are hidden until the session ends.')
    if st.button('Finish session →' if pos==len(queue)-1 else 'Next character →',type='primary',use_container_width=True,disabled=row_id not in responses):
        if pos==len(queue)-1: st.session_state.finished=True
        else: st.session_state.pos+=1
        st.session_state.revealed=False
        st.rerun()
else:
    st.markdown('## 🎉 練習完成！')
    st.write('You completed this practice session. Review your answers below.')
    result_rows=[]
    for rid in queue:
        rec=st.session_state.dataset.iloc[rid]
        result_rows.append({'Character':rec['Character'],'Response':responses[rid],'Zhuyin':rec['Zhuyin'],'Pinyin':rec['Pinyin'],'Meaning':rec['Meaning'],'Phrase':rec['Phrase'],'Sentence Example':rec['Sentence Example'],'Session Started':st.session_state.started_at})
    results=pd.DataFrame(result_rows)
    st.dataframe(results,hide_index=True,use_container_width=True)
    st.download_button('⬇ Download session results (CSV)',results.to_csv(index=False).encode('utf-8-sig'),file_name='zixi_session_results.csv',mime='text/csv',use_container_width=True)
    missed=[rid for rid in queue if responses[rid]=="Don't know"]
    if missed and st.button(f'↻ Review {len(missed)} unfamiliar character(s)',type='primary',use_container_width=True):
        reset_session(missed)
        st.rerun()
    if st.button('Start new full session',use_container_width=True):
        reset_session()
        st.rerun()

st.divider()
m1,m2,m3=st.columns(3)
m1.metric('✓ Know',known)
m2.metric('✕ Don’t know',unknown)
m3.metric('Remaining',len(queue)-completed)
st.caption('Phase 1 prototype · Self-reported recognition, not a graded knowledge test.')
