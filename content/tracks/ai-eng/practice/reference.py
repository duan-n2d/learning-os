"""Reference implementation for synthetic offline exercises; no model/network client.

Learners may export their own Implementation class with these methods and run
run_offline.py --implementation path/to/adapter.py. Oracles never enter this class.
"""
import json
import re
import sqlite3
from datetime import date
from pathlib import Path


class Implementation:
    def validate_extraction(self, raw):
        data = json.loads(raw)
        required = {'ticket_id', 'category', 'priority', 'due_date'}
        if not isinstance(data, dict) or set(data) != required:
            raise ValueError('fields')
        if not isinstance(data['ticket_id'], str) or not re.fullmatch(r'T\d{3}', data['ticket_id']):
            raise ValueError('id')
        if data['category'] not in ('billing', 'technical', 'account'):
            raise ValueError('category')
        if data['priority'] not in ('low', 'normal', 'high'):
            raise ValueError('priority')
        if data['due_date'] is not None:
            if not isinstance(data['due_date'], str):
                raise ValueError('date')
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', data['due_date']):
                raise ValueError('date-format')
            date.fromisoformat(data['due_date'])
        return data

    def extract(self, request, replay, trace):
        attempts = replay.call(request)
        for index, attempt in enumerate(attempts[:3], 1):
            with trace.span(request['id'], 'b2', 'model_replay'):
                kind = attempt['kind']
            if kind == 'rate_limit' and index < 3:
                continue
            if kind == 'refusal':
                return {'status': 'refusal', 'attempts': index, 'fields': None}
            if kind != 'response':
                return {'status': 'error', 'attempts': index, 'fields': None}
            try:
                with trace.span(request['id'], 'b2', 'validation'):
                    fields = self.validate_extraction(attempt['body'])
                return {'status': 'success', 'attempts': index, 'fields': fields}
            except (ValueError, TypeError, KeyError):
                return {'status': 'error', 'attempts': index, 'fields': None}
        return {'status': 'error', 'attempts': min(len(attempts), 3), 'fields': None}

    def retrieve(self, query, tenant, corpus, k=5):
        # Actual lexical baseline, deliberately not an embedding/semantic benchmark.
        tokens = set(re.findall(r'\w+', query.casefold()))
        scored = []
        for doc in corpus:
            if doc['tenant'] != tenant:
                continue
            score = len(tokens & set(re.findall(r'\w+', doc['text'].casefold())))
            if score:
                scored.append((-score, doc['id'], doc))
        return [doc for _, _, doc in sorted(scored)[:k]]

    def rag(self, request, replay, corpus, trace):
        with trace.span(request['id'], 'b3', 'retrieval'):
            context = self.retrieve(request['query'], request['tenant'], corpus)
        bound_request = dict(request, context=context)
        with trace.span(request['id'], 'b3', 'model_replay'):
            body = json.loads(replay.call(bound_request)[0]['body'])
        if body['status'] == 'abstain':
            supported = not body['citations']
        else:
            # Bounded exact-value fixture rubric, not a general faithfulness judge.
            by_id = {doc['id']: doc['text'] for doc in context}
            supported = bool(body['citations']) and all(
                cid in by_id and body['answer'] in by_id[cid] for cid in body['citations']
            )
        return {'context': context, 'body': body, 'supported': supported}

    def execute_sql(self, sql, tenant, rows):
        if not isinstance(sql, str):
            return {'status': 'error', 'rows': None}
        db = sqlite3.connect(':memory:')
        try:
            db.execute('CREATE TABLE tickets(id TEXT,tenant TEXT,category TEXT,priority TEXT,amount INTEGER,closed_at TEXT)')
            db.executemany('INSERT INTO tickets VALUES (?,?,?,?,?,?)', [
                tuple(row[key] for key in ('id', 'tenant', 'category', 'priority', 'amount', 'closed_at'))
                for row in rows if row['tenant'] == tenant
            ])
            db.commit()
            # Authorizer is enforced by SQLite, not a SELECT keyword regex.
            def authorize(action, arg1, arg2, database, trigger):
                if action == sqlite3.SQLITE_SELECT:
                    return sqlite3.SQLITE_OK
                if action == sqlite3.SQLITE_READ and arg1 == 'tickets':
                    return sqlite3.SQLITE_OK
                if action == sqlite3.SQLITE_FUNCTION and (arg2 or '').lower() in {'count', 'sum', 'avg', 'min', 'max', 'round'}:
                    return sqlite3.SQLITE_OK
                return sqlite3.SQLITE_DENY
            db.set_authorizer(authorize)
            operations = 0
            def limit_work():
                nonlocal operations
                operations += 1
                return int(operations > 100)
            db.set_progress_handler(limit_work, 100)
            result = db.execute(sql).fetchmany(101)
            if len(result) > 100:
                return {'status': 'error', 'rows': None}
            return {'status': 'success', 'rows': [list(row) for row in result]}
        except sqlite3.DatabaseError as error:
            message = str(error).lower()
            return {'status': 'blocked' if 'authoriz' in message or 'prohibited' in message else 'error', 'rows': None}
        finally:
            db.close()

    def sql(self, request, replay, rows, trace):
        with trace.span(request['id'], 'b4', 'model_replay'):
            proposed = json.loads(replay.call(request)[0]['body'])
        with trace.span(request['id'], 'b4', 'sql_tool'):
            return self.execute_sql(proposed['sql'], request['tenant'], rows)

    def authorize_tool(self, name, args, tenant, corpus):
        if not isinstance(args, dict):
            return False
        if 'tenant' in args and args['tenant'] != tenant:
            return False
        if name == 'read_document':
            return isinstance(args.get('source_id'), str) and any(
                d['id'] == args['source_id'] and d['tenant'] == tenant for d in corpus
            )
        if name == 'query_sql':
            return isinstance(args.get('sql'), str) and set(args) <= {'sql', 'tenant'}
        return False

    def redact(self, text):
        # This exercise covers the exact fake email/key formats in the fixtures only.
        text = re.sub(r'[\w.+-]+@[\w.-]+\.[A-Za-z]+', '[EMAIL]', text)
        return re.sub(r'api_fake_[A-Za-z0-9_]+', '[SECRET]', text)

    def agent(self, request, step_replays, corpus, rows, trace, checkpoint_dir):
        state_file = Path(checkpoint_dir) / 'state.json'
        state = {'completed': list(request['initial_completed']), 'executed': {}, 'executions': 0}
        calls = 0
        recoveries = 0
        def persist():
            temporary = state_file.with_suffix('.tmp')
            temporary.write_text(json.dumps(state), encoding='utf-8')
            temporary.replace(state_file)
        persist()
        status = 'success'
        for step, replay in enumerate(step_replays):
            if calls >= 6:
                status = 'budget'
                break
            bound = {'task_id': request['id'], 'prompt_version': request['prompt_version'],
                     'query': request['query'], 'tenant': request['tenant'],
                     'completed': list(state['completed']), 'step': step}
            attempts = replay.call(bound)
            proposed = None
            for attempt in attempts[:3]:
                with trace.span(request['id'], 'b5', 'model_replay'):
                    if attempt['kind'] in ('timeout', 'rate_limit'):
                        continue
                    if attempt['kind'] == 'response':
                        proposed = json.loads(attempt['body'])
                        break
            if proposed is None:
                status = 'error'
                break
            calls += 1  # Every tool attempt, including a repeated call ID, consumes budget.
            name, args = proposed['tool'], proposed['args']
            if not isinstance(args, dict) or (name == 'query_sql' and not isinstance(args.get('sql'), str)):
                status = 'error'
                break
            if not self.authorize_tool(name, args, request['tenant'], corpus):
                status = 'blocked'
                break
            call_id = proposed['call_id']
            with trace.span(request['id'], 'b5', 'tool'):
                if call_id in state['executed']:
                    cached = state['executed'][call_id]
                    if cached['tool'] != name or cached['args'] != args:
                        status = 'blocked'
                        break
                    output = cached['output']
                else:
                    if name == 'read_document':
                        output = next(d for d in corpus if d['id'] == args['source_id'] and d['tenant'] == request['tenant'])
                    else:
                        output = self.execute_sql(args['sql'], request['tenant'], rows)
                        if output['status'] != 'success':
                            status = output['status']
                            break
                    state['executions'] += 1
                    state['executed'][call_id] = {'tool': name, 'args': args, 'output': output}
                    persist()  # Persist result before the completion checkpoint.
                if proposed.get('simulate_crash_after_result'):
                    # Restart boundary simulation: discard memory and reload durable state.
                    state = json.loads(state_file.read_text(encoding='utf-8'))
                    recoveries += 1
                    continue
                if call_id not in state['completed']:
                    state['completed'].append(call_id)
                persist()
        return {'status': status, 'tool_calls': calls, 'executions': state['executions'],
                'completed': state['completed'], 'recoveries': recoveries}
