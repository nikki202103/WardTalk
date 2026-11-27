"""Unit tests for the additive backend payload using a fake recogniser.
Run with the WardTalk virtual environment, no model download needed.
"""
import sys
from pathlib import Path
from types import SimpleNamespace as Obj
from io import BytesIO
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app as ward


def segment(text, start, end, words=None):
    return Obj(text=text,start=start,end=end,words=words)


def test_metadata():
    s=[segment('hello',0,2,[Obj(word='hello',probability=.4)]),segment('again',1,3,[Obj(word='again',probability=float('nan'))]),segment('world',4,6)]
    result=ward.feedback_metadata(s)
    assert result['speechSeconds']==5
    assert result['words']==[{'word':'hello','probability':.4},{'word':'again','probability':None}]
    assert ward.feedback_metadata([])=={'words':[],'speechSeconds':None}


class FakeModel:
    def __init__(self, fail_alignment=False):
        self.fail_alignment=fail_alignment
        self.calls=[]
    def transcribe(self,audio,**opts):
        assert audio.read()==b'fake audio'
        self.calls.append(opts)
        if self.fail_alignment and opts.get('word_timestamps'):
            def broken():
                raise ValueError('simulated alignment failure')
                yield
            return broken(),None
        words=[Obj(word=' hello',probability=.5)] if opts.get('word_timestamps') else None
        return iter([segment(' hello',0,2,words)]),None


def test_route():
    client=ward.app.test_client()
    assert client.post('/transcribe').status_code==400
    assert client.get('/').status_code==200
    assert client.get('/static/feedback.js').status_code==200
    for fail in (False,True):
        ward.model=FakeModel(fail)
        result=client.post('/transcribe',data={'audio':(BytesIO(b'fake audio'),'audio.webm')})
        assert result.status_code==200
        assert result.json['text']=='hello'
        assert result.json['speechSeconds']==2
        assert len(ward.model.calls)==(2 if fail else 1)
        assert len(result.json['words'])==(0 if fail else 1)
        assert ward.model.calls[-1]['language']=='en'
        assert ward.model.calls[-1]['vad_filter'] is True

if __name__=='__main__':
    test_metadata();test_route();print('PASS: backend metadata, endpoint compatibility, optional alignment fallback and static file routes (fake model).')
