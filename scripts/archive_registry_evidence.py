"""Retain only public registry evidence and replay it over current manual metadata."""
import argparse
import json
from pathlib import Path
from consolidate_registries import BASE, consolidate, instant

FIELDS = {
    'lov': 'ontology_uri indexed_version',
    'ontoportal_astro': 'ontology_uri indexed_version processing_status',
    'fairsharing': 'record_uri acronym homepage',
    'bioregistry': 'prefix http_status registration_status uri_format deprecated',
    'prefixcc': 'prefix ontology_uri',
    'bartoc': 'issue_number issue_url issue_state catalogue_verified',
    'schemascope_request': 'issue_number issue_url pr_number pr_url issue_state pr_state pr_merged catalogue_verified',
    'nfdi4ds': 'ontology_uri concept_doi source_name record_id version_doi indexed_version',
    'zenodo': 'concept_doi version_doi record_id indexed_version',
}


def public_report(report):
    if report.get('ontology', {}).get('uri') != BASE or not instant(report.get('generated_at')):
        raise ValueError('Invalid monitoring identity or timestamp')
    return {
        'ontology': {'uri': BASE}, 'generated_at': report['generated_at'],
        'registries': {key: {field: data[field] for field in FIELDS[key].split() if field in data}
                       for key, data in report.get('registries', {}).items() if key in FIELDS},
        'services': {key: {field: data[field] for field in ('status', 'updated_at') if field in data}
                     for key, data in report.get('services', {}).items() if key in FIELDS},
    }


def append_report(history, report):
    if history.get('schema_version') != 1 or not isinstance(history.get('reports'), list):
        raise ValueError('Invalid registry history')
    evidence = public_report(report)
    reports = [public_report(item) for item in history['reports']]
    if evidence not in reports:
        reports.append(evidence)
    reports.sort(key=lambda item: instant(item['generated_at']))
    return {'schema_version': 1, 'reports': reports}


def replay(config, history):
    if history.get('schema_version') != 1 or not isinstance(history.get('reports'), list):
        raise ValueError('Invalid registry history')
    for report in sorted(map(public_report, history['reports']), key=lambda item: instant(item['generated_at'])):
        config = consolidate(config, report)
    return config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--history', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    history = json.loads(args.history.read_text(encoding='utf-8')) if args.history.exists() else {'schema_version': 1, 'reports': []}
    result = append_report(history, json.loads(args.report.read_text(encoding='utf-8')))
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
