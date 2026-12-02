import random, uuid

def new_session(count, mode, size=None, shuffle=True, ids=None, quiz='Meaning'):
    queue=list(range(count)) if ids is None else list(ids)
    if shuffle: random.shuffle(queue)
    if size is not None: queue=queue[:size]
    return {'id':uuid.uuid4().hex,'mode':mode,'quiz':quiz,'queue':queue,'pos':0,'rows':[],'shown':False,'done':False,'options':None}

def recognition_rate(rows):
    rec=[r for r in rows if r['Mode']!='Quiz']
    return sum(r['Response']=='Know' for r in rec)/len(rec) if rec else None
