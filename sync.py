import os,json,urllib.request,datetime,re
from pathlib import Path
now=datetime.datetime.now(datetime.timezone.utc)
result={}
for room,secret in [('karole','ICAL_KAROLE'),('charlotinne','ICAL_CHARLOTINNE')]:
    url=os.getenv(secret,'')
    if not url: raise SystemExit('Secret manquant : '+secret)
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=25) as response: text=response.read().decode('utf-8-sig')
    if 'BEGIN:VCALENDAR' not in text: raise SystemExit('Calendrier invalide : '+room)
    # Parse les evenements iCal, dates DATE ou DATE-TIME, fin exclusive.
    unfolded=re.sub(r'\r?\n[ \t]','',text)
    busy=set()
    for block in unfolded.split('BEGIN:VEVENT')[1:]:
        block=block.split('END:VEVENT')[0]
        start=re.search(r'^DTSTART[^:]*:(\d{8})',block,re.M)
        end=re.search(r'^DTEND[^:]*:(\d{8})',block,re.M)
        if not start or not end:continue
        a=datetime.datetime.strptime(start.group(1),'%Y%m%d').date()
        b=datetime.datetime.strptime(end.group(1),'%Y%m%d').date()
        for n in range(max(0,min((b-a).days,730))):busy.add((a+datetime.timedelta(days=n)).isoformat())
    result[room]={'updated_at':now.isoformat(),'busy':sorted(busy)}
Path('availability.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
