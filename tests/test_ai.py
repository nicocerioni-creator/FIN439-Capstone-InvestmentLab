"""All AI responses here are SYNTHETIC fixtures, not genuine model outputs."""
from copy import deepcopy
import json
import pytest
import requests
from lab.assistant import evidence_packet, build_prompt, validate_output, call_purdue, list_models, AIError
from lab.storage import read_case
from lab.workflow import run_case


@pytest.fixture
def packet():
    case=read_case()
    return evidence_packet(case,run_case(case))


def fixture_response(packet):
    return {'case_hash':packet['case_hash'],
     'facts':[{'evidence_id':key,'value':packet['evidence'][key]['value'],'unit':packet['evidence'][key]['unit'],'text':'Synthetic fixture interpretation.'} for key in ('MSFT.fair_value','MSFT.margin_of_safety')],
     'bull_case':[{'text':'The hypothetical margin supports further research.','evidence_ids':['MSFT.margin_of_safety']}],
     'bear_case':[{'text':'Synthetic inputs cannot establish a real investment thesis.','evidence_ids':['MSFT.fair_value']}],
     'assumptions':['Cash flows are research assumptions.'], 'open_questions':['Which inputs can the analyst verify?'],
     'investment_signal':packet['evidence']['screen.signal']['value'],'system_use':'defer'}


def test_valid_fixture_accepted_and_packet_bounded(packet):
    assert validate_output(json.dumps(fixture_response(packet)),packet)['accepted']
    assert 'EVIDENCE PACKET' in build_prompt(packet)
    assert 'GENAI_API_KEY' not in build_prompt(packet)
    assert 'goal.required_annual_return' in packet['evidence']


@pytest.mark.parametrize('mutation', ['missing_field','bad_reference','bad_number','bad_unit','signal_override','stale_case','unsupported_numeric_text','approval','empty_bear','bad_type'])
def test_guard_rejects_whole_briefing(packet,mutation):
    output=fixture_response(packet)
    if mutation=='missing_field':del output['assumptions']
    elif mutation=='bad_reference':output['facts'][0]['evidence_id']='invented'
    elif mutation=='bad_number':output['facts'][0]['value']=99999
    elif mutation=='bad_unit':output['facts'][0]['unit']='percent'
    elif mutation=='signal_override':output['investment_signal']='BUY NOW'
    elif mutation=='stale_case':output['case_hash']='old'
    elif mutation=='unsupported_numeric_text':output['bull_case'][0]['text']='Guaranteed 100% return.'
    elif mutation=='approval':output['system_use']='approve'
    elif mutation=='empty_bear':output['bear_case']=[]
    else:output['facts'][0]['value']=str(output['facts'][0]['value'])
    guard=validate_output(json.dumps(output),packet)
    assert not guard['accepted'] and guard['output'] is None


@pytest.mark.parametrize('raw',['not json','{}','null','{"case_hash":"a","case_hash":"b"}','{"x":NaN}'])
def test_malformed_json_fails(packet,raw):
    assert not validate_output(raw,packet)['accepted']


def test_missing_credentials_never_sends_request(monkeypatch):
    monkeypatch.delenv('GENAI_API_KEY',raising=False)
    monkeypatch.setattr(requests,'request',lambda *a,**k:pytest.fail('Network must not be called'))
    with pytest.raises(AIError,match='missing'):
        call_purdue('prompt','synthetic-test-model')


def test_network_error_null_http_error_and_bad_payload(monkeypatch):
    monkeypatch.setenv('GENAI_API_KEY','SYNTHETIC_TEST_KEY_NEVER_REAL')
    def fail(*a,**k):raise requests.Timeout('do not expose body')
    monkeypatch.setattr(requests,'request',fail)
    with pytest.raises(AIError,match='network/timeout'):
        call_purdue('prompt','fixture')
    class Response:
        status_code=200
        def json(self):return None
    monkeypatch.setattr(requests,'request',lambda *a,**k:Response())
    with pytest.raises(AIError,match='null'):
        call_purdue('prompt','fixture')
    Response.status_code=401
    with pytest.raises(AIError,match='HTTP 401'):
        call_purdue('prompt','fixture')
    Response.status_code=200
    Response.json=lambda self:{'choices':[]}
    with pytest.raises(AIError,match='no usable'):
        call_purdue('prompt','fixture')


def test_model_listing_real_shape_synthetic_transport(monkeypatch):
    monkeypatch.setenv('GENAI_API_KEY','SYNTHETIC_TEST_KEY_NEVER_REAL')
    class Response:
        status_code=200
        def json(self):return {'data':[{'id':'fixture-model'}]}
    monkeypatch.setattr(requests,'request',lambda *a,**k:Response())
    assert list_models()==['fixture-model']


def test_ai_guard_has_committee_packet_effect(packet):
    from lab.assistant import make_record, committee_status
    case=read_case()
    result=run_case(case)
    assert committee_status(result,[]).startswith('INCOMPLETE')
    valid=make_record(packet,build_prompt(packet),json.dumps(fixture_response(packet)),'SYNTHETIC FIXTURE','Manual paste')
    assert 'challenge' in committee_status(result,[valid])
    valid['human_challenge']={'check':'Synthetic test check, not an actual analyst challenge'}
    assert committee_status(result,[valid]).startswith('READY FOR ANALYST REVIEW ONLY')
    invalid=deepcopy(valid)
    invalid['validation']['accepted']=False
    assert committee_status(result,[invalid]).startswith('INCOMPLETE')
    result['investment']['eligible']=False
    assert committee_status(result,[valid]).startswith('RESTRICTED REVIEW')
