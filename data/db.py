"""Validated local CLI for local SQLite data; agents should not write raw SQL."""
import argparse, json, re, sqlite3, sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent

def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def normalize(value): return re.sub(r'\s+', ' ', value.strip().casefold())
def phone_norm(value): return re.sub(r'\D', '', value or '') or None

def connect(name):
    path = HERE / f'{name}.db'
    if not path.exists(): raise ValueError(f'{path.name} missing; run python data/db.py init')
    conn = sqlite3.connect(path); conn.row_factory = sqlite3.Row; return conn

def log(conn, agent, action, table, row_id):
    conn.execute('INSERT INTO audit_log(agent,action,table_name,row_id,timestamp) VALUES(?,?,?,?,?)',(agent,action,table,row_id,now()))

def init(_):
    from init_db import initialize
    initialize(); print('Initialized contacts.db, ideas.db, posts.db')

def add_lead(a):
    if not a.business_name.strip() or not a.city.strip(): raise ValueError('business-name and city are required')
    if a.score is not None and not 0 <= a.score <= 100: raise ValueError('score must be 0..100')
    if a.rating is not None and not 0 <= a.rating <= 5: raise ValueError('rating must be 0..5')
    if a.review_count is not None and a.review_count < 0: raise ValueError('review-count cannot be negative')
    with connect('contacts') as c:
        key=normalize(a.business_name)
        found=c.execute('SELECT id FROM contacts WHERE normalized_name=? AND lower(city)=lower(?) OR (? IS NOT NULL AND normalized_phone=?)',(key,a.city,phone_norm(a.phone),phone_norm(a.phone))).fetchone()
        if found: print(json.dumps({'id':found['id'],'deduplicated':True})); return
        t=now(); cur=c.execute('''INSERT INTO contacts(business_name,category,city,suburb,country,phone,email,website_url,website_status,source_url,google_maps_url,rating,review_count,score,pitch_angle,notes,lead_ref,status,consent,dnc_status,outreach_allowed,created_at,updated_at,found_by_agent,normalized_name,normalized_phone)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'new','N','unknown',0,?,?,?, ?,?)''',(a.business_name.strip(),a.category,a.city.strip(),a.suburb,a.country,a.phone,a.email,a.website_url,a.website_status,a.source_url,a.google_maps_url,a.rating,a.review_count,a.score,a.pitch_angle,a.notes,a.lead_ref,t,t,a.agent,key,phone_norm(a.phone)))
        log(c,a.agent,'insert','contacts',cur.lastrowid); print(json.dumps({'id':cur.lastrowid,'deduplicated':False}))

def add_idea(a):
    if not a.title.strip(): raise ValueError('title is required')
    with connect('ideas') as c:
        key=normalize(a.title); old=c.execute('SELECT id FROM ideas WHERE kind=? AND normalized_title=?',(a.kind,key)).fetchone()
        if old: print(json.dumps({'id':old['id'],'deduplicated':True})); return
        cur=c.execute('INSERT INTO ideas(kind,title,summary,source_url,evidence,tags,city,score,status,created_at,found_by_agent,normalized_title) VALUES(?,?,?,?,?,?,?,? ,\'new\',?,?,?)',(a.kind,a.title.strip(),a.summary,a.source_url,a.evidence,a.tags,a.city,a.score,now(),a.agent,key))
        log(c,a.agent,'insert','ideas',cur.lastrowid); print(json.dumps({'id':cur.lastrowid,'deduplicated':False}))

def add_approval(a):
    with connect('posts') as c:
        cur=c.execute('INSERT INTO approvals(department,agent,kind,title,body,needs_source,source_url,status,reason,created_at) VALUES(?,?,?,?,?,?,?,\'pending\',?,?)',(a.department,a.agent,a.kind,a.title,a.body,int(a.needs_source),a.source_url,a.reason,now()))
        log(c,a.agent,'insert','approvals',cur.lastrowid); print(json.dumps({'id':cur.lastrowid,'status':'pending'}))

def listing(db, table, where='', args=()):
    with connect(db) as c:
        rows=c.execute(f'SELECT * FROM {table} {where} ORDER BY id DESC',args).fetchall()
        print(json.dumps([dict(r) for r in rows],ensure_ascii=False))
def list_leads(a): listing('contacts','contacts', 'WHERE status=?' if a.status else '', (a.status,) if a.status else ())
def list_ideas(a): listing('ideas','ideas', 'WHERE status=?' if a.status else '', (a.status,) if a.status else ())
def list_approvals(a): listing('posts','approvals', 'WHERE status=?' if a.status else '', (a.status,) if a.status else ())
def set_status(a):
    with connect('posts') as c:
        cur=c.execute('UPDATE approvals SET status=?,decided_at=? WHERE id=?',(a.status,now(),a.id))
        if cur.rowcount != 1: raise ValueError('approval id not found')
        log(c,a.agent,'update','approvals',a.id); print(json.dumps({'id':a.id,'status':a.status}))
