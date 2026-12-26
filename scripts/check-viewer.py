"""Exercise the static viewer in Chromium and capture matching CAD turntables."""
import argparse
import base64
import contextlib
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import io
from pathlib import Path
from threading import Thread

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

parser=argparse.ArgumentParser()
parser.add_argument('--browser',help='Chromium or Edge executable path')
parser.add_argument('--capture',action='store_true',help='Generate README animations')
parser.add_argument('--stills',action='store_true',help='Generate top, bottom and exploded renders')
args=parser.parse_args()

with ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=ROOT)) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/'
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=args.browser,headless=True,args=['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        page=browser.new_page(viewport={'width':1280,'height':850},device_scale_factor=1)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        for board in ('quadlink','stm32'):
            page.goto(f'{url}?board={board}&capture=1')
            page.wait_for_selector('body[data-ready=true]',timeout=65000)
            refs=page.locator('#component option').all()
            assert len(refs)>20,(board,len(refs))
            for view in ('top','bottom','front','side','iso'):
                page.locator(f'[data-view={view}]').click()
            page.locator('#projection').click()
            assert page.locator('#projection').inner_text()=='Perspective'
            page.locator('#projection').click()
            page.locator('#spin').click()
            assert page.locator('#spin').get_attribute('aria-pressed')=='true'
            page.locator('#reset').click()
            page.locator('#component').select_option(index=1)
            assert 'Footprint' in page.locator('#part-info').inner_text()
            page.locator('#top').uncheck()
            page.locator('#top').check()
            if page.locator('#mask').is_visible():
                page.locator('#mask').uncheck()
                page.locator('#mask').check()
            assert page.locator('#copper').is_visible(), board
            page.locator('#copper').check()
            page.locator('#copper').uncheck()
            page.locator('#explode').evaluate("(x)=>{x.value=70;x.dispatchEvent(new Event('input'))}")
            page.locator('#reset').click()
            assert page.locator('#explode').input_value()=='0'
            for idx in range(page.locator('#drawing option').count()):
                page.locator('#drawing').select_option(index=idx)
                page.wait_for_function("document.getElementById('preview').complete && document.getElementById('preview').naturalWidth>0")
            page.locator('#drawing').select_option(index=0)
            page.locator('#theme').click()
            page.locator('#theme').click()
            rect=page.locator('canvas').bounding_box()
            x,y=rect['x']+rect['width']/2,rect['y']+rect['height']/2
            page.mouse.move(x,y);page.mouse.wheel(0,-150)
            page.mouse.down(button='right');page.mouse.move(x+30,y+14,steps=4);page.mouse.up(button='right')
            page.locator('#reset').click()
            page.locator('#full').click()
            if page.evaluate('Boolean(document.fullscreenElement)'):
                page.evaluate('document.exitFullscreen()')
            page.set_viewport_size({'width':390,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.set_viewport_size({'width':1280,'height':850})
            if args.capture or args.stills:
                page.locator('#component').select_option(value='')
                page.add_style_tag(content='#viewport {width:540px;height:380px;min-height:0}')
                page.wait_for_function("document.querySelector('canvas').width===540")
            if args.stills:
                for name, view in [('top', 'top'), ('bottom', 'bottom'), ('exploded', 'iso')]:
                    page.locator(f'[data-view={view}]').click()
                    if name == 'exploded':
                        page.locator('#explode').evaluate("(x)=>{x.value=60;x.dispatchEvent(new Event('input'))}")
                    encoded=page.evaluate("""() => new Promise(resolve => requestAnimationFrame(() =>
                        requestAnimationFrame(() => resolve(document.querySelector('canvas').toDataURL('image/png').split(',')[1]))))""")
                    still=Image.open(io.BytesIO(base64.b64decode(encoded))).convert('RGB')
                    still.save(ROOT/'assets'/f'{board}-{name}.webp',quality=88,method=5)
                page.locator('#reset').click()
            if args.capture:
                frames=[]
                for i in range(40):
                    encoded=page.evaluate("(t)=>{window.captureFrame(t);return document.querySelector('canvas').toDataURL('image/png').split(',')[1]}",i/40)
                    frames.append(Image.open(io.BytesIO(base64.b64decode(encoded))).convert('RGB'))
                frames[0].save(ROOT/'assets'/f'{board}-render.webp',quality=87,method=5)
                frames[0].save(ROOT/'assets'/f'{board}-rotation.webp',save_all=True,append_images=frames[1:],duration=100,loop=0,quality=82,method=5)
            print(board,len(refs)-1,'selectable components; browser checks passed',flush=True)
        assert not errors, errors
        browser.close()
    server.shutdown()
