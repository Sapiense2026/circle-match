"""A generic listing name must still bind only to its exact reviewed source identity."""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import unittest
from urllib.parse import urlencode

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'outputs'))
import circlematch_public_contacts as contacts
from test_venues import IsolatedAppHttpCase

BASE = '854b1258d575c81f52b01748487d35e039fa5f73'
IDENT = 'c_u_社会人サークル_東京都__社会人サークル_3885b36aa9_未決_b1871d2a34'
NAME = '未決定'
SOURCE = 'https://circle-book.com/circles/16549'
EMAIL = 'monkeymonkey2013@yahoo.co.jp'
CHECKED = '2026-11-29'


def entry():
    return next(r for r in json.loads(contacts.SEED_PATH.read_bytes()) if r['circle_id'] == IDENT)


class November29ContactSeedTests(unittest.TestCase):
    def test_prior_contacts_venue_release_and_source_purpose_are_preserved(self):
        current = json.loads(contacts.SEED_PATH.read_bytes())
        prior = json.loads(subprocess.check_output(['git','show',BASE+':outputs/circle_public_contacts.json'],cwd=ROOT))
        self.assertEqual(len(prior), 495)
        self.assertEqual(current[:495], prior)
        self.assertEqual(current[495], entry())
        self.assertEqual(sum(r['circle_id']==IDENT for r in current), 1)
        self.assertEqual(sum(r.get('email')==EMAIL for r in current), 1)
        for key,value in dict(circle_name=NAME,circle_source_url=SOURCE,source_url=SOURCE,email=EMAIL,checked_at=CHECKED).items():
            self.assertEqual(entry()[key], value)
        for phrase in ['申込先','板橋区民','男性の友人同士','バスケ未経験者','過去の2026年9月','記載差','受信同意']:
            self.assertIn(phrase, entry()['purpose'])
        for name in ['fee_plans.json','cancellation_policies.json','tokyo_tennis.json','tokyo_sports.json','tokyo_expansion.json']:
            path='outputs/venues/catalogs/'+name
            old=subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)
            previous = json.loads(old)
            current_venue = json.loads((ROOT/path).read_bytes())
            if name in ['fee_plans.json','cancellation_policies.json']:
                self.assertEqual(current_venue[:len(previous)], previous)
            else:
                self.assertEqual(current_venue, previous)

    def test_exact_identity_privacy_and_reimport_without_cross_name_attachment(self):
        with sqlite3.connect(':memory:') as conn:
            conn.row_factory=sqlite3.Row
            conn.executescript('''create table circles(circle_id text primary key,circle_name text,source_url text);
                create table circle_public_profiles(circle_id text,public_contact_consent integer,is_published integer);''')
            conn.execute('insert into circles values(?,?,?)',(IDENT,NAME,SOURCE))
            conn.execute('insert into circles values(?,?,?)',('different-id',NAME,'https://different.example/'))
            contacts.ensure_tables(conn)
            contacts.import_reviewed(conn)
            contacts.import_reviewed(conn)
            self.assertEqual(conn.execute('select count(*) from circle_public_contacts').fetchone()[0],1)

            def visible(ident=IDENT):
                return contacts.attach(conn,[{'circle_id':ident,'public_contact_email':''}])[0]['public_contact_email']

            self.assertEqual(visible(),EMAIL)
            self.assertEqual(visible('different-id'),'')
            conn.execute('update circle_public_contacts set enabled=0 where circle_id=?',(IDENT,))
            contacts.import_reviewed(conn)
            self.assertEqual(visible(),'')
            conn.execute('update circle_public_contacts set enabled=1 where circle_id=?',(IDENT,))
            for consent,published in [(0,1),(1,0),(0,0)]:
                conn.execute('insert into circle_public_profiles values(?,?,?)',(IDENT,consent,published))
                contacts.import_reviewed(conn)
                self.assertEqual(visible(),'')
                self.assertEqual(tuple(conn.execute('select public_contact_consent,is_published from circle_public_profiles where circle_id=?',(IDENT,)).fetchone()),(consent,published))
                conn.execute('delete from circle_public_profiles where circle_id=?',(IDENT,))
            conn.execute('delete from circle_public_contacts')
            conn.execute('update circles set source_url=? where circle_id=?',('https://different.example/',IDENT))
            contacts.import_reviewed(conn)
            self.assertEqual(visible(),'')
            conn.execute('update circles set source_url=?,circle_name=? where circle_id=?',(SOURCE,'Different club',IDENT))
            contacts.import_reviewed(conn)
            self.assertEqual(visible(),'')


class November29ContactHttpTests(IsolatedAppHttpCase):
    def test_actual_imported_listing_has_reviewed_contact_and_invitation_link(self):
        params=urlencode({'audience':'social','q':NAME})
        status,body,_=self.request('/api/circles?'+params)
        self.assertEqual(status,200)
        rows=json.loads(body)
        row=next(r for r in rows if r['circle_id']==IDENT)
        for key,value in dict(circle_name=NAME,source_url=SOURCE,organization_type='社会人サークル',
            public_contact_email=EMAIL,contact_source_url=SOURCE,contact_checked_at=CHECKED,contact_purpose=entry()['purpose']).items():
            self.assertEqual(row[key],value)
        for other in rows:
            if other['circle_id']!=IDENT:
                self.assertNotEqual(other.get('public_contact_email'),EMAIL)
        self.assertNotIn('claimant_email',row)
        self.assertNotIn('user_id',row)
        status,body,_=self.request('/?tab=db&'+params)
        self.assertEqual(status,200)
        page=BeautifulSoup(body.decode(),'html.parser')
        link=page.find('a',href='/invitations/new?'+urlencode({'circle_id':IDENT}))
        self.assertIsNotNone(link)
        self.assertIn('公開メールあり',link.find_parent(class_='circle-row').get_text())
