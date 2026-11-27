from pathlib import Path
from playwright.sync_api import sync_playwright
import os
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox','--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':390,'height':844})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 mock='''
 window.fake={rms:0, speaking:false, tracks:0, recorded:0, requests:0, fail:false, empty:false, overlap:false, contexts:0, resumes:0, blocked:false,holdMic:false,holdStop:false,holdFetch:false,denied:false,badJSON:false};
 const realTimeout=window.setTimeout.bind(window);window.setTimeout=(fn,ms,...args)=>realTimeout(fn,[20000,45000,5000].includes(ms)?250:ms,...args);
 const f=window.fake;
 Object.defineProperty(navigator,'mediaDevices',{value:{enumerateDevices:async()=>[{kind:'audioinput',deviceId:'physical',label:'Physical microphone'}],getUserMedia:async()=>{if(f.denied)throw new DOMException("Permission denied","NotAllowedError");if(f.holdMic)await new Promise(resolve=>f.releaseMic=resolve);if(f.speaking)f.overlap=true;f.tracks++;let stopped=false;const track={label:'Physical microphone',getSettings:()=>({deviceId:'physical'}),stop(){if(!stopped){stopped=true;f.tracks--;}},addEventListener(){}};return {getTracks:()=>[track],getAudioTracks:()=>[track]};}}});
 window.AudioContext=class {constructor(){f.contexts++;this.state='suspended';}resume(){f.resumes++;if(f.blocked)return new Promise(()=>{});this.state='running';return Promise.resolve();}close(){this.state='closed';return Promise.resolve();}createAnalyser(){return {fftSize:1024,getFloatTimeDomainData:a=>a.fill(f.rms)};}createMediaStreamSource(){return {connect(){}};}};
 window.MediaRecorder=class {constructor(){this.state='inactive';this.mimeType='audio/webm';}start(){this.state='recording';f.recorded++;}stop(){this.state='inactive';if(f.holdStop)return;queueMicrotask(()=>{this.ondataavailable?.({data:new Blob(['fake'],{type:'audio/webm'})});this.onstop?.();});}};
 window.SpeechSynthesisUtterance=class {constructor(text){this.text=text;}};
 let voiceTimer;Object.defineProperty(window,'speechSynthesis',{value:{cancel(){clearTimeout(voiceTimer);f.speaking=false;},speak(u){if(f.tracks)f.overlap=true;f.speaking=true;voiceTimer=setTimeout(()=>{f.speaking=false;u.onend?.();},150);}}});
 window.fetch=async()=>{f.requests++;if(f.holdFetch)await new Promise(resolve=>f.releaseFetch=resolve);if(f.badJSON)return {ok:false,status:413,json:async()=>{throw Error('not JSON');}};return {ok:!f.fail,json:async()=>f.fail?{error:'test failure'}:f.empty?{text:''}:{text:'Um, take your analgesics as prescribed.',words:[{word:'analgesics',probability:.4}],speechSeconds:4}};};
 '''
 html=(root/'templates/index.html').read_text().replace('<script src="/static/feedback.js"></script>', '<script>'+ (root/'static/feedback.js').read_text()+'</script>').replace('<script src="/static/voice.js?v=5.2"></script>', '<script>'+ (root/'static/voice.js').read_text()+'</script>')
 html=html.replace('<link rel="stylesheet" href="/static/phase6.css?v=6">','<style>'+ (root/'static/phase6.css').read_text()+'</style>')
 page.set_content(html.replace('<head>','<head><script>'+mock+'</script>'),wait_until='load')
 def responsive():
  for w in (320,360,390,768,1280):
   page.set_viewport_size({'width':w,'height':844})
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),f'Horizontal overflow at {w}'
  page.set_viewport_size({'width':390,'height':844})
 responsive()
 def wait_state(s):page.wait_for_function('(s)=>document.querySelector("#phaseState").textContent===s',arg=s,timeout=5000)
 def open_patient():page.locator('#cards button').first.click();page.locator('#begin').click();wait_state('Ready')
 def turn():
  page.evaluate('fake.rms=.08');page.wait_for_timeout(450);page.evaluate('fake.rms=.0044');page.wait_for_function('fake.requests>0');

 # Independent regression tests for interruption and timeout paths.
 open_patient();page.evaluate('fake.holdMic=true');page.locator('#devices').click();page.wait_for_function("document.querySelector('#status').textContent.includes('setup timed out')");wait_state('Ready');page.evaluate('fake.holdMic=false;fake.releaseMic()');page.wait_for_timeout(100);assert page.evaluate('fake.tracks')==0;page.evaluate('fake.denied=true');page.locator('#autoStart').click();page.wait_for_function("document.querySelector('#status').textContent.includes('NotAllowedError')");wait_state('Your turn');assert page.locator('#textFallback').is_visible()
 page.evaluate('fake.denied=false;fake.holdMic=true');page.locator('#autoStart').click();page.wait_for_function("document.querySelector('#status').textContent.includes('permission timed out')");assert page.locator('#textFallback').is_visible();page.evaluate('fake.holdMic=false;fake.releaseMic()');page.wait_for_timeout(100);assert page.evaluate('fake.tracks')==0
 page.evaluate('fake.holdStop=true');page.locator('#start').click();wait_state('Listening');page.locator('#stop').click();page.wait_for_function("document.querySelector('#status').textContent.includes('Recording did not finish')");assert page.evaluate('fake.tracks')==0;assert page.locator('#textFallback').is_visible()
 page.evaluate('fake.holdStop=false;fake.badJSON=true');page.locator('#start').click();wait_state('Listening');page.locator('#stop').click();wait_state('Your turn');assert 'Recording too large' in page.locator('#status').inner_text()
 page.evaluate('fake.badJSON=false;fake.holdFetch=true');page.locator('#start').click();wait_state('Listening');page.locator('#stop').click();page.wait_for_function("document.querySelector('#status').textContent.includes('Transcription timed out')");assert page.evaluate('fake.tracks')==0;page.evaluate('fake.holdFetch=false;fake.releaseFetch()');page.wait_for_timeout(100);assert page.evaluate("turns.filter(t=>t.role==='nurse').length")==0
 # A successful turn is preserved when a later request is interrupted.
 page.locator('#start').click();wait_state('Listening');page.locator('#stop').click();wait_state('Your turn');assert page.evaluate("turns.filter(t=>t.role==='nurse').length")==1
 page.evaluate('fake.holdFetch=true');page.locator('#start').click();wait_state('Listening');page.locator('#stop').click();page.wait_for_function('typeof fake.releaseFetch === "function" && pending!==null');page.evaluate("window.dispatchEvent(new Event('offline'))");wait_state('Your turn');assert 'Connection lost' in page.locator('#status').inner_text();assert page.locator('#textFallback').is_visible();page.evaluate('fake.holdFetch=false;fake.releaseFetch()');page.wait_for_timeout(100);assert page.evaluate("turns.filter(t=>t.role==='nurse').length")==1
 page.evaluate("window.dispatchEvent(new Event('online'))");assert 'Connection restored' in page.locator('#status').inner_text();page.locator('#autoStart').click();wait_state('Listening');page.evaluate("Object.defineProperty(document,'hidden',{configurable:true,value:true});document.dispatchEvent(new Event('visibilitychange'))");wait_state('Your turn');assert page.evaluate('fake.tracks')==0;assert 'tab was hidden' in page.locator('#status').inner_text();page.evaluate("Object.defineProperty(document,'hidden',{configurable:true,value:false});document.dispatchEvent(new Event('visibilitychange'))")
 page.locator('#endSession').click();assert page.locator('#summary').is_visible();assert 'analgesics' in page.locator('#summaryHistory').inner_text();page.locator('#deleteSession').click();assert page.locator('#home').is_visible();assert page.evaluate('turns.length')==0;assert page.locator('#summaryHistory').inner_text()=='';assert not errors,errors
 print('PASS: permission denied/timeout, late mic cleanup, recorder stop timeout, HTTP 413, transcription timeout and stale reply rejection, offline/online recovery, tab-hide pause, feedback preservation and deletion.')
 b.close()
