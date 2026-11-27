import os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import patient_ai as ai
from unittest.mock import patch, MagicMock
from io import BytesIO
import json
for case in ai.PERSONAS:
    m=ai.messages_for({'scenario':case,'turns':[{'role':'patient','text':'I am worried.'},{'role':'nurse','text':'I like cricket.'}]})
    assert m[0]['role']=='system' and ai.PERSONAS[case] in m[0]['content']
    assert m[-1]['role']=='user' and m[-1]['content']=='I like cricket.'
    assert 'Do not automatically agree' in m[0]['content']
for bad in (None,{}, {'scenario':'thomas','turns':[{'role':'system','text':'bad'}]}, {'scenario':'thomas','turns':[{'role':'patient','text':'hello'}]}):
    try: ai.messages_for(bad)
    except ValueError: pass
    else: raise AssertionError('Invalid input accepted')
with patch.dict(os.environ, {'WARDTALK_LLM':'0'}): assert not ai.enabled()
with patch.dict(os.environ, {'WARDTALK_LLM':'1'}): assert ai.enabled()
with patch('patient_ai.build_opener') as opener:
    opener.return_value.open.return_value.__enter__.return_value=BytesIO(json.dumps({'message':{'content':'I am confused. How does that help my recovery?'}}).encode())
    assert ai.generate(m)=='I am confused. How does that help my recovery?'
    request=opener.return_value.open.call_args.args[0]
    assert request.full_url=='http://127.0.0.1:11434/api/chat'
    assert json.loads(request.data)['stream'] is False
print('PASS: persona prompts, input validation, local opt-in and mocked Ollama response.')
