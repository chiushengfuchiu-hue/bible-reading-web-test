import datetime as dt
import json, os, re, urllib.request, urllib.error, urllib.parse
from check import ROOT, TZ, read, check
from media_live import enrich
BASE='https://chiushengfuchiu-hue.github.io/bible-reading-web-test/'
REPO='chiushengfuchiu-hue/bible-reading-web-test'

def build(data, report, now, manifest, deployed, image_ok):
    w=max((w for w in data['weeks'] if w['plan']=='四' and w['release_date']<=now.date().isoformat()),key=lambda w:w['release_date'])
    wid=w['id']; assert re.fullmatch(r'四-20\d{2}-\d{2}',wid)
    rows=next(x['rows'] for x in report['weeks'] if x['week']==wid)
    good={'已存在','已公開','RSS 已收錄'}
    rows=[r for r in rows if r['item']!='本機發布快照']
    issues=[r for r in rows if r['status'] not in good]
    if not image_ok: issues.append({'item':'雲端進度圖片','status':'未確認'})
    if not deployed: issues.append({'item':'測試網站資料','status':'尚未同步'})
    title=f"{w['year']} 年第 {w['week']} 週"
    summary='【私人測試｜每週發布檢查】\n'+title+'\n'+now.strftime('%Y-%m-%d %H:%M 台灣時間')+'\n'+'\n'.join(('✓ ' if r['status'] in good else '！')+r['item']+'：'+r['status'] for r in rows)+'\n需核對項目：'+str(len(issues))+'\nAPI/RSS 驗證不等於實際播放。'
    if issues: summary+='\n請先核對：'+ '、'.join(r['item'] for r in issues)
    messages=[{'type':'text','text':summary}]
    if issues: return messages
    url=BASE+'index.html?'+urllib.parse.urlencode({'week':wid})
    pic=BASE+'progress/'+urllib.parse.quote(wid,safe='')+'/'+manifest['rev']
    messages.append({'type':'image','originalContentUrl':pic+'.jpg','previewImageUrl':pic+'-preview.jpg'})
    messages.append({'type':'flex','altText':'私人測試｜四年精讀聖經運動 '+title,'contents':{'type':'bubble','header':{'type':'box','layout':'vertical','backgroundColor':'#234C40','contents':[{'type':'text','text':'四年精讀聖經運動','color':'#FFFFFF','weight':'bold','wrap':True},{'type':'text','text':title,'color':'#FFFFFF','size':'xl','weight':'bold'}]},'body':{'type':'box','layout':'vertical','spacing':'sm','contents':[{'type':'text','text':d['date'][5:]+' '+d['reading'],'wrap':True,'size':'sm'} for d in w['days']]},'footer':{'type':'box','layout':'vertical','contents':[{'type':'button','style':'primary','color':'#234C40','action':{'type':'uri','label':'開啟本週讀經資源','uri':url}}]}}})
    return messages

def get(url, method='GET'):
    return urllib.request.urlopen(urllib.request.Request(url,method=method,headers={'User-Agent':'Bible-weekly-check'}),timeout=25)

def main():
    if os.getenv('GITHUB_REPOSITORY')!=REPO or os.getenv('GITHUB_REF')!='refs/heads/main': raise SystemExit('Test main only')
    token=os.getenv('LINE_CHANNEL_ACCESS_TOKEN','').strip(); group=os.getenv('LINE_GROUP_ID','').strip()
    if not token or not re.fullmatch(r'C[0-9a-fA-F]{32}',group): raise SystemExit('Invalid LINE secrets')
    now=dt.datetime.now(TZ); data=read(ROOT/'data.json'); report=check(ROOT,now); enrich(report,data,ROOT,now)
    w=max((w for w in data['weeks'] if w['plan']=='四' and w['release_date']<=now.date().isoformat()),key=lambda w:w['release_date']); wid=w['id']
    manifest={}; image_ok=False; deployed=False
    try:
        with get(BASE+'data.json?t='+str(int(now.timestamp()))) as r: remote=json.load(r)
        rw=next(x for x in remote['weeks'] if x['id']==wid)
        deployed=all(rw.get(k)==w.get(k) for k in ('days','resources','books','release_date')) and all(remote.get('books',{}).get(b)==data.get('books',{}).get(b) for b in w['books'])
    except Exception: print('Deployed data not confirmed')
    try:
        prefix=BASE+'progress/'+urllib.parse.quote(wid,safe='')+'/'
        with get(prefix+'manifest.json') as r: manifest=json.load(r)
        assert manifest['id']==wid and manifest['days']==w['days'] and re.fullmatch('[a-f0-9]{16}',manifest['rev'])
        assert manifest==read(ROOT/'progress'/wid/'manifest.json')
        for suffix in ('.jpg','-preview.jpg'):
            with get(prefix+manifest['rev']+suffix,'HEAD') as r: assert r.headers.get_content_type()=='image/jpeg'
        image_ok=True
    except Exception: print('Deployed image not confirmed')
    messages=build(data,report,now,manifest,deployed,image_ok)
    payload={'to':group,'messages':messages}
    req=urllib.request.Request('https://api.line.me/v2/bot/message/push',data=json.dumps(payload,ensure_ascii=False).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'},method='POST')
    try:
        with urllib.request.urlopen(req,timeout=30) as r: print('LINE HTTP',r.status,'messages',len(messages))
    except urllib.error.HTTPError as e: raise SystemExit('LINE HTTP '+str(e.code))
    if len(messages)==1: print('Only diagnostic summary sent; resources not ready')
if __name__=='__main__': main()
