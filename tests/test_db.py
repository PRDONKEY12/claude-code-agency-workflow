import contextlib, importlib.util, sqlite3, tempfile, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('init_db',ROOT/'data'/'init_db.py'); init_db=importlib.util.module_from_spec(spec); spec.loader.exec_module(init_db)

def schema_at(temp):
    (temp/'schema.sql').write_text((ROOT/'data'/'schema.sql').read_text())

class DBTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name); schema_at(self.path)
    def tearDown(self): self.tmp.cleanup()
    def test_init_idempotent(self):
        init_db.initialize(self.path); init_db.initialize(self.path)
        with contextlib.closing(sqlite3.connect(self.path/'contacts.db')) as c, c:
            self.assertEqual(c.execute('select count(*) from contacts').fetchone()[0],0)
            self.assertTrue(c.execute("select name from sqlite_master where name='contacts'").fetchone())
    def test_dedupe_logic_keys(self):
        init_db.initialize(self.path)
        with contextlib.closing(sqlite3.connect(self.path/'contacts.db')) as c, c:
            c.execute("insert into contacts(business_name,city,created_at,updated_at,normalized_name,normalized_phone) values('Acme','Example City','x','x','acme','123')")
            with self.assertRaises(sqlite3.IntegrityError): c.execute("insert into contacts(business_name,city,created_at,updated_at,normalized_name,normalized_phone) values('Acme Ltd','Example City','x','x','acme','456')")
            with self.assertRaises(sqlite3.IntegrityError): c.execute("insert into contacts(business_name,city,created_at,updated_at,normalized_name,normalized_phone) values('Other','Perth','x','x','other','123')")
            c.execute("insert into ideas(kind,title,created_at,normalized_title) values('trend','Mobile','x','mobile')")
            with self.assertRaises(sqlite3.IntegrityError): c.execute("insert into ideas(kind,title,created_at,normalized_title) values('trend','Mobile','x','mobile')")
    def test_outreach_defaults(self):
        init_db.initialize(self.path)
        with contextlib.closing(sqlite3.connect(self.path/'contacts.db')) as c, c:
            c.execute("insert into contacts(business_name,city,created_at,updated_at,normalized_name) values('Acme','Example City','x','x','acme')")
            self.assertEqual(c.execute('select consent,dnc_status,outreach_allowed from contacts').fetchone(),('N','unknown',0))
    def test_approval_flow(self):
        init_db.initialize(self.path)
        with contextlib.closing(sqlite3.connect(self.path/'posts.db')) as c, c:
            c.execute("insert into approvals(department,agent,kind,title,body,created_at) values('Research','agent','question','Review','Draft only','x')")
            c.execute("update approvals set status='approved',decided_at='x' where id=1")
            self.assertEqual(c.execute('select status from approvals').fetchone()[0],'approved')
    def test_dnc_set(self):
        init_db.initialize(self.path)
        with contextlib.closing(sqlite3.connect(self.path/'contacts.db')) as c, c:
            c.execute("insert into contacts(business_name,city,created_at,updated_at,normalized_name) values('Acme','Example City','x','x','acme')")
            c.execute("update contacts set status='do_not_contact',outreach_allowed=0 where id=1")
            self.assertEqual(c.execute('select status,outreach_allowed from contacts').fetchone(),('do_not_contact',0))

if __name__=='__main__': unittest.main()
