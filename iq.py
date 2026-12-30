"""DelegateIQ • offline delegation probe."""
import argparse, hashlib, json, re
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

REV = '4c1bbd3dc0d736623bba563e56cfd8666f85daac'
MARK = 'Task-Solving Rationable with Sub-task Decomposition:'
DROP = r'multi[- ]?agent|sub[- ]?agent|delegat|orchestrat|main agent|shared workspace'
PATTERNS = [r'[A-Za-z0-9]+', r'[.!?]', r'[0-9]+', r'[,;:]', r'\band\b',
            r'\b(each|every|all|per)\b', r'\b(create|write|save|send|update|add)\b']

def features(text):
    if MARK in text:
        raise ValueError('Provide only a pre-execution description')
    clean = '\n'.join(line for line in text.split('\n') if not re.search(DROP,line,re.I))
    result = [len(re.findall(p,clean,re.I|re.ASCII)) for p in PATTERNS]
    if not result[0]:
        raise ValueError('Empty after filtering')
    return result

def description(doc):
    if doc.count(MARK)!=1:
        raise ValueError('Unknown boundary')
    return doc.split(MARK)[0].strip()

def corpus(root):
    data = root/'data'
    cats = data/'task_categories'
    domains = [line.split('\t') for line in (cats/'cluster_by_domain/domain-cases.tsv').read_text().splitlines()[1:]]
    labels = {}
    for y,name,n in [(0,'no_need_subagent',77),(1,'need_subagent',89)]:
        ids = (cats/'cluster_by_delegation'/name/(name+'.txt')).read_text().splitlines()
        if len(ids)!=n:
            raise ValueError(name)
        labels.update(dict.fromkeys(ids,y))
    docs = {p.name[:-8]:p for p in (data/'oracle166').glob('*.task.md')}
    if not (len(domains)==len(labels)==166 and len(set(d for d,i in domains))==8
            and set(labels)==set(docs)==set(i for d,i in domains)):
        raise ValueError('Inconsistent partitions')
    return [(i,d,labels[i],features(description(docs[i].read_text()))) for d,i in domains]

def fit(rows):
    scale = StandardScaler()
    x = scale.fit_transform([r[3] for r in rows])
    clf = LogisticRegression(class_weight='balanced',C=.1).fit(x,[r[2] for r in rows])
    w = clf.coef_[0]/scale.scale_
    return dict(w=w.tolist(),b=float(clf.intercept_[0]-w@scale.mean_))

def decide(model,x):
    import math
    z = model['b'] + sum(a*b for a,b in zip(model['w'],x))
    score = 1/(1+math.exp(-max(-700,z)))
    return dict(delegate=score>=.5,score=score,uncertainty=1-abs(2*score-1))

def metrics(pairs):
    m = [[pairs.count((a,b)) for b in range(2)] for a in range(2)]
    classes = []
    for k in range(2):
        tp,n,p = m[k][k],sum(m[k]),sum(row[k] for row in m)
        classes.append(dict(support=n,precision=tp/(p or 1),recall=tp/(n or 1),f1=2*tp/(n+p or 1)))
    return dict(matrix=m,classes=classes,macroF1=sum(c['f1'] for c in classes)/2)

BUDGETS = (10,25,40)

def tune(train):
    """Estimate uncertainty quantiles from inner out-of-domain predictions."""
    scores = []
    for domain in sorted({r[1] for r in train}):
        model = fit([r for r in train if r[1]!=domain])
        scores.extend(decide(model,x)['uncertainty'] for _,d,_,x in train if d==domain)
    scores.sort(reverse=True)
    return {str(q):scores[max(0,round(len(scores)*q/100)-1)] for q in BUDGETS}

def route(pred,threshold):
    if pred['uncertainty']>=threshold:
        return 2
    return int(pred['delegate'])

def selective(group,key):
    m = [[0]*3 for _ in range(2)]
    pairs = []
    for c in group:
        action = c['actions'][key]
        m[c['y']][action]+=1
        if action!=2:
            pairs.append((c['y'],action))
    n = len(pairs)
    fn,tp,_ = m[1]
    out = metrics(pairs)
    out.update(matrix=m, automated=n, reviewed=len(group)-n, coverage=n/len(group),
               recall_all=tp/sum(m[1]) if sum(m[1]) else None,
               recall_auto=tp/(tp+fn) if tp+fn else None,
               omission_auto=fn/n if n else None,
               omission_direct=fn/(fn+m[0][0]) if fn+m[0][0] else None)
    return out

def evaluate(rows):
    domains = sorted(set(r[1] for r in rows))
    cases, thresholds = [], {}
    for domain in domains:
        train = [r for r in rows if r[1]!=domain]
        model = fit(train)
        cuts = thresholds[domain] = tune(train)
        for i,d,y,x in rows:
            if d==domain:
                pred = decide(model,x)
                actions = {f'Revisión {q}%':route(pred,cut) for q,cut in cuts.items()}
                actions.update(Inicial=int(pred['delegate']),Nunca=0,Siempre=1)
                cases.append(dict(id=i,domain=d,y=y,actions=actions,**pred))
    reports = {}
    for domain in ['Total']+domains:
        group = [c for c in cases if domain=='Total' or c['domain']==domain]
        reports[domain] = {key:selective(group,key) for key in cases[0]['actions']}
    return dict(revision=REV,feature_hash=hashlib.sha256(json.dumps(rows).encode()).hexdigest(),
                patterns=PATTERNS,drop=DROP,mark=MARK,model=fit(rows),reports=reports,cases=cases,
                thresholds=thresholds,final_thresholds=tune(rows),
                action_names=['Agente único','Delegar','Revisión humana'])

if __name__=='__main__':
    cli = argparse.ArgumentParser()
    sub = cli.add_subparsers(required=True)
    sub.add_parser('evaluate').add_argument('root',type=Path)
    sub.add_parser('predict').add_argument('text')
    sub.choices['predict'].add_argument('--review',type=int,choices=BUDGETS,default=25)
    args = cli.parse_args()
    if hasattr(args,'root'):
        import subprocess
        git = ['git','-C',str(args.root)]
        if subprocess.check_output(git+['rev-parse','HEAD']).decode().strip()!=REV or subprocess.check_output(git+['status','--porcelain','--','data']):
            cli.error('Expected clean MS-Eval '+REV)
        result = evaluate(corpus(args.root))
    else:
        data = json.loads(Path(__file__).with_name('report.json').read_text())
        result = decide(data['model'],features(args.text))
        cut = data['final_thresholds'][str(args.review)]
        action = route(result,cut)
        result.pop('delegate')
        result.update(action=data['action_names'][action],threshold=cut,review_target_pct=args.review)
    print(json.dumps(result,indent=2))
