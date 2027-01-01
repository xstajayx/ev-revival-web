"""Local-only release review. Requires Python Playwright + an existing Chromium.

Supply two built artifacts and a private evidence directory. Never flashes hardware,
connects to the retired backend, sends credentials, or visits external project links.
"""
import argparse
import hashlib
import mimetypes
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading
from urllib.parse import urlsplit, unquote, quote
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

class Links(HTMLParser):
    def __init__(self): super().__init__(); self.links=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        for key in ['href','src']:
            if key in attrs: self.links.append((tag,attrs[key]))
        if tag=='source' and 'srcset' in attrs:
            self.links.extend((tag,item.strip().split()[0]) for item in attrs['srcset'].split(','))

def inspect_links(root):
    checked=0
    for page in root.rglob('*.html'):
        parsed=Links();parsed.feed(page.read_text())
        for tag,link in parsed.links:
            url=urlsplit(link)
            if url.scheme or url.netloc or link.startswith('#'): continue
            target=root/unquote(url.path).lstrip('/') if url.path.startswith('/') else page.parent/unquote(url.path)
            if not url.path: target=page
            assert target.exists(),f'Broken link from {page.relative_to(root)}: {link}'
            if target.is_file(): assert target.stat().st_size>0
            if url.fragment and target.suffix=='.html':
                text=target.read_text()
                assert f'id="{url.fragment}"' in text or f"id='{url.fragment}'" in text,f'Missing anchor: {link}'
            checked+=1
    return checked

class Server:
    def __init__(self,root,old_worker=None):
        self.root=root;self.old_worker=old_worker;self.updated=old_worker is None
        owner=self
        class Handler(SimpleHTTPRequestHandler):
            def __init__(self,*args,**kwargs): super().__init__(*args,directory=str(root),**kwargs)
            def log_message(self,*args): pass
            def do_GET(self):
                path=urlsplit(self.path).path
                if path=='/worker-test.html':
                    body=b'<!doctype html><html lang="en"><meta charset="utf-8"><title>Local worker test</title><main>Worker upgrade test</main></html>'
                    self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
                if path=='/sw.js' and not owner.updated:
                    body=owner.old_worker.read_bytes();self.send_response(200);self.send_header('Content-Type','text/javascript');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
                if not (root/path.lstrip('/')).exists() and path not in ['/','/sw.js']:
                    body=(root/'404.html').read_bytes() if (root/'404.html').exists() else b'Not found'
                    self.send_response(404);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(body);return
                super().do_GET()
        self.http=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        assert self.http.server_port not in {8000,8001,8002,8080,8081,8082,8083,8085,9222,31460,50002}
        self.thread=threading.Thread(target=self.http.serve_forever,daemon=True);self.thread.start()
        self.url=f'http://127.0.0.1:{self.http.server_port}'
    def close(self): self.http.shutdown();self.http.server_close()

