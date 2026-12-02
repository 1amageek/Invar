#!/usr/bin/env python3
"""Publish real verification evidence before and after replacing an Invar installation."""
import argparse
import json
from pathlib import Path
import tempfile

from bundled_explorer import installed, wait_for


def verify(invoke, read, label):
    plan = invoke('plan', '--contracts', 'contracts.json', '--key', f'{label}-plan', '--wait', 'true')
    assert plan['state'] == 'completed', plan
    run = invoke('run', '--plan', plan['resultID'], '--key', f'{label}-run', '--wait', 'true')
    assert run['state'] == 'completed', run
    result = invoke('report', '--run', run['resultID'])
    assert any(job['domain'] == 'architecture' and job['execution'] == 'completed' for job in result['attempts']), result
    publication = wait_for(lambda: invoke('publication', '--operation-id', run['id']),
                           lambda value: value and value['state'] == 'committed')
    snapshot = read('workspace.status')['snapshotID']
    visible = read('extensions.view', {'snapshotID': snapshot})['publications']
    match = next(item for item in visible if item['providerID'] == 'invar'
                 and item['generation'] == publication['generation'])
    assert match['binding']['snapshotID'] == snapshot
    contribution = next(item for item in match['contributions'] if item['id'] == 'invar:verification')
    assert contribution['data']['metadata']['viewDigest'] == publication['view']['sha256']
    return snapshot, match, run['resultID']


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--previous-binary', required=True, type=Path)
parser.add_argument('--binary', default=Path(__file__).resolve().parents[1] / '.build/debug/invar', type=Path)
args = parser.parse_args()
previous, replacement = args.previous_binary.resolve(), args.binary.resolve()
assert previous.read_bytes() != replacement.read_bytes(), 'The upgrade must replace the Invar executable'
with tempfile.TemporaryDirectory(prefix='invar-bundled-upgrade-') as temporary:
    workspace = Path(temporary).resolve() / 'project'
    workspace.mkdir()
    state = workspace.parent / 'state'
    source = workspace / 'Counter.swift'
    source.write_text('public func increment(_ value: Int) -> Int { value + 1 }\n')
    (workspace / 'contracts.json').write_text(json.dumps({'schemaVersion': 1, 'architecture': [{'id': 'cycle', 'kind': 'cycle'}]}))
    with installed(previous, workspace, state) as (invoke, read, post):
        pending = wait_for(lambda: read('extensions.pending'), bool)
        assert len(pending) == 1 and pending[0]['manifest']['extensionID'] == 'invar', pending
        provider = pending[0]
        post('/extensions', {'method': 'extensions.approve', 'params': {'id': provider['id'],
             'permissions': provider['manifest']['requestedPermissions']}}, read('host.context')['csrf'])
        wait_for(lambda: invoke('status'), lambda value: value['state'] == 'ready')
        snapshot_before, published_before, report_before = verify(invoke, read, 'before')
    source.write_text('public func increment(_ value: Int) -> Int { value + 2 }\n')
    with installed(replacement, workspace, state) as (invoke, read, _):
        wait_for(lambda: invoke('status'), lambda value: value['state'] == 'ready')
        assert not read('extensions.pending')
        wait_for(lambda: read('workspace.status'), lambda value: value['snapshotID'] != snapshot_before)
        history = read('extensions.view', {'snapshotID': snapshot_before})['publications']
        assert any(item['publicationID'] == published_before['publicationID']
                   and item['providerVersion'] == published_before['providerVersion'] for item in history)
        snapshot_after, published_after, _ = verify(invoke, read, 'after')
        attempts = read('extensions.view', {'snapshotID': snapshot_after})['attempts']
        assert any(item['runID'] == published_before['runID'] and item['completion'] == 'complete' for item in attempts)
        assert invoke('report', '--run', report_before)['runID'] == report_before
        assert snapshot_after != snapshot_before and published_after['publicationID'] != published_before['publicationID']
        assert published_after['providerVersion'] != published_before['providerVersion']
        print(f"Verified and published {published_before['providerVersion']} → {published_after['providerVersion']} without reapproval; prior publication retained.")
