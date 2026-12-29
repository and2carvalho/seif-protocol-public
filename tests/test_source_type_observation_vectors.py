import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VECTORS_PATH = ROOT / 'spec/core/vectors/source-type-observation-v1/vectors.json'


def _fixture_vector(corpus, vector_id):
    vector = next(vector for vector in corpus['vectors'] if vector['id'] == vector_id)
    assert vector['fixture'] is True
    return vector


def test_source_type_observation_vectors_remain_synthetic_and_preserve_untrusted_origin():
    corpus = json.loads(VECTORS_PATH.read_text())

    assert corpus['status'] == 'synthetic-fixtures-only'
    assert corpus['vectors']
    assert all(vector['fixture'] is True for vector in corpus['vectors'])

    untrusted_origin = next(
        vector for vector in corpus['vectors'] if vector['id'] == 'untrusted-reported-origin'
    )
    assert untrusted_origin['descriptor_digest_check'] == 'MATCH_FIXTURE_ASSERTION'
    assert untrusted_origin['origin_status'] == 'UNTRUSTED'


def test_metadata_match_with_unavailable_registry_does_not_establish_trust_or_provenance():
    corpus = json.loads(VECTORS_PATH.read_text())

    vector = _fixture_vector(corpus, 'metadata-match-registry-unavailable')

    assert vector['source_type_ref']['digest'].startswith('sha256:')
    assert vector['descriptor_digest_check'] == 'MATCH_FIXTURE_ASSERTION'
    assert vector['metadata_status'] == 'MATCH_FIXTURE_ASSERTION'
    assert vector['registry_presence_status'] == 'UNAVAILABLE'
    assert vector['registry_trust_status'] == 'UNKNOWN'
    assert vector['origin_status'] == 'UNKNOWN'
    assert vector['availability_status'] == 'UNKNOWN'
    assert vector['expected_distinction'] == (
        'syntactically_present_digest_and_metadata_match_do_not_establish_'
        'registry_trust_or_cryptographic_provenance_when_registry_is_unavailable'
    )


def test_digest_match_keeps_trust_availability_installation_and_binding_unknown():
    corpus = json.loads(VECTORS_PATH.read_text())

    vector = _fixture_vector(corpus, 'digest-match-trust-unknown')

    assert vector['kind'] == 'positive-boundary'
    assert vector['source_type_ref']['kind'] == 'source-type'
    assert vector['source_type_ref']['scope'] == {'kind': 'project', 'id': 'fixture-alpha'}
    assert vector['source_type_ref']['digest'].startswith('sha256:')
    assert vector['descriptor_digest_check'] == 'MATCH_FIXTURE_ASSERTION'
    assert vector['declaration_status'] == 'DECLARED'
    assert vector['origin_status'] == 'UNKNOWN'
    assert vector['registry_trust_status'] == 'UNKNOWN'
    assert vector['availability_status'] == 'UNKNOWN'
    assert vector['installation_status'] == 'UNKNOWN'
    assert vector['effective_binding_status'] == 'UNKNOWN'
    assert vector['expected_distinction'] == (
        'metadata_match_does_not_establish_origin_trust_availability_installation_or_binding'
    )


def test_unknown_registry_does_not_establish_trust_or_availability():
    corpus = json.loads(VECTORS_PATH.read_text())

    vector = _fixture_vector(corpus, 'unknown-registry')

    assert vector['kind'] == 'negative-boundary'
    assert vector['origin_status'] == 'UNKNOWN'
    assert vector['registry_trust_status'] == 'UNKNOWN'
    assert vector['availability_status'] == 'UNKNOWN'
    assert vector['expected_distinction'] == (
        'registry_identity_or_presence_does_not_establish_trust_or_availability'
    )


def test_missing_required_digest_is_marked_missing():
    corpus = json.loads(VECTORS_PATH.read_text())

    vector = _fixture_vector(corpus, 'missing-required-digest')

    assert vector['kind'] == 'negative-shape'
    assert vector['descriptor_digest_check'] == 'MISSING'
    assert vector['expected_distinction'] == 'descriptor_requiring_digest_is_invalid_when_digest_is_missing'


def test_malformed_digest_is_marked_malformed_without_claiming_recomputation():
    corpus = json.loads(VECTORS_PATH.read_text())

    vector = _fixture_vector(corpus, 'malformed-digest')

    assert vector['kind'] == 'negative-shape'
    assert vector['descriptor_digest'] == 'sha256:ABC123'
    assert vector['descriptor_digest_check'] == 'MALFORMED'
    assert vector['expected_distinction'] == 'digest_must_follow_the_contract_format_and_be_recomputed'


def test_unqualified_reference_remains_ambiguous():
    corpus = json.loads(VECTORS_PATH.read_text())

    vector = _fixture_vector(corpus, 'ambiguous-unqualified-reference')

    assert vector['kind'] == 'negative-reference'
    assert vector['source_type_ref'] == {'id': 'compiler'}
    assert vector['descriptor_digest_check'] == 'UNKNOWN'
    assert vector['expected_distinction'] == (
        'bare_id_does_not_identify_a_source_type_without_scope_kind_and_kind'
    )


def test_equal_local_ids_in_disjoint_project_scopes_are_distinct_references():
    corpus = json.loads(VECTORS_PATH.read_text())

    vector = _fixture_vector(corpus, 'same-local-id-disjoint-project-scopes')

    assert vector['kind'] == 'scope-separation'
    first, second = vector['references']
    assert first['kind'] == second['kind'] == 'source-type'
    assert first['id'] == second['id'] == 'compiler'
    assert first['scope'] == {'kind': 'project', 'id': 'fixture-alpha'}
    assert second['scope'] == {'kind': 'project', 'id': 'fixture-beta'}
    assert first['scope'] != second['scope']
    assert vector['expected_distinction'] == (
        'equal_local_ids_in_disjoint_project_scopes_are_distinct_references'
    )