def run(args):
    evidence=args.evidence;evidence.mkdir(parents=True,exist_ok=True)
    result={'hub_local_links':inspect_links(args.hub),'ev_local_links':inspect_links(args.ev),'widths':[], 'physical_hardware_tested':False,'external_links_visited_by_browser':False}
    hub,ev=Server(args.hub),Server(args.ev)
    try:
      protected_paths = [p for p in args.ev.rglob('*') if p.is_file() and
        (str(p.relative_to(args.ev)).startswith(('ev-revival-local/','assets/')) or
         str(p.relative_to(args.ev)) in {'ev-revival-local.html','style.css'})]
      for file in protected_paths:
        expected = hashlib.sha256(file.read_bytes()).hexdigest()
        actual = hashlib.sha256()
        with urlopen(ev.url+'/'+quote(str(file.relative_to(args.ev))),timeout=15) as response:
          assert response.status==200
          while chunk:=response.read(1024*1024): actual.update(chunk)
        assert actual.hexdigest()==expected, f'HTTP download differs: {file}'
      result['protected_http_downloads_checked'] = len(protected_paths)
      with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for width in [360,768,1440]:
            context=browser.new_context(viewport={'width':width,'height':950},reduced_motion='reduce')
            errors=[];external=[]
            context.on('page',lambda page:page.on('pageerror',lambda e:errors.append(str(e))))
            def route(request):
                if urlsplit(request.request.url).hostname not in {'127.0.0.1','localhost'}:
                    external.append(request.request.url);request.abort()
                else: request.continue_()
            context.route('**/*',route)
            page=context.new_page()
            for name in ['index.html','projects.html','about.html','contact.html','privacy.html','terms.html']:
                page.goto(hub.url+'/'+name)
                assert page.locator('h1').count()==1
                assert not page.evaluate('document.documentElement.scrollWidth>innerWidth'),f'Hub overflow {width} {name}'
                if name in ['index.html','projects.html']:
                    assert page.locator('.project-card').count()==5
                    assert page.get_by_role('link',name='Explore EV Revival Local',exact=False).count()==1
                    assert page.get_by_role('link',name='Visit Silent Hello',exact=False).get_attribute('href')=='https://silenthello.co.uk/'
                    assert page.locator('a[href*="message-media-space"]').count()==1
                    assert page.locator('a[href*="/media.html"]').count()==0
                if name=='index.html':
                    if width==360:
                        toggle=page.locator('#menuToggle');toggle.click();assert toggle.get_attribute('aria-expanded')=='true';page.keyboard.press('Escape');assert toggle.get_attribute('aria-expanded')=='false'
                    page.screenshot(path=str(evidence/f'hub-{width}.png'),full_page=True)
            page.goto(ev.url+'/')
            page.wait_for_url('**/ev-revival-local.html')
            assert not page.evaluate('document.documentElement.scrollWidth>innerWidth'),f'Installer overflow {width}'
            assert 'serial' in page.evaluate('Object.keys(Object.getPrototypeOf(navigator))') or page.evaluate("'serial' in navigator")
            page.wait_for_function("Boolean(customElements.get('esp-web-install-button'))")
            assert page.locator('#flash-button').is_disabled()
            page.locator('#hardware-confirm').check();assert page.locator('#flash-button').is_disabled()
            page.locator('#data-loss-confirm').check();assert page.locator('#flash-button').is_enabled()
            assert page.locator('.desktop-nav a[href="https://jworldcreations.com/"]').count()==1
            assert page.locator('a[href*="evrevival.jworldcreations.com"]').count()==0
            assert page.locator('.chat-launcher').count()==0
            page.locator('a[href="#installation-help"]').last.click();assert page.locator('#help-details').get_attribute('open') is not None
            page.locator('a[href="#software-licences"]').first.click();assert page.locator('#software-licences').get_attribute('open') is not None
            if width==360:
                page.locator('[data-menu-open]').click();assert page.locator('[data-drawer]').get_attribute('aria-hidden')=='false';page.keyboard.press('Escape');assert page.locator('[data-drawer]').get_attribute('aria-hidden')=='true'
                page.locator('[data-menu-open]').click();page.locator('.drawer-links').get_by_role('link',name='Features',exact=True).click();assert page.locator('[data-drawer]').get_attribute('aria-hidden')=='true';assert page.url.endswith('#features')
            page.screenshot(path=str(evidence/f'installer-{width}.png'),full_page=True)
            for name in ['pricing.html','login.html','billing.html','ocpp.html','subscription-terms.html','cloud-closed.html','support.html','privacy.html','terms.html']:
                page.goto(ev.url+'/'+name)
                assert not page.evaluate('document.documentElement.scrollWidth>innerWidth'),f'EV overflow {width} {name}'
                assert page.locator('form,input[type=password],a[href*="evrevival.jworldcreations.com"]').count()==0
                if name in ['pricing.html','login.html','billing.html','ocpp.html','subscription-terms.html','cloud-closed.html']:
                    assert page.locator('meta[name=robots]').get_attribute('content')=='noindex, follow'
                    assert 'EV Revival Cloud has closed' in page.locator('h1').inner_text()
                if name=='cloud-closed.html':page.screenshot(path=str(evidence/f'closure-{width}.png'),full_page=True)
            # A static-host nested 404 must retain working root-relative navigation.
            response=page.goto(ev.url+'/account/registration')
            assert response.status==404
            assert page.locator('a[href="/ev-revival-local.html"]').count()>0
            assert page.locator('script[src="/script.js"]').count()==1
            assert not errors,errors
            assert not external,external
            result['widths'].append({'width':width,'layout':'passed','installer_gates':'passed','navigation':'passed','page_errors':0,'unexpected_external_requests':0})
            context.close()
        # Browser Web Crypto verifies actual pinned bytes, with no USB device or write.
        context=browser.new_context(service_workers='block')
        def protected_https(route):
            path=urlsplit(route.request.url)
            assert path.hostname=='ev.jworldcreations.com'
            file=args.ev/unquote(path.path).lstrip('/')
            assert file.is_file()
            route.fulfill(body=file.read_bytes(),content_type=mimetypes.guess_type(str(file))[0] or 'application/octet-stream')
        context.route('**/*',protected_https)
        page=context.new_page();page.goto('https://ev.jworldcreations.com/ev-revival-local.html')
        page.locator('#hardware-confirm').check();page.locator('#data-loss-confirm').check()
        page.wait_for_function('window.evRevivalPolicy')
        result['verified_binary_bytes']=page.evaluate("""async()=>{const m=await(await fetch('ev-revival-local/manifest.json')).json();const b=await window.evRevivalPolicy.prepare({chip:{CHIP_NAME:'ESP32'},getFlashSize:async()=>4096},m,false);return b[0].byteLength;}""")
        for chip,memory in [('ESP32-S3',4096),('ESP32',2048)]:
            assert page.evaluate("""async([chip,memory])=>{try{const m=await(await fetch('ev-revival-local/manifest.json')).json();await window.evRevivalPolicy.prepare({chip:{CHIP_NAME:chip},getFlashSize:async()=>memory},m,false);return false;}catch{return true;}}""",[chip,memory])
        page.route('**/*.bin',lambda route:route.fulfill(body=b'truncated',content_type='application/octet-stream'))
        assert 'size' in page.evaluate("""async()=>{try{const m=await(await fetch('ev-revival-local/manifest.json')).json();await window.evRevivalPolicy.prepare({chip:{CHIP_NAME:'ESP32'},getFlashSize:async()=>4096},m,false);}catch(e){return e.message;}}""")
        result['incompatible_hardware_and_truncated_binary_rejected']=True
        context.close()
        # Test upgrading the actual previous worker, including an old cached cloud page.
        if args.old_worker:
            worker_server=Server(args.ev,args.old_worker)
            try:
                context=browser.new_context();page=context.new_page();page.goto(worker_server.url+'/worker-test.html')
                page.evaluate("""async()=>{const r=await navigator.serviceWorker.register('/sw.js');await navigator.serviceWorker.ready;await new Promise(resolve=>{if(navigator.serviceWorker.controller)resolve();else navigator.serviceWorker.addEventListener('controllerchange',resolve,{once:true});});await(await caches.open('ev-revival-v2')).put('/pricing.html',new Response('OBSOLETE_CLOUD_PRICE'));await(await caches.open('unrelated-project')).put('/keep',new Response('keep'));}""")
                worker_server.updated=True
                page.evaluate("""async()=>{const r=await navigator.serviceWorker.getRegistration();await r.update();}""")
                page.wait_for_function("caches.keys().then(keys=>!keys.some(key=>key.startsWith('ev-revival-v')))")
                assert page.evaluate("caches.has('unrelated-project')")
                context.set_offline(True);page.goto(worker_server.url+'/pricing.html')
                assert 'EV Revival Cloud has closed' in page.locator('h1').inner_text()
                assert 'OBSOLETE_CLOUD_PRICE' not in page.content()
                result['actual_worker_upgrade_and_offline_cloud_cache_retirement']='passed'
                context.close()
            finally:worker_server.close()
        # Navigation remains accessible without JavaScript on the hub.
        context=browser.new_context(java_script_enabled=False,viewport={'width':360,'height':950});page=context.new_page();page.goto(hub.url+'/')
        assert page.locator('#primaryNav').is_visible()
        assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
        context.close();browser.close()
    finally:hub.close();ev.close()
    (evidence/'browser-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ['hub','ev','evidence']:parser.add_argument('--'+field,type=Path,required=True)
    parser.add_argument('--old-worker',type=Path)
    run(parser.parse_args())
