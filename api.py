"""Local development API; no authentication or persistent user data yet."""
from pathlib import Path
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field
from core.characters import normalize, identity
from core.review import update_review
from core.quiz import choices
app=FastAPI(title='Zì Xí development API',version='4.0')
@app.get('/health')
def health(): return {'status':'ok'}
@app.get('/api/characters')
def characters():
    data=normalize(pd.read_csv(Path(__file__).parent/'sample_characters.csv',encoding='utf-8-sig'))
    return [{'id':identity(r),**r.to_dict()} for _,r in data.iterrows()]
class Review(BaseModel):
    streak:int=Field(ge=0,le=1000000)
    known:bool
@app.post('/api/review/preview')
def review(body:Review): return update_review({'streak':body.streak},body.known)