def edit_approval(a):
    with connect('posts') as c:
        cur=c.execute("UPDATE approvals SET body=?,status='edited',decided_at=? WHERE id=?",(a.body,now(),a.id))
        if cur.rowcount != 1: raise ValueError('approval id not found')
        log(c,a.agent,'edit','approvals',a.id); print(json.dumps({'id':a.id,'status':'edited'}))

def set_dnc(a):
    with connect('contacts') as c:
        cur=c.execute("UPDATE contacts SET status='do_not_contact', outreach_allowed=0, updated_at=? WHERE id=?",(now(),a.id))
        if cur.rowcount != 1: raise ValueError('lead id not found')
        log(c,a.agent,'update','contacts',a.id); print(json.dumps({'id':a.id,'status':'do_not_contact','outreach_allowed':0}))
def stats(_):
    result={}
    for db, tables in [('contacts',['contacts']),('ideas',['ideas']),('posts',['posts','approvals'])]:
        with connect(db) as c:
            result[db]={t:c.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0] for t in tables}
            if db=='contacts': result[db]['do_not_contact']=c.execute("SELECT COUNT(*) FROM contacts WHERE status='do_not_contact'").fetchone()[0]
            if db=='posts': result[db]['pending_approvals']=c.execute("SELECT COUNT(*) FROM approvals WHERE status='pending'").fetchone()[0]
    print(json.dumps(result))

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    sub.add_parser('init')
    q=sub.add_parser('add-lead'); q.add_argument('--business-name',required=True); q.add_argument('--city',required=True); q.add_argument('--category'); q.add_argument('--suburb'); q.add_argument('--country'); q.add_argument('--phone'); q.add_argument('--email'); q.add_argument('--website-url'); q.add_argument('--website-status',choices=['none','broken','outdated','facebook_only','ok','unknown'],default='unknown'); q.add_argument('--source-url'); q.add_argument('--google-maps-url'); q.add_argument('--rating',type=float); q.add_argument('--review-count',type=int); q.add_argument('--score',type=int); q.add_argument('--pitch-angle'); q.add_argument('--notes'); q.add_argument('--lead-ref'); q.add_argument('--agent',default='local-lead-finder'); q.set_defaults(func=add_lead)
    q=sub.add_parser('add-idea'); q.add_argument('--kind',required=True,choices=['trend','search_term','rival','community_signal','content_idea','question']); q.add_argument('--title',required=True); q.add_argument('--summary'); q.add_argument('--source-url'); q.add_argument('--evidence'); q.add_argument('--tags'); q.add_argument('--city'); q.add_argument('--score',type=int); q.add_argument('--agent',required=True); q.set_defaults(func=add_idea)
    q=sub.add_parser('add-approval'); q.add_argument('--department',required=True); q.add_argument('--agent',required=True); q.add_argument('--kind',required=True,choices=['lead_batch','email_draft','post_draft','reply_draft','page_draft','manual_task','question','escalation']); q.add_argument('--title',required=True); q.add_argument('--body',required=True); q.add_argument('--needs-source',action='store_true'); q.add_argument('--source-url'); q.add_argument('--reason'); q.set_defaults(func=add_approval)
    for name,fn in [('list-leads',list_leads),('list-ideas',list_ideas),('list-approvals',list_approvals)]:
        q=sub.add_parser(name); q.add_argument('--status'); q.set_defaults(func=fn)
    q=sub.add_parser('set-approval-status'); q.add_argument('--id',required=True,type=int); q.add_argument('--status',required=True,choices=['approved','rejected','edited','done','pending']); q.add_argument('--agent',default='owner'); q.set_defaults(func=set_status)
    q=sub.add_parser('edit-approval'); q.add_argument('--id',required=True,type=int); q.add_argument('--body',required=True); q.add_argument('--agent',default='owner'); q.set_defaults(func=edit_approval)
    q=sub.add_parser('set-dnc'); q.add_argument('--id',required=True,type=int); q.add_argument('--agent',default='owner'); q.set_defaults(func=set_dnc)
    q=sub.add_parser('stats'); q.set_defaults(func=stats)
    a=p.parse_args()
    try:
        (globals()[a.cmd.replace('-','_')])(a) if a.cmd=='init' else a.func(a)
    except (ValueError,sqlite3.Error) as e: print(f'error: {e}',file=sys.stderr); return 2
    return 0
if __name__=='__main__': sys.exit(main())
