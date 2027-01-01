"""Merge confirmed registry observations without changing historical metadata."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path

BASE = 'https://w3id.org/astrosemantics/oake/'
HOME = 'https://astrosemantics.github.io/oake/'
FAIR = 'https://fairsharing.org/9536'


def instant(value):
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed.astimezone(timezone.utc)
    except (AttributeError, ValueError, TypeError):
        return None


def consolidate(config, report):
    """Return a new catalogue snapshot; failed or older checks cannot erase evidence.

    Date-only manual evidence wins ties on the same UTC calendar day.
    Valid matching observations may fill missing version metadata only.
    Only selected public fields are copied from the monitoring report.
    """
    result = deepcopy(config)
    if report.get('ontology', {}).get('uri') != BASE:
        return result
    for entry in result['catalogues']:
        key = entry['id'].replace('-', '_')
        if key == 'schemascope':
            key = 'schemascope_request'
        if key not in ('lov', 'ontoportal_astro', 'fairsharing', 'bioregistry', 'prefixcc', 'bartoc', 'schemascope_request', 'nfdi4ds'):
            continue
        data = report.get('registries', {}).get(key, {})
        service = report.get('services', {}).get(key, {})
        stamp = instant(service.get('updated_at'))
        generated = instant(report.get('generated_at'))
        if not stamp or not generated or stamp.date() < generated.date():
            continue
        if key == 'schemascope_request':
            if (service.get('status') != 'AVAILABLE' or data.get('issue_number') != 13
                    or data.get('issue_url') != 'https://github.com/CAIRNepal/schemascope/issues/13'
                    or data.get('pr_number') != 14
                    or data.get('pr_url') != 'https://github.com/CAIRNepal/schemascope/pull/14'
                    or data.get('issue_state') not in ('open', 'closed')
                    or data.get('pr_state') not in ('open', 'closed')
                    or type(data.get('pr_merged')) is not bool
                    or (data['pr_merged'] and data['pr_state'] != 'closed')
                    or data.get('catalogue_verified') is not False):
                continue
            previous_request = instant(entry.get('request_verified_at'))
            if previous_request and stamp <= previous_request:
                continue
            entry.update(request_state=data['issue_state'], request_pr_state=data['pr_state'],
                         request_pr_merged=data['pr_merged'], request_verified_at=stamp.isoformat(),
                         request_verification_source=data['issue_url'], request_pr_url=data['pr_url'],
                         request_requires_review=(data['issue_state'] == 'closed' or data['pr_state'] == 'closed')
                         and entry.get('status') != 'registered')
            continue
        if key == 'bartoc':
            if (service.get('status') != 'AVAILABLE' or data.get('issue_number') != 434
                    or data.get('issue_url') != 'https://github.com/gbv/bartoc.org/issues/434'
                    or data.get('issue_state') not in ('open', 'closed')
                    or data.get('catalogue_verified') is not False):
                continue
            previous_request = instant(entry.get('request_verified_at'))
            if previous_request and stamp <= previous_request:
                continue
            entry.update(request_state=data['issue_state'], request_verified_at=stamp.isoformat(),
                         request_verification_source=data['issue_url'],
                         request_requires_review=data['issue_state'] == 'closed' and entry.get('status') != 'registered')
            continue
        previous = instant(entry.get('last_verified'))
        precise = instant(entry.get('verification_timestamp'))
        enrich = bool(previous and stamp.date() == previous.date() and not precise)
        if previous and (stamp.date() < previous.date() or
                         (stamp.date() == previous.date() and precise and stamp <= precise)):
            continue
        status = service.get('status')
        update = {}
        if key in ('lov', 'ontoportal_astro'):
            if status != 'AVAILABLE' or data.get('ontology_uri') != BASE:
                continue
            if key == 'ontoportal_astro' and 'INDEXED' not in (data.get('processing_status') or []):
                continue
            update['status'] = 'registered'
            if isinstance(data.get('indexed_version'), str) and data['indexed_version'].strip():
                update['indexed_version'] = data['indexed_version']
        elif key == 'fairsharing':
            if not (status == 'AVAILABLE' and data.get('record_uri') == FAIR and
                    data.get('acronym') == 'OAKE' and data.get('homepage') in (HOME, BASE)):
                continue
            update['status'] = 'registered'
        elif key == 'nfdi4ds':
            z = report.get('registries', {}).get('zenodo', {})
            version = data.get('indexed_version')
            record_id = data.get('record_id')
            if (status != 'AVAILABLE' or data.get('ontology_uri') != BASE
                    or data.get('concept_doi') != '10.5281/zenodo.25158233'
                    or data.get('source_name') != 'ZENODO'
                    or not isinstance(record_id, str) or not record_id.isdigit()
                    or data.get('version_doi') != '10.5281/zenodo.' + record_id
                    or data.get('version_doi') != z.get('version_doi')
                    or data.get('concept_doi') != z.get('concept_doi')
                    or record_id != str(z.get('record_id'))
                    or not isinstance(version, str) or not version
                    or version != z.get('indexed_version')):
                continue
            update.update(status='indexed', indexed_version=version,
                          indexed_doi=data['version_doi'])
        elif key == 'prefixcc':
            if status != 'AVAILABLE' or data.get('prefix') != 'oake' or data.get('ontology_uri') != BASE:
                continue
            update['status'] = 'registered'
        else:
            if data.get('prefix') != 'oake':
                continue
            if (status == 'AVAILABLE' and data.get('http_status') == 200 and
                    data.get('registration_status') == 'registered' and
                    data.get('uri_format') == BASE + '$1' and data.get('deprecated') is False):
                update.update(status='registered', record_url='https://bioregistry.io/registry/oake')
                links = deepcopy(entry.get('links', []))
                if not any(link.get('url') == update['record_url'] for link in links):
                    links.insert(0, {'label': 'Record', 'url': update['record_url']})
                update['links'] = links
            elif (status == 'PENDING' and data.get('http_status') == 404 and
                  data.get('registration_status') == 'pending' and entry.get('status') == 'pending'):
                update['status'] = 'pending'
            else:
                continue
        if enrich:
            if entry.get('status') != update.get('status') or entry.get('status') not in ('registered', 'indexed'):
                continue
            fields = ('indexed_version', 'indexed_doi')
            if any(entry.get(field) is not None and entry[field] != update[field]
                   for field in fields if field in update):
                continue
            additions = {field: update[field] for field in fields
                         if field in update and entry.get(field) is None}
            if additions:
                entry.update(additions)
                entry['version_verification_timestamp'] = stamp.isoformat()
                entry['version_verification_source'] = f'External registries monitoring: {key} ({stamp.isoformat()})'
            continue
        if 'indexed_version' in update:
            update.update(version_verification_timestamp=stamp.isoformat(),
                          version_verification_source=f'External registries monitoring: {key} ({stamp.isoformat()})')
        update.update(last_verified=stamp.date().isoformat(), verification_timestamp=stamp.isoformat(),
                      verification_source=f'External registries monitoring: {key} ({stamp.isoformat()})')
        if entry.get('status') == 'pending' and update['status'] == 'registered' and not entry.get('first_detected_at'):
            update['first_detected_at'] = stamp.date().isoformat()
        entry.update(update)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    snapshot = consolidate(json.loads(args.config.read_text(encoding='utf-8')),
                           json.loads(args.report.read_text(encoding='utf-8')))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
