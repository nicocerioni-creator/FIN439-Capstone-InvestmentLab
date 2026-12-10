"""Run from repository root. No credentials or market downloads needed."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.storage import read_case
from lab.workflow import run_case
from lab.report import markdown_report, html_report
from lab.assistant import evidence_packet, build_prompt
from lab.valuation import sensitivity


def export(case_path, output):
    case = read_case(case_path)
    result = run_case(case)
    result['sensitivity'] = {t: sensitivity(t, case['companies'].get(t), case['decision_date'], case['policy']['max_data_age_days']) for t in case['selected'] if case['companies'].get(t)}
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    report = markdown_report(case, result)
    (output/'reference-result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    (output/'reference-report.md').write_text(report)
    (output/'reference-report.html').write_text(html_report(report))
    packet = evidence_packet(case, result)
    (output/'ai-evidence-packet.json').write_text(json.dumps(packet, indent=2)+'\n')
    (output/'same-task-prompt.txt').write_text(build_prompt(packet))
    print(f"{result['case_hash']} | {result['investment']['signal']} | {output}")
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', default='cases/reference.json')
    parser.add_argument('--output', default='outputs')
    args = parser.parse_args()
    export(args.case, args.output)
