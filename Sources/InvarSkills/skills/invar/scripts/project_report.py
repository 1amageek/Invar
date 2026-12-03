#!/usr/bin/env python3
"""Aggregate exact, reviewed two-phase receipts over a complete acceptance inventory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import posixpath
import re

PHASES = ('specification', 'implementation', 'correspondence')
STAGES = ('requirements', *PHASES, 'integration')
ACTIVITIES = {'specificationCheck': ('modelCheck', 'proof'), 'implementationCheck': ('modelCheck', 'proof'),
              'correspondenceCheck': ('translationValidation',), 'modelGeneration': ('generation',), 'regression': ('test',)}
PHASE_ACTIVITY = dict(zip(PHASES, ('specificationCheck', 'implementationCheck', 'correspondenceCheck')))
OUTCOMES = {'passed', 'failed', 'notVerified', 'unsupported', 'unknown'}
DOMAINS = {
    'specification': ('specification.',),
    'implementation': ('generatedModel.', 'source.'),
    'correspondence': ('translation.',),
}


def read(root, reference):
    path = Path(reference['path'])
    if path.is_absolute() or '..' in path.parts:
        raise ValueError('Evidence paths must be repository-relative')
    file = (root / path).resolve(strict=True)
    if not file.is_relative_to(root):
        raise ValueError('Evidence path escapes the repository')
    data = file.read_bytes()
    if len(data) > 16 * 1024 * 1024:
        raise ValueError('Evidence file exceeds 16 MiB')
    if hashlib.sha256(data).hexdigest() != reference['sha256']:
        raise ValueError('Changed evidence input: ' + str(path))
    return data


def key(reference):
    return reference['path'], reference['sha256']


def reference_set(root, values):
    if not isinstance(values, list) or len(values) > 4096:
        raise ValueError('Invalid bounded evidence reference list')
    keys = set()
    for value in values:
        if not isinstance(value, dict) or set(value) != {'path', 'sha256'} or key(value) in keys:
            raise ValueError('Duplicate or malformed evidence reference')
        read(root, value)
        keys.add(key(value))
    return keys


def architecture_references(root, values):
    references = reference_set(root, values)
    if not references:
        return references
    by_path = {item['path']: item for item in values}
    entry = 'ARCHITECTURE.dsl'
    if entry not in by_path or len(by_path) != len(references) or len(by_path) > 256:
        raise ValueError('Architecture inputs require the reviewed root ARCHITECTURE.dsl and its local DSL fragments')
    pending = [(entry, 1)]
    visited = set()
    total = 0
    while pending:
        path, depth = pending.pop()
        if depth > 32:
            raise ValueError('Architecture include depth exceeds the Map capture budget')
        if path in visited or path not in by_path:
            raise ValueError('Repeated or unbound architecture declaration: ' + path)
        visited.add(path)
        data = read(root, by_path[path])
        total += len(data)
        content = data.decode('utf-8')
        if total > 512 * 1024 or not content.strip():
            raise ValueError('Architecture inputs must contain nonempty UTF-8 DSL within the Map capture budget')
        for line in content.splitlines():
            statement = line.strip()
            if not statement.startswith('!include'):
                continue
            include = re.fullmatch(r'!include[ \t]+(?:"([^"]+)"|([^\s"]+))(?:[ \t]+(?://|#).*)?', statement)
            child = (include[1] or include[2]) if include else ''
            if child.startswith('/') or ':' in child or '\\' in child or not child.endswith('.dsl'):
                raise ValueError('Expected a local architecture include in ' + path)
            relative = posixpath.normpath(posixpath.join(posixpath.dirname(path), child))
            pending.append((relative, depth + 1))
    if visited != set(by_path):
        raise ValueError('Architecture inputs contain unrelated declarations')
    return references


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def checked_claim(root, claim, receipt, production):
    activity = receipt['activity']
    if claim.get('method') not in ACTIVITIES[activity]:
        raise ValueError('Claim method differs from its checker activity')
    if claim['outcome'] != 'passed':
        return
    if receipt['exitCode'] != 0 or receipt.get('executed') is not True or not receipt['inputs'] or not receipt['outputs']:
        raise ValueError('An unsuccessful or unexecuted process cannot supply a passed claim')
    if activity in {'modelGeneration', 'regression'}:
        return
    if activity == 'implementationCheck' and 'translate' in receipt['command']:
        raise ValueError('A translation command cannot establish an implementation property')
    inputs = {key(value) for value in receipt['inputs']}
    artifacts = inputs | {key(value) for value in receipt['outputs']}
    obligations = claim.get('obligations')
    if not isinstance(obligations, list) or not obligations or len(obligations) > 64:
        raise ValueError('Passed formal claim lacks its named obligations')
    for obligation in obligations:
        if set(obligation) != {'path', 'sha256', 'selector'} or not isinstance(obligation['selector'], str) or not obligation['selector'].strip():
            raise ValueError('Invalid named obligation')
        if key(obligation) not in inputs:
            raise ValueError('Named obligation was not an exact checker input')
    if activity in {'implementationCheck', 'correspondenceCheck'}:
        sources = reference_set(root, claim.get('sourceInputs'))
        models = reference_set(root, claim.get('modelInputs'))
        if not sources or not models or not sources <= production or not sources <= inputs or not models <= artifacts or sources & models:
            raise ValueError('Passed claim lacks exact production-source/model bindings')


def review_intent(review):
    entries = review.get('intent', [])
    if not isinstance(entries, list):
        raise ValueError('Invalid requirements intent')
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict) or entry.get('requirementID') not in review['requirements'] or entry['requirementID'] in seen:
            raise ValueError('Intent must identify a unique reviewed requirement')
        if entry.get('basis') not in ('request', 'existingSpecification', 'userDecision', 'pending') or not all(
            isinstance(entry.get(field), str) and entry[field].strip() for field in ('decision', 'rationale', 'source')
        ):
            raise ValueError('Intent lacks its decision, rationale or source')
        seen.add(entry['requirementID'])
    return {entry['requirementID'] for entry in entries if entry['basis'] != 'pending'} == set(review['requirements'])


def user_acceptance(root, manifest, reviews):
    reference = manifest.get('userAcceptance')
    if reference is None:
        return {'status': 'notRecorded'}
    reference_set(root, [reference])
    record = json.loads(read(root, reference))
    if (record.get('schemaVersion') != 1 or record.get('decision') not in ('accepted', 'changesRequested')
            or not all(isinstance(record.get(field), str) and record[field].strip() for field in ('source', 'summary'))):
        raise ValueError('User acceptance requires an explicit decision and source')
    bound = record.get('integrationReviews')
    if not isinstance(bound, list) or not all(
        isinstance(item, dict) and set(item) == {'path', 'sha256'} and all(isinstance(v, str) for v in item.values())
        for item in bound
    ):
        raise ValueError('Invalid user acceptance review references')
    current = {key(review['reference']) for review in reviews if review['stage'] == 'integration'}
    review_keys = {key(item) for item in bound}
    if len(review_keys) != len(bound):
        raise ValueError('Duplicate user acceptance review reference')
    if not current or review_keys != current:
        return {'status': 'notRecorded'}
    return {'status': record['decision'], 'source': record['source'], 'summary': record['summary'], 'reference': reference}


def architecture_index():
    path = os.environ.get('INVAR_ARCHITECTURE_INDEX')
    if not path:
        return None
    with Path(path).open('rb') as stream:
        data = stream.read(5 * 1024 * 1024 + 1)
    if len(data) > 5 * 1024 * 1024:
        raise ValueError('Architecture index exceeds the capture budget')
    index = json.loads(data)
    if (not isinstance(index, dict) or not nonblank(index.get('workspaceID'))
            or not nonblank(index.get('snapshotID')) or not isinstance(index.get('subjects'), list)):
        raise ValueError('Invalid sealed architecture index')
    return index


def selection_keys(documents):
    keys = set()
    for document in documents:
        ref = key(document['source'])
        keys.add((*ref, None))
        for section in document['sections']:
            keys.add((*ref, json.dumps(section, sort_keys=True)))
    return keys


def expectation_findings(baseline, documents, subjects, ids):
    if not baseline or baseline.get('schemaVersion') != 1 or not baseline.get('subjects'):
        return ['requirements: capture an independent reviewed architecture baseline.']
    findings = []
    expected_docs = baseline.get('specifications', [])
    wanted, selected = selection_keys(expected_docs), selection_keys(documents)
    if not wanted or wanted != selected:
        paths = sorted({path for path, _, _ in wanted ^ selected})
        findings.append('requirements-engineering: reconcile governing documents and selected sections: ' + ', '.join(paths))
    seen = set()
    for item in baseline['subjects']:
        identity = item['id']
        reqs = item['requirements']
        if identity in seen or not nonblank(identity) or not reqs or len(set(reqs)) != len(reqs):
            raise ValueError('Invalid or duplicate expected architecture subject: ' + identity)
        seen.add(identity)
        if not set(reqs) <= ids:
            findings.append('requirements-engineering: resolve governing requirements for ' + identity)
        declared = subjects.get(identity)
        if declared is None:
            findings.append('generate-architecture: missing expected subject or directed relationship ' + identity)
            continue
        if declared['kind'] == 'relationship' or any(field in item for field in ('source', 'target', 'operation', 'location')):
            location = item.get('location', {})
            anchored = any((ref.get('path'), ref.get('digest'), ref.get('line')) ==
                           (location.get('path'), location.get('sha256'), location.get('line'))
                           for ref in declared.get('citations', []))
            if (declared['kind'] != 'relationship' or not nonblank(item.get('operation'))
                    or not all(nonblank(item.get(field)) and item[field] == declared.get(field) for field in ('source', 'target'))
                    or item['operation'] != declared['name'] or type(location.get('line')) is not int
                    or location['line'] < 1 or not anchored):
                findings.append('generate-architecture: reconcile endpoints, operation and implementation anchor for ' + identity)
    return findings


def trace_observations(root, review, index, subjects, basis, expectations=None):
    trace = review.get('architectureTrace', {})
    if (not index or not isinstance(trace, dict)
            or any(trace.get(field) != index[field] for field in ('workspaceID', 'snapshotID'))):
        return set()
    observed = set()
    rows = trace.get('observations')
    if not isinstance(rows, list) or not rows or len(rows) > len(subjects):
        return set()
    for row in rows:
        if not isinstance(row, dict):
            return set()
        identity = row.get('id')
        subject = subjects.get(identity)
        requirement_ids = row.get('requirements')
        if (not subject or identity in observed or not isinstance(requirement_ids, list)
                or not requirement_ids or len(set(requirement_ids)) != len(requirement_ids)
                or not set(requirement_ids) <= set(review['requirements'])):
            return set()
        for field in ('owned', 'dependencies'):
            actual = row.get(field)
            if not isinstance(actual, list) or sorted(actual) != sorted(subject[field]):
                return set()
        for field in ('entryID', 'source', 'target'):
            if row.get(field) != subject.get(field):
                return set()
        location = row.get('location')
        if not isinstance(location, dict):
            return set()
        if expectations is not None:
            expected = expectations.get(identity)
            if (not expected or not set(requirement_ids) <= set(expected['requirements'])
                    or ('location' in expected and expected['location'] != location)):
                return set()
        ref = {field: location.get(field) for field in ('path', 'sha256')}
        line = location.get('line')
        if key(ref) not in basis or type(line) is not int or line < 1:
            return set()
        lines = read(root, ref).splitlines(keepends=True)
        if line > len(lines):
            return set()
        if subject['kind'] == 'runtime':
            entry = subject.get('entry') or {}
            if not subject.get('entryID') or (entry.get('path'), entry.get('digest')) != key(ref):
                return set()
            offset = sum(map(len, lines[:line - 1]))
            if entry['startByte'] >= offset + len(lines[line - 1]) or entry['endByte'] <= offset:
                return set()
        elif not any((cite.get('path'), cite.get('digest'), cite.get('line')) == (*key(ref), line)
                     for cite in subject['citations']):
            return set()
        if subject['kind'] == 'relationship' and (ref['path'].endswith('.dsl')
                or Path(ref['path']).suffix.lower() in {'.md', '.rst'}):
            return set()
        observed.add(identity)
    return observed


def workflow(root, manifest, rows, claims, receipts, production, architecture, index, baseline, documents):
    subjects = {item['id']: item for item in index['subjects']} if index else {}
    if index and len(subjects) != len(index['subjects']):
        raise ValueError('Duplicate architecture subject')
    observed_subjects = set()
    expected_subjects = {item['id']: item for item in (baseline or {}).get('subjects', [])}
    expected_pairs = {(subject, req) for subject, item in expected_subjects.items() for req in item['requirements']}
    observed_pairs = set()
    ids = {row['id'] for row in rows}
    baseline_findings = expectation_findings(baseline, documents, subjects, ids) if production or baseline else []
    base = {key(item['source']) for item in documents} | {key(value) for value in manifest.get('governingDocuments', [])}
    reviews, occupied, requested = [], set(), []
    for reference in manifest.get('reviews', []):
        review = json.loads(read(root, reference))
        if 'validatedSubjectIDs' in review:
            raise ValueError('Architecture coverage is derived from the pinned index')
        stage = review.get('stage')
        covered = review.get('requirements', [])
        decision = review.get('decision')
        if review.get('schemaVersion') != 1 or stage not in STAGES or not covered or len(covered) != len(set(covered)) or not set(covered) <= ids or decision not in {'passed', 'changesRequested', 'incomplete'} or not review.get('summary'):
            raise ValueError('Malformed stage review')
        for identity in covered:
            pair = stage, identity
            if pair in occupied:
                raise ValueError('Overlapping stage reviews are ambiguous')
            occupied.add(pair)
        basis = reference_set(root, review.get('inputs'))
        needed = set(base)
        if stage in {'requirements', 'integration'}:
            needed |= architecture
            if 'architectureBaseline' in manifest:
                needed.add(key(manifest['architectureBaseline']))
        if stage in {'implementation', 'correspondence', 'integration'}:
            needed |= production
        phases = PHASES if stage == 'integration' else ('implementation', 'correspondence') if stage == 'correspondence' else (stage,)
        for row in rows:
            if row['id'] in covered:
                for phase in phases:
                    if phase in PHASES:
                        needed |= {key(claims[identity]['receipt']) for identity in row[phase]['claims']}
        if stage == 'integration':
            needed |= {key(value) for value in receipts}
            needed |= {key(value) for value in manifest.get('reviews', []) if value != reference and json.loads(read(root, value)).get('stage') != 'integration'}
        findings = review.get('findings')
        if not isinstance(findings, list) or (decision == 'passed' and findings) or (decision == 'changesRequested' and not findings):
            raise ValueError('Review decision and findings disagree')
        for finding in findings:
            if finding.get('requirementID') not in covered or finding.get('returnTo') not in STAGES or STAGES.index(finding['returnTo']) > STAGES.index(stage) or not finding.get('reason'):
                raise ValueError('Review finding lacks its owning return stage')
            requested.append(finding['returnTo'])
        intent_complete = stage != 'requirements' or review_intent(review)
        if stage == 'integration':
            reference_to_trace = review.get('architectureTrace')
            trace = {}
            if isinstance(reference_to_trace, dict) and set(reference_to_trace) == {'path', 'sha256'}:
                if key(reference_to_trace) in basis:
                    trace = json.loads(read(root, reference_to_trace))
            review = {**review, 'architectureTraceReference': reference_to_trace, 'architectureTrace': trace}
        if stage == 'integration' and decision == 'passed' and needed <= basis:
            matched = trace_observations(root, review, index, subjects, basis, expected_subjects)
            observed_subjects.update(matched)
            if matched:
                observed_pairs.update((row['id'], req) for row in review['architectureTrace']['observations'] for req in row['requirements'])
            review = {**review, 'validatedSubjectIDs': sorted(matched)}
        reviews.append({**review, 'reference': reference, 'bindingComplete': needed <= basis,
                        'intentComplete': intent_complete})
    coverage = set()
    for row in rows:
        for identity in row['implementation']['claims']:
            claim = claims[identity]
            if claim['outcome'] == 'passed':
                coverage |= {key(value) for value in claim.get('sourceInputs', [])}
    missing_sources = production - coverage
    outcomes = {phase: aggregate([row[phase]['outcome'] for row in rows]) for phase in PHASES}
    evidence = {'requirements': 'passed' if architecture else 'notVerified', **outcomes, 'integration': aggregate(list(outcomes.values()))}
    if not production or missing_sources:
        evidence['implementation'] = 'unknown' if evidence['implementation'] == 'passed' else evidence['implementation']
        evidence['integration'] = 'unknown' if evidence['integration'] == 'passed' else evidence['integration']
    stages, blocked = [], False
    returns = set(requested)
    for stage in STAGES:
        accepted = set()
        reasons = []
        for review in reviews:
            if review['stage'] == stage:
                if review['decision'] == 'passed' and review['bindingComplete'] and review['intentComplete']:
                    accepted.update(review['requirements'])
                else:
                    if not review['bindingComplete']:
                        reasons.append('Review omits governing inputs or checker receipts.')
                    if not review['intentComplete']:
                        reasons.append('Resolve and record intent for every reviewed requirement.')
                    if review['decision'] != 'passed':
                        reasons.append(review['summary'])
        missing = sorted(ids - accepted)
        if missing:
            reasons.append('Current passed review missing for ' + str(len(missing)) + ' requirements.')
        if evidence[stage] != 'passed':
            reasons.append('Required evidence is ' + evidence[stage] + '.')
        if stage == 'requirements':
            reasons.extend(baseline_findings)
        if stage == 'integration' and (not subjects or observed_subjects != subjects.keys()
                                       or observed_pairs != expected_pairs or {req for _, req in observed_pairs} != ids):
            reasons.append('integration: reconcile observed subject/requirement pairs and locations against the reviewed baseline.')
        if stage == 'requirements' and not architecture:
            reasons.append('Create and review the root ARCHITECTURE.dsl alongside SPEC.md.')
        if stage == 'implementation' and (not production or missing_sources):
            reasons.append('Declared production inputs are empty or not completely covered by implementation checks.')
        if stage in requested:
            reasons.append('An affected review requests revision of this owning stage.')
        own = 'failed' if evidence[stage] == 'failed' else 'passed' if not reasons else 'incomplete'
        if own != 'passed':
            returns.add(stage)
        status = 'blocked' if blocked else own
        stages.append({'id': stage, 'status': status, 'evidence': evidence[stage], 'review': 'passed' if not missing else 'incomplete',
                       'missingReviews': missing, 'reasons': reasons})
        blocked |= own != 'passed'
    verdict = 'failed' if 'failed' in outcomes.values() else 'passed' if all(stage['status'] == 'passed' for stage in stages) else 'incomplete'
    return {'schemaVersion': 1, 'stages': stages, 'reviews': reviews, 'productionInputCount': len(production),
            'coveredProductionInputCount': len(production & coverage), 'outcome': verdict,
            'returnTo': min(returns, key=STAGES.index) if returns else None}


def inventory(text, sections):
    lines = text.splitlines()
    headings = {section['heading'] for section in sections}
    entries = []
    for section in sections:
        start = lines.index(section['heading']) + 1
        heading = re.match(r'^#{1,6}(?=\s)', section['heading'])
        level = len(heading[0]) if heading else 2
        boundary = re.compile(r'^#{1,' + str(level) + r'}(?=\s)')
        end = next((i for i in range(start, len(lines))
                    if boundary.match(lines[i]) or lines[i] in headings), len(lines))
        count = 0
        for number in range(start, end):
            line = lines[number]
            if section['kind'] == 'table':
                cells = [cell.strip() for cell in re.split(r'(?<!\\)\|', line)]
                if len(cells) == 1:
                    continue
                if not cells[0]:
                    cells = cells[1:]
                if cells and not cells[-1]:
                    cells = cells[:-1]
                if cells and re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*[0-9]', cells[0]):
                    if len(cells) < 2 or not cells[1]:
                        raise ValueError('Requirement table row has no text: ' + cells[0])
                    title = cells[1]
                    condition = ' | '.join(cells[2:]) or title
                    entries.append({'id': cells[0], 'title': title, 'condition': condition, 'line': number + 1, 'heading': section['heading'], 'statement': line})
            elif section['kind'] == 'bullets':
                if line.startswith('- '):
                    count += 1
                    entries.append({'id': section['prefix'] + str(count).zfill(2), 'title': line[2:], 'condition': line[2:], 'line': number + 1, 'heading': section['heading'], 'statement': line})
            else:
                raise ValueError('Unsupported acceptance inventory format')
    ids = [entry['id'] for entry in entries]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError('Acceptance inventory must have unique nonempty identities')
    return entries


def aggregate(outcomes):
    for outcome in ('failed', 'unsupported', 'unknown', 'notVerified'):
        if outcome in outcomes:
            return outcome
    return 'passed' if outcomes else 'notVerified'


def build(root, manifest):
    root = Path(root).resolve(strict=True)
    if manifest.get('schemaVersion') != 2:
        raise ValueError('Unsupported project manifest version')
    inventory_input = manifest['inventory']
    documents = [{'source': inventory_input['source'], 'sections': inventory_input['sections']},
                 *inventory_input.get('documents', [])]
    baseline_ref = manifest.get('architectureBaseline')
    baseline = json.loads(read(root, baseline_ref)) if baseline_ref is not None else None
    if baseline_ref is not None and not isinstance(baseline, dict):
        raise ValueError('Invalid architecture baseline')
    reference_set(root, [doc['source'] for doc in documents])
    def extract(document):
        content = read(root, document['source']).decode('utf-8')
        return [{**row, 'source': document['source']} for row in inventory(content, document['sections'])] if document['sections'] else []
    expected = [row for doc in documents for row in extract(doc)]
    actual_ids = {row['id'] for row in expected}
    if len(expected) != len(actual_ids):
        raise ValueError('Duplicate requirement across specification documents')
    requirements = list(manifest['requirements'])
    ids = [entry['id'] for entry in requirements]
    if len(ids) != len(set(ids)) or not actual_ids <= set(ids):
        raise ValueError('Requirements differ from the complete acceptance inventory')
    # Preserve known requirements even when their owning section was dropped from the execution manifest.
    known = {row['id']: row for row in expected}
    actual_selections = selection_keys(documents)
    for doc in (baseline or {}).get('specifications', []):
        if selection_keys([doc]) <= actual_selections:
            continue
        if not (root / doc['source']['path']).is_file():
            continue
        for row in extract(doc):
            if row['id'] in known and known[row['id']] != row:
                raise ValueError('Conflicting governing requirement: ' + row['id'])
            known[row['id']] = row
    expected = list(known.values())
    if not expected or not set(ids) <= known.keys():
        raise ValueError('Requirements differ from the complete acceptance inventory')
    for identity in sorted(known.keys() - set(ids)):
        requirements.append({'id': identity, **{phase: {'claims': [], 'reason': 'Governing acceptance section omitted from execution inventory.'}
                                               for phase in PHASES}})
    ids = list(known)
    for reference in manifest.get('governingDocuments', []):
        read(root, reference)
    architecture_inputs = manifest.get('architectureInputs', [])
    architecture = architecture_references(root, architecture_inputs)
    production = reference_set(root, manifest.get('productionInputs'))

    claims = {}
    receipts = []
    for reference in manifest['receipts']:
        receipt = json.loads(read(root, reference))
        if receipt.get('schemaVersion') != 2 or not receipt.get('command') or receipt.get('activity') not in ACTIVITIES:
            raise ValueError('Receipt lacks its original command')
        reference_set(root, receipt['inputs'])
        reference_set(root, receipt['outputs'])
        for claim in receipt['claims']:
            if claim['id'] in claims or claim['outcome'] not in OUTCOMES or not claim.get('scope'):
                raise ValueError('Duplicate or malformed verification claim')
            covered = claim.get('requirements')
            if not isinstance(covered, list) or not covered or len(covered) != len(set(covered)) or not set(covered).issubset(set(ids)):
                raise ValueError('Receipt claims an unknown requirement')
            checked_claim(root, claim, receipt, production)
            normalized = {**claim, 'activity': receipt['activity'], 'receipt': reference}
            if claim['outcome'] == 'passed' and claim['method'] == 'modelCheck' and not nonblank(claim.get('bounds')):
                normalized.update(outcome='notVerified', reportedOutcome='passed',
                                  reason='The model-check receipt omits explicit bounds.')
            claims[claim['id']] = normalized
        receipts.append(reference)

    nodes = []
    edges = []
    rows = []
    groups = {}
    claim_bindings = {}
    by_id = {entry['id']: entry for entry in expected}
    for requirement in requirements:
        identity = requirement['id']
        authority = by_id[identity]
        row = {'id': identity, 'nodeID': identity, 'title': requirement.get('title', authority['title']),
               'authority': {**authority['source'], 'line': authority['line']}}
        for phase in PHASES:
            assessment = requirement[phase]
            used = []
            detail = assessment.get('reason', '')
            if not isinstance(detail, str):
                raise ValueError('Assessment reason must be text')
            details = [detail.strip()] if nonblank(detail) else []
            references = assessment['claims']
            if len(references) != len(set(references)):
                raise ValueError('Duplicate claim in an assessment')
            for claim_id in references:
                claim = claims[claim_id]
                if identity not in claim['requirements'] or not claim['domain'].startswith(DOMAINS[phase]):
                    raise ValueError('Claim does not establish the requested requirement and phase')
                if claim['activity'] != PHASE_ACTIVITY[phase] and not (phase == 'implementation' and claim['activity'] == 'modelGeneration' and claim['outcome'] != 'passed'):
                    raise ValueError('Generation or regression cannot establish a checked formal phase')
                if phase == 'correspondence' and claim['outcome'] == 'passed' and claim['domain'] != 'translation.validated':
                    raise ValueError('A model proof cannot establish validated source correspondence')
                if claim['outcome'] != 'passed':
                    reason = claim.get('reason')
                    if nonblank(reason):
                        if reason.strip() not in details:
                            details.append(reason.strip())
                    elif not nonblank(detail):
                        raise ValueError('Non-success claims need an explicit reason')
                used.append(claim['outcome'])
                claim_bindings.setdefault(claim_id, []).append((identity, phase))
            if not references and not details:
                raise ValueError('Uncovered requirements need an explicit reason')
            row[phase] = {'outcome': aggregate(used), 'claims': references, 'detail': '\n'.join(details)}
        if row['correspondence']['outcome'] == 'passed':
            for field in ('sourceInputs', 'modelInputs'):
                implementation = {key(value) for identity in row['implementation']['claims'] for value in claims[identity].get(field, [])}
                correspondence = {key(value) for identity in row['correspondence']['claims'] for value in claims[identity].get(field, [])}
                if not implementation or implementation != correspondence:
                    raise ValueError('Correspondence does not bind the checked implementation sources/models')
        outcome = aggregate([row[phase]['outcome'] for phase in PHASES])
        details = {'requirement': by_id[identity]['source']['path'] + ':' + str(by_id[identity]['line']), 'condition': by_id[identity]['condition'],
                   **{phase: row[phase] for phase in PHASES}, 'overall': outcome}
        nodes.append({'id': identity, 'label': identity + ' · ' + row['title'], 'role': 'requirement', 'details': details})
        if requirement.get('group'):
            label = requirement['group']
            group_id = 'group-' + hashlib.sha256(label.encode()).hexdigest()[:16]
            nodes[-1]['parentID'] = group_id
            groups.setdefault(group_id, {'label': label, 'requirements': []})['requirements'].append(row)
        rows.append(row)
        if not requirement.get('group'):
            for phase in PHASES:
                edges.append({'id': identity + '-' + phase, 'source': identity, 'target': phase,
                              'label': row[phase]['outcome'], 'role': phase, 'directed': True})
    for phase in PHASES:
        passed = sum(row[phase]['outcome'] == 'passed' for row in rows)
        nodes.append({'id': phase, 'label': phase.title() + ' · ' + str(passed) + '/' + str(len(rows)),
                      'role': 'verification phase', 'details': {'outcomes': {row['id']: row[phase] for row in rows}}})
    for identity, group in groups.items():
        nodes.append({'id': identity, 'label': group['label'], 'role': 'requirement group', 'details': group})
        for phase in PHASES:
            passed = sum(row[phase]['outcome'] == 'passed' for row in group['requirements'])
            edges.append({'id': identity + '-' + phase, 'source': identity, 'target': phase, 'role': phase, 'directed': True,
                          'label': str(passed) + '/' + str(len(group['requirements'])) + ' verified'})
    index = architecture_index()
    # Markdown can be authoritative without producing a source-code entity in Explorer.
    indexed_documents = {}
    for subject in (index or {}).get('subjects', []):
        for cite in subject.get('citations', []):
            if cite.get('entityID'):
                indexed_documents.setdefault((cite['path'], cite['digest']), set()).add(cite['entityID'])
    for entry in expected:
        identity, source = entry['id'], entry['source']
        node_id = 'specification-clause-' + identity
        node = {'id': node_id, 'role': 'governing specification',
                'label': identity + ' · ' + source['path'] + ':' + str(entry['line']),
                'details': {'heading': entry['heading'], 'statement': entry['statement'],
                            'path': source['path'], 'line': entry['line'], 'sha256': source['sha256']}}
        entities = indexed_documents.get(key(source), set())
        if len(entities) == 1:
            node['source'] = {'entityID': next(iter(entities)), 'snapshotID': index['snapshotID']}
        nodes.append(node)
        edges.append({'id': node_id + '-defines', 'source': node_id, 'target': identity,
                      'label': 'Defines acceptance', 'directed': True})
    gates = workflow(root, manifest, rows, claims, receipts, production, architecture, index, baseline, documents)
    verdict = gates['outcome']
    acceptance = user_acceptance(root, manifest, gates['reviews'])
    acceptance_label = {'notRecorded': 'Not recorded', 'accepted': 'Accepted', 'changesRequested': 'Changes requested'}
    nodes.append({'id': 'user-acceptance', 'label': 'User acceptance · ' + acceptance_label[acceptance['status']],
                  'role': 'user decision', 'details': acceptance})
    edges.append({'id': 'acceptance-integration', 'source': 'workflow-integration', 'target': 'user-acceptance',
                  'label': 'User review', 'directed': True})
    for review in gates['reviews']:
        if review['stage'] != 'requirements' or not review['bindingComplete']:
            continue
        for intent in review.get('intent', []):
            identity = intent['requirementID']
            node_id = 'intent-' + identity
            nodes.append({'id': node_id, 'label': 'Intent · ' + identity, 'role': 'requirement intent',
                          'details': intent})
            edges.append({'id': node_id + '-requirement', 'source': node_id, 'target': identity,
                          'label': 'Defines', 'directed': True})

    # Supporting executions remain navigable even when no formal assessment can use them.
    for claim in claims.values():
        if claim['activity'] == 'regression':
            claim_bindings[claim['id']] = [(req, 'regression') for req in claim['requirements']]
    source_nodes = set()
    for claim_id, bound in claim_bindings.items():
        claim = claims[claim_id]
        node_id = 'evidence-' + hashlib.sha256(claim_id.encode()).hexdigest()
        label = claim_id + ' · ' + claim['outcome'] if claim['activity'] == 'regression' else claim_id
        nodes.append({'id': node_id, 'label': label, 'role': 'verification evidence', 'details': claim})
        for identity, phase in bound:
            edges.append({'id': node_id + '-' + identity + '-' + phase, 'source': identity, 'target': node_id,
                          'label': phase.title(), 'directed': True})
        if claim['outcome'] != 'passed' or claim['activity'] in {'specificationCheck', 'regression'}:
            continue
        for source_input in claim['sourceInputs']:
            source_id = 'source-' + hashlib.sha256(source_input['path'].encode()).hexdigest()
            if source_id not in source_nodes:
                nodes.append({'id': source_id, 'label': Path(source_input['path']).name, 'role': 'implementation source',
                              'details': source_input})
                source_nodes.add(source_id)
            edges.append({'id': node_id + '-' + source_id, 'source': node_id, 'target': source_id,
                          'label': 'Source input', 'directed': True})
    if index:
        observations = {}
        for review in gates['reviews']:
            validated = set(review.get('validatedSubjectIDs', []))
            if not validated:
                continue
            for row in review['architectureTrace']['observations']:
                if row['id'] in validated:
                    observations.setdefault(row['id'], []).append(row)
        reviewed_requirements = {req for review in gates['reviews'] if review['stage'] == 'requirements'
                                 and review['bindingComplete'] and review['intentComplete'] for req in review['requirements']}
        expectations = {item['id']: item for item in (baseline or {}).get('subjects', [])}
        for subject in index['subjects']:
            subject_id = subject['id']
            node_id = 'architecture-' + subject_id
            checked = observations.get(subject_id, [])
            details = {**subject, 'status': 'reviewed' if checked else 'incomplete',
                       'locations': [row['location'] for row in checked]}
            node = {'id': node_id, 'label': subject['name'], 'role': 'architecture ' + subject['kind'], 'details': details}
            if subject['kind'] == 'relationship':
                location = expectations.get(subject_id, {}).get('location', {})
                for cite in subject['citations']:
                    if (cite.get('entityID') and (cite['path'], cite['digest'], cite['line'])
                            == (location.get('path'), location.get('sha256'), location.get('line'))):
                        node['source'] = {'entityID': cite['entityID'], 'snapshotID': index['snapshotID']}
                        break
            else:
                node['source'] = {'entityID': subject.get('entryID', subject_id), 'snapshotID': index['snapshotID']}
            nodes.append(node)
            observed = {identity for row in checked for identity in row['requirements']}
            scoped = set(expectations.get(subject_id, {}).get('requirements', [])) & reviewed_requirements
            for requirement in sorted(observed | scoped):
                edges.append({'id': node_id + '-' + requirement, 'source': requirement, 'target': node_id,
                              'label': 'Reviewed architecture' if requirement in observed else 'Expected architecture', 'directed': True})
    for stage_number, stage in enumerate(gates['stages']):
        identity = 'workflow-' + stage['id']
        stage['nodeID'] = identity
        nodes.append({'id': identity, 'label': stage['id'].title() + ' · ' + stage['status'].title(), 'role': 'workflow gate',
                      'details': {**stage, 'returnTo': gates['returnTo']}})
        if stage_number:
            edges.append({'id': identity + '-prerequisite', 'source': 'workflow-' + STAGES[stage_number-1], 'target': identity, 'label': 'reviewed prerequisite', 'directed': True})
    document = {'schemaVersion': '1', 'kind': 'proofDependencies', 'title': manifest['title'], 'nodes': nodes, 'edges': edges,
                'metadata': {'verificationReport': {'schemaVersion': 2, 'inventory': [entry['id'] for entry in expected],
                    'requirements': rows, 'evidence': list(claims.values()), 'receipts': receipts, 'outcome': verdict,
                    'workflow': gates, 'architectureBaselineReference': baseline_ref, 'architectureBaseline': baseline,
                    'specificationSelections': documents, 'architectureIndex': index, 'architectureInputs': architecture_inputs, 'productionInputs': manifest['productionInputs'],
                    'mapBinding': manifest.get('mapBinding'), 'userAcceptance': acceptance, 'openQuestions': []}}}
    return document


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workspace', required=True, type=Path)
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    document = build(args.workspace, json.loads(args.manifest.read_text()))
    data = json.dumps(document, ensure_ascii=False, indent=2) + '\n'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_name(args.output.name + '.tmp')
    with temporary.open('x', encoding='utf-8') as file:
        file.write(data)
    temporary.replace(args.output)
    report = document['metadata']['verificationReport']
    print(json.dumps({'output': str(args.output), 'requirements': len(report['requirements']), 'outcome': report['outcome']}))
    raise SystemExit({'passed': 0, 'failed': 5, 'incomplete': 6}[report['outcome']])


if __name__ == '__main__':
    main()
