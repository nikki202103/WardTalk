from pathlib import Path
from playwright.sync_api import sync_playwright
import os
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox','--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':390,'height':844})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 mock='''
 window.fake={rms:0, speaking:false, tracks:0, recorded:0, requests:0, fail:false, empty:false, overlap:false, contexts:0, resumes:0, blocked:false};
 const f=window.fake;
 Object.defineProperty(navigator,'mediaDevices',{value:{enumerateDevices:async()=>[{kind:'audioinput',deviceId:'physical',label:'Physical microphone'}],getUserMedia:async()=>{if(f.speaking)f.overlap=true;f.tracks++;let stopped=false;const track={label:'Physical microphone',getSettings:()=>({deviceId:'physical'}),stop(){if(!stopped){stopped=true;f.tracks--;}},addEventListener(){}};return {getTracks:()=>[track],getAudioTracks:()=>[track]};}}});
 window.AudioContext=class {constructor(){f.contexts++;this.state='suspended';}resume(){f.resumes++;if(f.blocked)return new Promise(()=>{});this.state='running';return Promise.resolve();}close(){this.state='closed';return Promise.resolve();}createAnalyser(){return {fftSize:1024,getFloatTimeDomainData:a=>a.fill(f.rms)};}createMediaStreamSource(){return {connect(){}};}};
 window.MediaRecorder=class {constructor(){this.state='inactive';this.mimeType='audio/webm';}start(){this.state='recording';f.recorded++;}stop(){this.state='inactive';queueMicrotask(()=>{this.ondataavailable?.({data:new Blob(['fake'],{type:'audio/webm'})});this.onstop?.();});}};
 window.SpeechSynthesisUtterance=class {constructor(text){this.text=text;}};
 let voiceTimer;Object.defineProperty(window,'speechSynthesis',{value:{cancel(){clearTimeout(voiceTimer);f.speaking=false;},speak(u){if(f.tracks)f.overlap=true;f.speaking=true;voiceTimer=setTimeout(()=>{f.speaking=false;u.onend?.();},150);}}});
 window.fetch=async()=>{f.requests++;return {ok:!f.fail,json:async()=>f.fail?{error:'test failure'}:f.empty?{text:''}:{text:'Um, take your analgesics as prescribed.',words:[{word:'analgesics',probability:.4}],speechSeconds:4}};};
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
 open_patient();responsive();page.locator('#devices').click();wait_state('Ready');assert page.locator('#mic').input_value()=='physical'
 page.evaluate('fake.rms=.0024');page.locator('#autoStart').click();wait_state('Listening');turn();page.wait_for_function('fake.recorded>=2');wait_state('Listening');assert page.evaluate('fake.overlap') is False
 assert 'analgesics' in page.locator('#transcript').inner_text();assert page.evaluate('fake.tracks')==1;assert page.evaluate('fake.contexts')==1;assert page.evaluate('fake.resumes')==1
 page.locator('#pauseAuto').click();wait_state('Your turn');assert page.evaluate('fake.tracks')==0
 page.locator('#start').click();wait_state('Listening');page.locator('#stop').click();wait_state('Your turn');assert page.evaluate('fake.requests')==2
 page.locator('#endSession').click();assert page.locator('#summary').is_visible();responsive();assert 'analgesic' in page.locator('#jargonFeedback').inner_text().lower();assert 'may be unclear' in page.locator('#unclearFeedback').inner_text();assert page.locator('#fillers').inner_text()=='2'
 page.locator('#deleteSession').click();assert page.locator('#home').is_visible();assert page.locator('#summaryHistory').inner_text()==''
 open_patient();page.locator('#autoStart').click();wait_state('Listening');page.evaluate('deadline=Date.now()-1;updateClock()');assert page.locator('#summary').is_visible();assert 'Time is up' in page.locator('#endNote').inner_text();assert page.evaluate('fake.tracks')==0
 page.locator('#summaryHome').click();open_patient();page.evaluate('fake.fail=true');page.locator('#autoStart').click();wait_state('Listening');page.locator('#stop').click();wait_state('Your turn');assert 'Transcription unavailable' in page.locator('#status').inner_text();assert page.locator('#textFallback').is_visible();assert page.evaluate('fake.tracks')==0
 page.evaluate('fake.fail=false;fake.empty=true');page.locator('#autoStart').click();wait_state('Listening');page.locator('#stop').click();page.wait_for_function('fake.recorded>=7');wait_state('Listening');page.locator('#stop').click();wait_state('Your turn');assert page.locator('#textFallback').is_visible();assert page.locator('#autoStart').is_enabled()
 page.locator('#typed').fill('I understand your concern.');page.locator('#sendText').click();wait_state('Your turn');page.locator('#endSession').click();assert 'typed' in page.locator('#summaryHistory').inner_text();assert not errors,errors
 page.locator('#summaryHome').click();open_patient();page.evaluate('fake.blocked=true;fake.empty=false');page.locator('#autoStart').click();page.wait_for_function("document.querySelector('#status').textContent.includes('Audio analyser could not start')",timeout=8000);wait_state('Your turn');assert page.evaluate('fake.tracks')==0;page.locator('#start').click();wait_state('Listening');page.locator('#stop').click();wait_state('Your turn');assert 'analgesics' in page.locator('#transcript').inner_text();page.locator('#endSession').click();assert page.locator('#summary').is_visible();assert not errors,errors
 print('PASS: mobile viewport, physical selection, automatic turn and restart, no overlap, pause, manual recording, feedback, delete, timeout cleanup, failed transcription, two empty turns, typed fallback, shared context reuse and blocked analyser manual fallback.')
 b.close()
