"""Explicit, local, atomic case persistence. Never stores API credentials."""
import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'cases/reference.json'
LOCAL = ROOT / 'local/active-case.json'


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def read_case(path=REFERENCE):
    case = json.loads(Path(path).read_text())
    if not isinstance(case, dict) or case.get('schema_version') != 1:
        raise ValueError('Expected case object with schema_version 1.')
    return case


def write_case(case, path=None):
    canonical(case)  # reject nonfinite JSON before replacing a saved case
    path = Path(path if path is not None else LOCAL)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as handle:
        json.dump(case, handle, indent=2, allow_nan=False)
        handle.write('\n')
        name = handle.name
    os.replace(name, path)
