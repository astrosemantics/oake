"""Synthetic audit #167 regression tests; not normative validation."""
from pathlib import Path
import unittest
from rdflib import Graph, Namespace, Literal

EX = Namespace('https://example.org/oake/audit167/')
PREFIX = '''PREFIX ex: <https://example.org/oake/audit167/>
PREFIX ssn: <http://www.w3.org/ns/ssn/>
PREFIX prov: <http://www.w3.org/ns/prov#>
'''

class ConfigurationPilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = Graph().parse(Path(__file__).with_name('configuration-modelling-pilot.ttl'), format='turtle')

    def rows(self, query):
        return {tuple(row) for row in self.graph.query(PREFIX + query)}

    def test_t01_station_continuity(self):
        self.assertEqual(self.rows('''SELECT ?system ?config WHERE {
          ?deployment a ssn:Deployment ; ex:atStation ex:stationA ;
            ssn:deployedSystem ?system ; ex:usesConfiguration ?config .
          ?config ex:describesSystem ?system .
        }'''), {(EX.mk1, EX.a1), (EX.mk2, EX.a2)})
        self.assertEqual(self.rows('''SELECT ?new ?old WHERE {
          ?new prov:wasRevisionOf ?old .
          ?d1 ex:atStation ex:stationA ; ex:usesConfiguration ?old .
          ?d2 ex:atStation ex:stationA ; ex:usesConfiguration ?new .
        }'''), {(EX.a2, EX.a1)})

    def test_t02_hardware_change(self):
        self.assertEqual(self.rows('''SELECT ?system ?config ?lens WHERE {
          ?d ex:atStation ex:stationB ; ssn:deployedSystem ?system ; ex:usesConfiguration ?config .
          ?config ex:describesSystem ?system ; ex:recordsComponent ?lens .
        }'''), {(EX.cameraSystem, EX.b1, EX.lensA), (EX.cameraSystem, EX.b2, EX.lensB)})

    def test_t03_sampling_change(self):
        self.assertEqual(self.rows('''SELECT ?system ?config ?seconds WHERE {
          ?d ex:atStation ex:stationC ; ssn:deployedSystem ?system ; ex:usesConfiguration ?config .
          ?config ex:describesSystem ?system ; ex:sampleIntervalSeconds ?seconds .
        }'''), {(EX.photometer, EX.c1, Literal(60)), (EX.photometer, EX.c2, Literal(30))})

if __name__ == '__main__':
    unittest.main(verbosity=2)
