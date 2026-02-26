import urllib.request
import urllib.error

req = urllib.request.Request(
    'http://localhost:8000/api/route/', 
    method='OPTIONS', 
    headers={'Origin': 'http://localhost:5175', 'Access-Control-Request-Method': 'POST'}
)

try:
    res = urllib.request.urlopen(req)
    print("STATUS:", res.status)
    print("HEADERS:", dict(res.headers))
except urllib.error.URLError as e:
    print("ERROR CODE:", getattr(e, 'code', 'Unknown code'))
    print("ERROR REASON:", getattr(e, 'reason', e))
    print("ERROR HEADERS:", dict(getattr(e, 'headers', {})))
    try:
        print("ERROR BODY:", e.read().decode('utf-8')[:500])
    except:
        pass
