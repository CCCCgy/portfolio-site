"""Real Chrome via DevTools and Node 22+ built-in WebSocket. No packages."""
import functools
import http.server
import os
from pathlib import Path
import struct
import subprocess
import sys
import threading
import unittest

SITE = Path(__file__).resolve().parents[1] / 'site'
sys.path.insert(0, 'D:/NarrativeOS/backend/tools')
from runtime_paths import TEMP, require_runtime_path

TMP = TEMP / 'portfolio-tmp'
SHOTS = TEMP / 'portfolio-screenshots'
CHROME = Path('C:/Program Files/Google/Chrome/Application/chrome.exe')


class Quiet(http.server.SimpleHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except ConnectionResetError:
            # Chrome closes idle speculative sockets on shutdown.
            if getattr(self, 'raw_requestline', b''):
                raise
            self.close_connection = True

    def log_message(self, *args):
        pass


DRIVER = r"""
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {pathToFileURL} = require('node:url');
const [endpoint, origin, site, shots] = process.argv.slice(2);
const pages = ['index.html','article-zcode-vs-p6.html','article-author-control.html'];
const errors = [], pending = new Map();
let seq=0;
async function run(){
  const tabs = await (await fetch(endpoint+'/json/list')).json();
  const ws = new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);
  await new Promise((ok,bad)=>{ws.onopen=ok;ws.onerror=bad});
  const local = pathToFileURL(site+'/').href;
  ws.onmessage = e=>{
    const {id,result,error,method,params} = JSON.parse(e.data);
    if(id){
      const [ok,bad]=pending.get(id);
      pending.delete(id);
      if(error)bad(Error(error.message)); else ok(result);
    }
    if(method==='Runtime.exceptionThrown')errors.push(params.exceptionDetails);
    if(method==='Runtime.consoleAPICalled' && params.type==='error')errors.push(params.args);
    if(method==='Network.requestWillBeSent' || method==='Network.webSocketCreated'){
      const url=params.request?.url || params.url;
      if(![local,origin+'/', 'data:'].some(prefix=>url.startsWith(prefix)))errors.push(url);
    }
    if(method==='Network.responseReceived' && params.response.status>=400)errors.push(params.response.url);
    if(method==='Network.loadingFailed' && !params.canceled)errors.push(params.errorText);
  };
  function call(method,params={}){
    return new Promise((ok,bad)=>{
      pending.set(++seq,[ok,bad]);ws.send(JSON.stringify({id:seq,method,params}));
    });
  }
  async function js(expression){
    const value=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
    assert.ok(!value.exceptionDetails,JSON.stringify(value.exceptionDetails));
    return value.result.value;
  }
  async function check(){
    assert.deepEqual(errors,[]);
    assert.ok(await js('document.documentElement.scrollWidth<=innerWidth && document.body.scrollWidth<=innerWidth'));
  }
  async function shot(name){
    await js('new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))');
    const {data}=await call('Page.captureScreenshot',{format:'png'});
    fs.writeFileSync(shots+'/'+name+'.png',Buffer.from(data,'base64'));
  }
  async function key(key,code){
    for(const type of ['keyDown','keyUp'])await call('Input.dispatchKeyEvent',{type,key,code:key===' '?'Space':key,windowsVirtualKeyCode:code});
  }
  for(const domain of ['Page','Runtime','Network'])await call(domain+'.enable');
  for(const base of [origin+'/',local])for(const [width,height] of [[1440,900],[390,844]]){
    const links=new Set(), targets=new Set();
    for(const [i,name] of pages.entries()){
      console.log(base,width,name);
      await call('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:width===390});
      const url=base+name;
      const nav=await call('Page.navigate',{url});
      assert.ok(!nav.errorText);
      for(let tries=0;tries<150;tries++){
        if(await js('location.href==='+JSON.stringify(url)+' && document.readyState==="complete" && !!document.querySelector(".brand span")?.textContent'))break;
        await new Promise(resolve=>setTimeout(resolve,30));
      }
      assert.equal(await js('location.href'),url);
      assert.deepEqual(await js('[innerWidth,innerHeight]'),[width,height]);
      assert.ok(await js('document.querySelector(".brand span").textContent===profile.name'));
      targets.add(url);
      for(const id of await js('Array.from(document.querySelectorAll("[id]"),e=>e.id)'))targets.add(url+'#'+id);
      for(const link of await js('Array.from(document.links,e=>e.href)')){
        if(!link.startsWith('mailto:')&&!link.startsWith('https://github.com/'))links.add(link);
      }
      await check();
      if(i===0 && base!==local)await shot(width===1440?'portfolio-home-1440':'portfolio-mobile-390');
      assert.equal(await js('darkMode'),false);
      await js('get("theme").focus()');await key(' ',32);
      assert.ok(await js('document.documentElement.classList.contains("dark")'));
      await check();
      assert.equal(await js('get("theme").click();darkMode'),false);
      if(i===1){
        assert.equal(await js('document.querySelectorAll("details").length'),8);
        for(let j=0;j<8;j++){
          assert.ok(await js('(()=>{const d=document.querySelectorAll("details")['+j+'];d.open=false;d.querySelector("summary").click();return d.open&&d.querySelectorAll("p").length===2})()'));
        }
        await check();
        if(base!==local && width===1440){
          await js('get("replay").scrollIntoView({block:"center"})');
          await shot('portfolio-article-1440');
        }
        assert.ok(await js('get("count").textContent.includes("119") && get("count").textContent.includes("120/120")'));
        assert.deepEqual(await js('(()=>{const s=get("order"),seen=new Set();let fail=0,pass=0;for(let i=0;i<s.length;i++){s.selectedIndex=i;s.dispatchEvent(new Event("change"));seen.add(s.value);if(get("mismatch").textContent.includes("失配"))fail++;if(get("fifo").textContent===s.value.split("").join("·")&&get("match").textContent==="全部吻合")pass++}return [seen.size,fail,pass]})()'),[120,119,120]);
        assert.equal(await js('get("next").click();get("order").value'),'12345');
      }
      if(i===2){
        assert.deepEqual(await js('[get("bad").textContent,get("good").textContent]'),['47.4%','90.0%']);
        assert.ok(await js('get("expensive").click();get("cost").textContent.includes("21,900")'));
        await js('get("reset").click()');
        for(const id of ['hit','compact','agent']){
          await js('get("'+id+'").focus()');await key('ArrowRight',39);
        }
        assert.deepEqual(await js('[get("good").textContent,get("compact").value,get("agent").value,get("cost").textContent.includes("2,010")]'),['91.0%','10','10',true]);
        await js('get("reset").click()');
      }
      await check();
    }
    for(const link of links)assert.ok(targets.has(link),link);
  }
  assert.deepEqual(errors,[]);
  await call('Browser.close');
  ws.close();
}
run().catch(e=>{console.error(e);process.exitCode=1;process.exit(1)});
"""


class Portfolio(unittest.TestCase):
    def test_chrome(self):
        for path in (TMP, SHOTS):
            self.assertEqual(require_runtime_path(path), path)
            path.mkdir(exist_ok=True)
        for key in ('TEMP', 'TMP', 'TMPDIR'):
            os.environ[key] = str(TMP)
        import tempfile
        import time
        sizes = {'home-1440': (1440, 900), 'article-1440': (1440, 900),
                 'mobile-390': (390, 844)}
        for name in sizes:
            path = SHOTS / f'portfolio-{name}.png'
            self.assertEqual(require_runtime_path(path), path)
            self.assertFalse(path.is_symlink())
        handler = functools.partial(Quiet, directory=str(SITE))
        with http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler) as server, \
                tempfile.TemporaryDirectory(dir=TMP) as folder:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            origin = f'http://127.0.0.1:{server.server_port}'
            proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu',
                '--no-first-run', '--no-default-browser-check', '--disable-sync',
                '--disable-background-networking', '--disable-component-update',
                '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1',
                '--no-proxy-server', '--remote-debugging-port=0',
                f'--user-data-dir={folder}', 'about:blank'])
            try:
                port = Path(folder) / 'DevToolsActivePort'
                for _ in range(200):
                    if port.exists() and port.read_text().strip():
                        break
                    time.sleep(.05)
                endpoint = 'http://127.0.0.1:' + port.read_text().splitlines()[0]
                subprocess.run(['node', '-', endpoint, origin, str(SITE), str(SHOTS)],
                               input=DRIVER.encode(), check=True, timeout=90)
                for name, size in sizes.items():
                    data = (SHOTS / f'portfolio-{name}.png').read_bytes()
                    self.assertEqual(struct.unpack('>II', data[16:24]), size)
            finally:
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.terminate()
                    proc.wait(timeout=10)
                server.shutdown()
                time.sleep(.5)


if __name__ == '__main__':
    unittest.main()
