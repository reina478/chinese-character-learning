import random
import pandas as pd
from core.characters import normalize, identity, COLS
from core.review import update_review
from core.quiz import choices
from core.learning import new_session, recognition_rate

def test_data():
    d=normalize(pd.DataFrame([['學','a','b','c','d','e']],columns=COLS)); assert len(d)==1; assert identity(d.iloc[0])==identity(d.iloc[0])
def test_review():
    assert update_review({'streak':4},False)['streak']==0
    assert update_review({'streak':4},True)['streak']==5
    assert update_review({'streak':10000},True)['streak']==10001
def test_quiz():
    x=choices('a',['a','b','c','d','e'],random.Random(1)); assert len(x)==4 and len(set(x))==4 and 'a' in x
def test_session():
    assert new_session(10,'Test',3,False)['queue']==[0,1,2]
    assert recognition_rate([{'Mode':'Learning','Response':'Know'},{'Mode':'Quiz','Response':'x'}])==1
