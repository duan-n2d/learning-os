"""Actual Avro writer/reader resolution;no Schema Registry service is simulated."""
from pathlib import Path
from importlib.metadata import version
import copy
import hashlib
import io
import json
import avro.schema
from avro.io import BinaryDecoder, BinaryEncoder, DatumReader, DatumWriter
from avro.errors import AvroTypeException, SchemaResolutionException

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'


def encode(schema, value):
    buffer = io.BytesIO()
    DatumWriter(schema).write(value, BinaryEncoder(buffer))
    return buffer.getvalue()


def decode(writer, reader, data):
    return DatumReader(writer, reader).read(BinaryDecoder(io.BytesIO(data)))


def main():
    old = dict(type='record', name='Order', fields=[dict(name='order_id', type='string'), dict(name='amount_cents', type='long')])
    default = copy.deepcopy(old)
    default['fields'].append(dict(name='currency', type='string', default='VND'))
    required = copy.deepcopy(default)
    del required['fields'][-1]['default']
    changed = copy.deepcopy(old)
    changed['fields'][1]['type'] = 'string'
    schemas = {k: avro.schema.parse(json.dumps(v)) for k, v in [('old', old), ('default', default), ('required', required), ('changed', changed)]}
    value = dict(order_id='O42', amount_cents=1200)
    binary = encode(schemas['old'], value)
    new_reads_old = decode(schemas['old'], schemas['default'], binary)
    assert new_reads_old == dict(**value, currency='VND')
    new_binary = encode(schemas['default'], dict(**value, currency='USD'))
    old_reads_new = decode(schemas['default'], schemas['old'], new_binary)
    assert old_reads_new == value
    failures = {}
    try:
        decode(schemas['old'], schemas['required'], binary)
    except SchemaResolutionException as error:
        failures['new_required_reader_cannot_read_old'] = type(error).__name__
    try:
        encode(schemas['default'], value)
    except AvroTypeException as error:
        failures['default_does_not_allow_writer_to_omit_field'] = type(error).__name__
    try:
        decode(schemas['old'], schemas['changed'], binary)
    except SchemaResolutionException as error:
        failures['long_writer_string_reader_rejected'] = type(error).__name__
    assert len(failures) == 3
    required_binary = encode(schemas['required'], dict(**value, currency='USD'))
    assert decode(schemas['required'], schemas['old'], required_binary) == value
    paths = ['learn/kafka-cdc-contracts.yaml', 'decks/kafka-data-engineering-foundations.yaml',
        'questions/foundations.yaml', 'library/kafka-roadmap-for-data-engineers.md']
    result = dict(passed=True, scope='Avro binary writer/reader schema resolution;not Registry registration,subject config or transitive policy',
        avro_version=version('avro'), schemas=dict(old=old, add_with_default=default, add_required=required, changed_type=changed),
        new_reader_reads_old=new_reads_old, old_reader_reads_new=old_reads_new,
        required_new_writer_is_readable_by_old=True, failures=failures,
        unchanged_schema_does_not_check_business_currency_units=True,
        schema_registry_service_tested=False, backward_transitive_policy_tested=False,
        source_sha256={p: hashlib.sha256((R / p).read_bytes()).hexdigest() for p in paths},
        source_edits=0, ids_changed=0, project_database_writes=0, external_network_calls=0,
        full_track_complete=False, seeded=False, deployed=False)
    (E / 'avro-resolution-check.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, avro=result['avro_version'], failure_cases=failures,
        new_reader_currency=new_reads_old['currency'], schema_registry_tested=False)))


if __name__ == '__main__':
    main()
