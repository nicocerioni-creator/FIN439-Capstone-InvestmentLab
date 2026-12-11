"""Artificial runner-mechanics tests. Never executes a financial model."""
from argparse import Namespace
import json
from types import SimpleNamespace
import pytest
from scripts import run_locked_experiment as runner


def setup_run(tmp_path,monkeypatch,count):
    monkeypatch.chdir(tmp_path)
    prediction=b'Artificial test prediction for verifying publication mechanics only. No financial forecast or student evidence.'
    before={'schema_version':1,'x':1,'y':2}
    after={'schema_version':1,'x':3,'y':4}
    for name,obj in [('before.json',before),('after.json',after)]:
        (tmp_path/name).write_text(json.dumps(obj))
    (tmp_path/'prediction.txt').write_bytes(prediction)
    def git(command,**kwargs):
        if command[:2]==['git','show'] and '--format=%cI' in command:
            return '2026-01-01T00:00:00+00:00\n'
        spec=command[-1]
        return prediction if spec.endswith(':prediction.txt') else (tmp_path/'before.json').read_bytes()
    monkeypatch.setattr(runner.subprocess,'check_output',git)
    monkeypatch.setattr(runner.requests,'get',lambda *a,**k:SimpleNamespace(status_code=200,content=prediction))
    calls=[]
    def fake_model(case):
        calls.append(case)
        return {'investment':{'signal':'ARTIFICIAL MECHANICS TEST'}}
    monkeypatch.setattr(runner,'run_case',fake_model)
    args=Namespace(prediction_commit='a'*40,first_prediction_commit='b'*40,prediction_file='prediction.txt',
        before='before.json',after='after.json',output='out',library=False,expected_input_count=count)
    return args,calls


def test_combined_scope_is_explicit_and_records_original_publication(tmp_path,monkeypatch):
    args,calls=setup_run(tmp_path,monkeypatch,2)
    runner.run(args)
    audit=json.loads((tmp_path/'out/audit.json').read_text())
    assert len(calls)==2
    assert audit['scenario_type']=='combined input scenario'
    assert len(audit['changed_inputs'])==2 and audit['changed_input'] is None
    assert audit['first_prediction_commit']=='b'*40
    assert audit['published_bytes_verified_before_execution']
    assert 'do not isolate' in audit['attribution_limit']
    with pytest.raises(ValueError,match='already exists'):runner.run(args)
    assert len(calls)==2


def test_single_input_mode_refuses_two_changes_without_running(tmp_path,monkeypatch):
    args,calls=setup_run(tmp_path,monkeypatch,1)
    with pytest.raises(ValueError,match='Expected 1'):runner.run(args)
    assert calls==[] and not (tmp_path/'out').exists()
