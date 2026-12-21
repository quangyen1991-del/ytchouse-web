import re,json,os,sys
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.abspath(__file__)); os.chdir(R)
s=open('index.html',encoding='utf8').read()
# lien ket trang thong tin -> trang that
s=re.sub(r'href="#/trang/([a-z-]+)"',r'href="/\1/"',s)
if '/lien-he/' not in s:
    s=s.replace('<h4>Hỗ trợ khách hàng</h4>','<h4>Hỗ trợ khách hàng</h4><a href="/lien-he/">Liên hệ</a>',1)
    s=s.replace("const TR={","""const TR={'lien-he':['Liên hệ','<p>Bạn cần hỏi về sản phẩm, đơn hàng hoặc đổi trả, hãy gửi email đến <a class="lk" href="mailto:yenpham@ytchouse.com">yenpham@ytchouse.com</a>. Nếu đã đặt hàng, ghi kèm mã đơn và số điện thoại đặt hàng.</p><h2>Công ty</h2><p>CÔNG TY TNHH TOSHUDO<br>Mã số doanh nghiệp: 0109927272<br>Địa chỉ: Số 12 ngõ 8 Đường Đa Lộc, Thôn Bầu, Xã Thiên Lộc, Thành phố Hà Nội, Việt Nam</p><div lang="en"><h2>Contact in English</h2><p>TOSHUDO COMPANY LIMITED<br>Business registration number: 0109927272<br>Address: No. 12, Alley 8, Da Loc Street, Bau Hamlet, Thien Loc Commune, Hanoi, Vietnam<br>Email: yenpham@ytchouse.com</p></div>'],
""",1)
ld={"@context":"https://schema.org","@type":"Organization","name":"YTC House","legalName":"TOSHUDO COMPANY LIMITED","url":"https://ytchouse.com/","email":"yenpham@ytchouse.com","taxID":"0109927272","address":{"@type":"PostalAddress","streetAddress":"Số 12 ngõ 8 Đường Đa Lộc, Thôn Bầu, Xã Thiên Lộc","addressLocality":"Hà Nội","addressCountry":"VN"}}
if 'ld+json' not in s:
    s=s.replace('<style>','<meta name="referrer" content="strict-origin-when-cross-origin"><script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>\n<style>',1)
# go phan dung san cu roi dung lai
s=re.sub(r'<main class="kh" id="m">.*?</main>','<main class="kh" id="m"></main>',s,count=1,flags=re.S)
s=re.sub(r'(<div class="kh" id="dm">).*?(</div></nav>)',r'\1\2',s,count=1,flags=re.S)
open('index.html','w',encoding='utf8').write(s)
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(); g.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file:') else r.abort())
    g.goto('file://'+R+'/index.html'); g.wait_for_timeout(500)
    m=g.evaluate("document.querySelector('#m').innerHTML"); dm=g.evaluate("document.querySelector('#dm').innerHTML")
    TR=g.evaluate("TR"); b.close()
assert 'Kệ mỹ phẩm nắp vòm' in m and len(TR)==9
s=s.replace('<main class="kh" id="m"></main>','<main class="kh" id="m">'+m+'</main>',1).replace('id="dm"></div></nav>','id="dm">'+dm+'</div></nav>',1)
open('index.html','w',encoding='utf8').write(s)
css=re.search(r'<style>.*?</style>',s,re.S)[0]; icon=re.search(r'<link rel="icon"[^\n]*',s)[0]; font=re.search(r'<link rel="preconnect"[^\n]*',s)[0]
foot=re.search(r'<footer>.*?</footer>',s,re.S)[0]; logo=re.search(r'<a class="logo".*?</a>',s,re.S)[0].replace('href="#/"','href="/"')
nav=re.sub('href="#/','href="/#/',dm).replace('class="on"','').replace('href="/#/"','href="/"')
def trang(slug,ten,than,mota,noidx=False):
    en=slug in('about','terms','privacy')
    return f'''<!DOCTYPE html><html lang="{'en' if en else 'vi'}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{ten} - YTC House</title>
<meta name="description" content="{mota}">{'<meta name="robots" content="noindex">' if noidx else f'<link rel="canonical" href="https://ytchouse.com/{slug}/">'}<meta name="referrer" content="strict-origin-when-cross-origin">
{icon}
{font}
{css}</head><body>
<header><div class="kh dau">{logo}
<form class="tim" id="tim" role="search"><input type="search" name="q" placeholder="Tìm kệ mỹ phẩm, xe đẩy, giàn phơi" aria-label="Tìm sản phẩm"><button>Tìm</button></form>
<a class="gio" href="/#/gio-hang">Giỏ hàng</a></div></header>
<nav class="dm" aria-label="Danh mục"><div class="kh">{nav}</div></nav>
<main class="kh"><article class="khung bv"><h1>{ten}</h1>{than}</article></main>
{foot}
<script>document.getElementById('tim').onsubmit=function(e){{e.preventDefault();var q=e.target.q.value.trim();location.href=q?'/#/tim/'+encodeURIComponent(q):'/'}}</script>
</body></html>
'''
for k,(t,n) in TR.items():
    os.makedirs(k,exist_ok=True)
    open(f'{k}/index.html','w',encoding='utf8').write(trang(k,t,n,f'{t}. YTC House, TOSHUDO COMPANY LIMITED, Hà Nội, Việt Nam.'))
open('404.html','w',encoding='utf8').write(trang('','Không tìm thấy trang này','<p>Đường dẫn không đúng hoặc trang đã được đổi.</p><p><a class="nut" href="/">Về trang chủ</a></p>','Không tìm thấy trang',True))
open('robots.txt','w').write('User-agent: *\nAllow: /\n\nSitemap: https://ytchouse.com/sitemap.xml\n')
open('sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>https://ytchouse.com/{k}</loc></url>\n' for k in ['']+[x+'/' for x in TR])+'</urlset>\n')
print(list(TR),len(m))
