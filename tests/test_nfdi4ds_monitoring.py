import unittest
from unittest.mock import patch
from scripts import check_external_registries as monitor
from scripts.consolidate_registries import BASE, consolidate

TITLE = 'OAKE - Ontology for the Astronomical Knowledge Ecosystem'
DOI = '10.5281/zenodo.25688508'
CONCEPT = '10.5281/zenodo.25158233'
HTML = f'''<a href="/resource-details/source-name:ZENODO/source-id:25688508/ts:abc123"><i></i>&nbsp;{TITLE}</a>
<span class="badge resource_doi" title="DOI">{DOI}</span>'''

class NFDI4DSTests(unittest.TestCase):
    def setUp(self):
        self.ontology = {'name':'OAKE', 'full_name':TITLE[7:], 'uri':BASE}
        self.config = {'search_url':'https://nfdi-search.nliwod.org/results?txtSearchTerm={query}'}
        self.zconfig = {'concept_doi':CONCEPT, 'concept_record_id':'25158233'}
        self.report = {'registries':{'zenodo':{'concept_doi':CONCEPT, 'concept_record_id':25158233,
            'record_id':25688508, 'version_doi':DOI, 'indexed_version':'0.1.4', 'title':TITLE,
            'publication_status':'published'}}, 'services':{'zenodo':{'status':'AVAILABLE'},'nfdi4ds':{}}, 'checks':[]}
        p = patch.object(monitor,'MONITORING_REPORT',self.report); p.start(); self.addCleanup(p.stop)

    def check(self, html=HTML):
        with patch.object(monitor,'fetch',return_value=html):
            monitor.check_nfdi4ds(self.config,self.ontology,self.zconfig,30)
        return self.report['services']['nfdi4ds']['status']

    def test_match(self):
        self.assertEqual(self.check(),'AVAILABLE')
        self.assertEqual(self.report['registries']['nfdi4ds']['indexed_version'],'0.1.4')

    def test_echo_only(self):
        self.assertEqual(self.check(f'<input value="{DOI}">'),'UNAVAILABLE')

    def test_wrong_id(self):
        self.assertEqual(self.check(HTML.replace('source-id:25688508','source-id:123')),'UNAVAILABLE')

    def test_wrong_title(self):
        self.assertEqual(self.check(HTML.replace(TITLE,'Other ontology')),'UNAVAILABLE')

    def test_wrong_doi(self):
        self.assertEqual(self.check(HTML.replace(DOI,'10.5281/zenodo.123')),'UNAVAILABLE')

    def test_zenodo_unverified(self):
        self.report['registries']['zenodo']['concept_doi']='wrong'
        self.assertEqual(self.check(),'SKIPPED')

    def test_consolidation(self):
        self.check(); stamp='2027-01-02T10:00:00Z'
        self.report.update(ontology=self.ontology,generated_at=stamp)
        self.report['services']['nfdi4ds']['updated_at']=stamp
        config={'catalogues':[{'id':'nfdi4ds','status':'indexed','last_verified':'2027-01-01','registered_at':None}]}
        result=consolidate(config,self.report)
        self.assertEqual(result['catalogues'][0]['indexed_version'],'0.1.4')
        self.assertIsNone(result['catalogues'][0]['registered_at'])
        self.report['services']['nfdi4ds']['status']='UNAVAILABLE'
        self.assertEqual(consolidate(result,self.report),result)
