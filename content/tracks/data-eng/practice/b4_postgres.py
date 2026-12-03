"""Actual PostgreSQL RLS/CLS on a disposable, Unix-socket-only cluster (Linux/WSL)."""
from contextlib import closing
import argparse, hashlib, json, os, re, subprocess, tempfile
from pathlib import Path
from b3_cdc import prepare, source_changes

HERE = Path(__file__).resolve().parent


def run(runtime):
    runtime = Path(runtime).resolve()
    binaries = runtime / 'usr/lib/postgresql/16/bin'
    env = os.environ.copy()
    env['LD_LIBRARY_PATH'] = str(runtime / 'usr/lib/x86_64-linux-gnu')
    article = HERE.parent / 'library/access-control-rbac-rls-cls.md'
    policy = re.search(r'```sql\n-- lab: region-policy\n(.*?)```', article.read_text(encoding='utf-8'), re.S).group(1)
    with closing(prepare()) as source:
        source_changes(source)
        rows = source.execute('SELECT order_id,customer_id,amount_cents,status FROM source_orders ORDER BY order_id').fetchall()
    assert len(rows) == 4
    with tempfile.TemporaryDirectory(prefix='data-b4-pg-') as directory:
        root = Path(directory)
        socket = root / 'socket'; socket.mkdir(mode=0o700)
        data = root / 'data'

        def command(name, *args):
            result = subprocess.run([str(binaries / name), *map(str, args)], env=env, capture_output=True, text=True)
            if result.returncode:
                raise RuntimeError(result.stdout + result.stderr)
            return result.stdout.strip()

        def sql(query, user='lab_admin', denied=False):
            result = subprocess.run([str(binaries / 'psql'), '-X', '-A', '-t', '-v', 'ON_ERROR_STOP=1',
                                     '-h', str(socket), '-U', user, '-d', 'postgres', '-c', query],
                                    env=env, capture_output=True, text=True)
            if denied:
                assert result.returncode != 0 and 'permission denied' in result.stderr, result.stderr
                return 'permission denied'
            if result.returncode:
                raise RuntimeError(result.stderr)
            return result.stdout.strip()

        command('initdb', '-D', data, '-L', runtime / 'usr/share/postgresql/16', '-U', 'lab_admin',
                '--auth-local=trust', '--auth-host=reject', '--no-locale', '--encoding=UTF8')
        started = False
        try:
            command('pg_ctl', '-D', data, '-l', root / 'server.log', '-o',
                    f"-k {socket} -c listen_addresses='' -c jit=off", '-w', 'start')
            started = True
            sql('''CREATE ROLE lab_owner LOGIN NOSUPERUSER NOBYPASSRLS;
CREATE ROLE maria LOGIN NOSUPERUSER NOBYPASSRLS;
CREATE ROLE tuan LOGIN NOSUPERUSER NOBYPASSRLS;
CREATE ROLE nomap LOGIN NOSUPERUSER NOBYPASSRLS;
CREATE ROLE lab_bypass LOGIN NOSUPERUSER BYPASSRLS;
CREATE TABLE sales_orders(order_id text PRIMARY KEY, region text NOT NULL,
 amount_cents bigint NOT NULL, status text NOT NULL, email text NOT NULL);
CREATE TABLE user_regions(username text PRIMARY KEY, region text NOT NULL);
ALTER TABLE sales_orders OWNER TO lab_owner;
ALTER TABLE user_regions OWNER TO lab_owner;
INSERT INTO user_regions VALUES ('maria','EU'),('tuan','APAC');
ALTER TABLE sales_orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_regions ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_mapping ON user_regions FOR SELECT USING(username=current_user);
GRANT SELECT ON user_regions TO maria,tuan,nomap;
GRANT SELECT(order_id,region,amount_cents,status) ON sales_orders TO maria,tuan,nomap;
GRANT SELECT ON sales_orders TO lab_bypass;''')
            # Synthetic values from the fixed lab, never user input or external data.
            for order, customer, amount, status in rows:
                region = 'EU' if customer == 'C001' else 'APAC'
                sql(f"INSERT INTO sales_orders VALUES ('{order}','{region}',{amount},'{status}','{customer}@example.invalid')")
            sql(policy)
            visible = {}
            for user, expected in [('maria', '2|16000'), ('tuan', '2|3000'), ('nomap', '0|0')]:
                actual = sql("SELECT COUNT(order_id),COALESCE(SUM(amount_cents) FILTER(WHERE status='paid'),0) FROM sales_orders", user)
                assert actual == expected, (user, actual)
                visible[user] = actual
                sql('SELECT email FROM sales_orders', user, denied=True)
                sql('SELECT * FROM sales_orders', user, denied=True)
                sql('SET ROLE lab_owner', user, denied=True)
                sql("INSERT INTO user_regions VALUES ('intruder','EU')", user, denied=True)
            assert sql('SELECT COUNT(*) FROM user_regions', 'maria') == '1'
            before = sql('SELECT COUNT(*) FROM sales_orders', 'lab_owner')
            sql('ALTER TABLE sales_orders FORCE ROW LEVEL SECURITY')
            after = sql('SELECT COUNT(*) FROM sales_orders', 'lab_owner')
            bypass = sql('SELECT COUNT(*) FROM sales_orders', 'lab_bypass')
            admin = sql('SELECT COUNT(*) FROM sales_orders')
            assert (before, after, bypass, admin) == ('4', '0', '4', '4')
            return {'passed': True, 'version': sql('SHOW server_version'), 'visible_count_paid_cents': visible,
                    'denied_checks': 12, 'mapping_scoped': True,
                    'owner_before_force': int(before), 'owner_after_force': int(after),
                    'bypass_after_force': int(bypass), 'superuser_after_force': int(admin),
                    'tcp_enabled': False, 'authentication_scope': 'private socket trust; authorization fixture only',
                    'article_sha256': hashlib.sha256(article.read_bytes()).hexdigest(),
                    'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
        finally:
            if started:
                command('pg_ctl', '-D', data, '-m', 'fast', '-w', 'stop')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--runtime', required=True, help='Extracted PostgreSQL package root, containing usr/')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    report = run(args.runtime)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))
