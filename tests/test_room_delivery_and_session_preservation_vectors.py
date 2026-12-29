import json
from datetime import datetime
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / 'spec/core/schemas/room-delivery-and-session-preservation-v1.schema.json'
VECTORS_PATH = ROOT / 'spec/core/vectors/room-delivery-and-session-preservation-v1/vectors.json'
CLASSIFICATION = {'PUBLIC': 0, 'INTERNAL': 1, 'CONFIDENTIAL': 2}


def evaluate_room_read(grant, request, authority_state, *, body_reader):
    """Small executable oracle for the room-grant vector dimensions."""
    if not authority_state['authority_available']:
        reason = 'AUTHORITY_UNAVAILABLE'
    elif grant is None:
        reason = 'ROOM_GRANT_MISSING'
    elif authority_state['grant_revoked']:
        reason = 'GRANT_REVOKED'
    elif grant['requester'] != authority_state['authenticated_requester']:
        reason = 'REQUESTER_MISMATCH'
    elif grant['target_session'] != authority_state['resolved_target_session']:
        reason = 'TARGET_SESSION_MISMATCH'
    elif grant['resource'] != authority_state['resolved_resource']:
        reason = 'RESOURCE_MISMATCH'
    elif grant['action'] != request['action']:
        reason = 'ACTION_MISMATCH'
    elif request['room_id'] != authority_state['resolved_resource']['room_id']:
        reason = 'RESOURCE_MISMATCH'
    elif datetime.fromisoformat(authority_state['evaluated_at'].replace('Z', '+00:00')) >= datetime.fromisoformat(grant['expires_at'].replace('Z', '+00:00')):
        reason = 'GRANT_EXPIRED'
    elif datetime.fromisoformat(authority_state['evaluated_at'].replace('Z', '+00:00')) < datetime.fromisoformat(grant['issued_at'].replace('Z', '+00:00')):
        reason = 'GRANT_NOT_YET_VALID'
    elif authority_state['item_age_seconds'] > grant['max_age_seconds']:
        reason = 'ITEM_TOO_OLD'
    elif CLASSIFICATION[authority_state['message_classification']] > CLASSIFICATION[grant['classification_ceiling']]:
        reason = 'CLASSIFICATION_ABOVE_CEILING'
    else:
        reason = 'ALLOW'
    result = {'outcome': 'ALLOW' if reason == 'ALLOW' else 'DENY', 'reason': reason}
    if reason == 'ALLOW':
        result['body'] = body_reader()
    return result


def test_candidate_schema_and_semantic_vector_coverage():
    schema = json.loads(SCHEMA_PATH.read_text())
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    vectors = json.loads(VECTORS_PATH.read_text())

    ids = [vector['id'] for vector in vectors]
    assert len(ids) == len(set(ids)), 'vector IDs must be unique'
    assert len(vectors) >= 15, 'the candidate corpus must keep the reviewed negative matrix'

    for vector in vectors:
        assert vector['expected_outcome'] in {'ALLOW', 'DENY', 'ALLOW_CLOSE'}
        assert validator.is_valid(vector['document']) is vector['schema_valid'], vector['id']
        if vector['area'] == 'evidence-read':
            assert not ({'artifact', 'workspace_id', 'content', 'metadata'} & set(vector['document']))
        check = vector.get('room_read_check')
        if check:
            grant = check.get('grant', vector['document'] if vector['document'].get('schema') == 'seif.room.read-grant.v1' else None)
            assert set(check['request']) == {'room_id', 'target_session_id', 'action'}, vector['id']
            assert {
                'authority_available', 'authenticated_requester', 'resolved_target_session',
                'resolved_resource', 'evaluated_at', 'grant_revoked', 'message_classification',
                'item_age_seconds',
            } <= set(check['authority_state']), vector['id']
            body_reads = []
            body = check['authority_state'].get('synthetic_body', 'synthetic room body')
            result = evaluate_room_read(
                grant,
                check['request'],
                check['authority_state'],
                body_reader=lambda: body_reads.append(body) or body,
            )
            assert result['reason'] == check['expected_reason'], vector['id']
            assert result['outcome'] == vector['expected_outcome'], vector['id']
            assert len(body_reads) == (1 if vector['expected_outcome'] == 'ALLOW' else 0), vector['id']
            if vector['expected_outcome'] == 'DENY':
                assert 'body' not in result, vector['id']
                assert not vector['document'].get('items'), vector['id']
                assert 'synthetic-confidential-canary' not in json.dumps(result), vector['id']

    required_cases = {
        'private recipient omitted without existence leak',
        'classification above ceiling excluded without body',
        'unclassified message body is never returned',
        'owner exemption prevents close',
        'active writer prevents close',
        'active claim prevents close',
        'missing payload and archive denies close',
        'verified HOST archive permits preservation path',
        'changed lease denies one-use close decision',
        'anonymous evidence read returns verification projection',
        'foreign workspace credential receives anonymous-equivalent projection',
        'verification projection contains no payload content',
        'exact requester target workspace room and action grant allows bounded read',
        'grant for a different room denies without body read',
        'grant bound to another target session denies',
        'expired exact room grant denies at expiry boundary',
        'revoked room grant denies even when grant document is otherwise exact',
        'classification above room grant ceiling denies before body read',
        'room grant without target session is structurally invalid',
        'workspace membership without an exact room grant does not authorize messages',
        'foreign workspace grant denies room read',
        'grant for a different requester denies room read',
        'confidential canary is denied above INTERNAL ceiling without body read',
        'wrong action denies room read',
    }
    cases = {vector['case'] for vector in vectors}
    assert required_cases <= cases

    by_id = {vector['id']: vector for vector in vectors}
    anonymous = by_id['RDL-016']['document']
    foreign = by_id['RDL-017']['document']
    assert {key: value for key, value in anonymous.items() if key != 'verified_at'} == {
        key: value for key, value in foreign.items() if key != 'verified_at'
    }
