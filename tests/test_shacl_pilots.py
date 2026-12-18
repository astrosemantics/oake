"""Offline SHACL profile tests, plus a separate chronological check."""
import os
import unittest
from pathlib import Path
from rdflib import Graph, Namespace, Literal, RDF, SH
from rdflib.namespace import XSD

ROOT = Path(__file__).resolve().parents[1]
O = Namespace('https://w3id.org/astrosemantics/oake/')
S = Namespace('http://www.w3.org/ns/sosa/')
P = Namespace('http://www.w3.org/ns/prov#')
T = Namespace('http://www.w3.org/2006/time#')

CORE = ('network-participation-record-pilot', 'recognition-record-pilot',
        'darksky-history-oake-pilot', 'tess-ecosystem-pilot')
OBS = ('allsky-kersaint-plabennec', 'allsky-deployments', 'tess-stars1523',
       'wmo-phenomenon-pilot')


def load(*names):
    g = Graph()
    for name in names:
        g.parse(ROOT / 'examples' / (name + '.ttl'), format='turtle')
    return g


def reversed_periods(graph):
    # Closed-begin / open-end convention used in the candidate SPARQL tests.
    # Missing endpoints are unknown, not evidence of infinite validity.
    return list(graph.query('''PREFIX oake: <https://w3id.org/astrosemantics/oake/>
        PREFIX time: <http://www.w3.org/2006/time#>
        PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
        SELECT DISTINCT ?record WHERE {
            ?record oake:validDuring ?period .
            ?period time:hasBeginning/time:inXSDDateTimeStamp ?begin ;
                    time:hasEnd/time:inXSDDateTimeStamp ?end .
            FILTER(xsd:dateTime(STR(?begin)) >= xsd:dateTime(STR(?end)))
        }'''))


class TemporalPilotTests(unittest.TestCase):
    def test_fixture_targets_exist(self):
        core = load(*CORE)
        obs = load(*OBS)
        for c in (O.NetworkParticipation, O.RecognitionAward, O.RecognitionProgramme):
            self.assertTrue(any(core.subjects(RDF.type, c)), c)
        for c in (S.Observation, S.Deployment):
            self.assertTrue(any(obs.subjects(RDF.type, c)), c)

    def test_chronological_order(self):
        self.assertEqual(reversed_periods(load(*CORE)), [])

    def test_reversed_period_rejected(self):
        g = load('network-participation-record-pilot')
        # Use a dated record rather than rely on RDF iteration order.
        record, interval = next(g.subject_objects(O.validDuring))
        end = g.value(interval, T.hasEnd)
        g.set((end, T.inXSDDateTimeStamp, Literal('2000-01-01T00:00:00Z', datatype=XSD.dateTimeStamp)))
        self.assertIn(record, {r.record for r in reversed_periods(g)})


@unittest.skipIf(os.environ.get('OAKE_SKIP_SHACL') == '1',
                 'Explicit local opt-out: pySHACL not available; never set in CI')
class SHACLPilotTests(unittest.TestCase):
    def validate(self, g, profile):
        from pyshacl import validate
        profiles = (profile,) if isinstance(profile, str) else profile
        shapes = Graph()
        for name in profiles:
            shapes.parse(ROOT / 'shapes' / (name + '.ttl'), format='turtle')
        return validate(g, shacl_graph=shapes,
                        inference='none', meta_shacl=True, do_owl_imports=False,
                        abort_on_first=False)

    def assert_conforms(self, g, profile):
        conforms, _, report = self.validate(g, profile)
        self.assertTrue(conforms, report)

    def assert_violation(self, g, profile, focus, path, component):
        conforms, report, details = self.validate(g, profile)
        self.assertFalse(conforms, details)
        results = list(report.subjects(RDF.type, SH.ValidationResult))
        self.assertTrue(any(report.value(r, SH.focusNode) == focus and
                            report.value(r, SH.resultPath) == path and
                            report.value(r, SH.sourceConstraintComponent) == component
                            for r in results), details)

    def test_core_fixtures(self):
        for name in CORE:
            with self.subTest(name=name):
                self.assert_conforms(load(name), 'core-pilot')

    def test_observation_fixtures(self):
        for name in OBS:
            with self.subTest(name=name):
                self.assert_conforms(load(name), 'observation-pilot')

    def test_explicit_observation_context(self):
        for name in ('allsky-kersaint-plabennec', 'tess-stars1523', 'wmo-phenomenon-pilot'):
            with self.subTest(name=name):
                graph = load(name)
                self.assertTrue(any(graph.subjects(RDF.type, S.Observation)))
                self.assert_conforms(graph, ('observation-pilot', 'observation-context'))

    def test_partial_context_remains_valid_in_minimal_profile(self):
        for name in ('allsky-kersaint-plabennec', 'tess-stars1523', 'wmo-phenomenon-pilot'):
            graph = load(name)
            for focus in set(graph.subjects(RDF.type, S.Observation)):
                for path in (S.hasFeatureOfInterest, S.observedProperty):
                    with self.subTest(name=name, focus=focus, path=path):
                        partial = Graph()
                        partial += graph
                        partial.remove((focus, path, None))
                        self.assert_conforms(partial, 'observation-pilot')
                        self.assert_violation(partial, ('observation-pilot', 'observation-context'),
                                              focus, path, SH.MinCountConstraintComponent)

    def test_combined_graphs(self):
        self.assert_conforms(load(*CORE, *OBS), 'core-pilot')
        self.assert_conforms(load(*CORE, *OBS), 'observation-pilot')

    def test_participation_without_network(self):
        g = load('network-participation-record-pilot')
        focus = next(g.subjects(RDF.type, O.NetworkParticipation))
        g.remove((focus, O.inObservingNetwork, None))
        self.assert_violation(g, 'core-pilot', focus, O.inObservingNetwork, SH.MinCountConstraintComponent)

    def test_award_without_provenance(self):
        g = load('recognition-record-pilot')
        focus = next(g.subjects(RDF.type, O.RecognitionAward))
        g.remove((focus, P.wasDerivedFrom, None))
        self.assert_violation(g, 'core-pilot', focus, P.wasDerivedFrom, SH.MinCountConstraintComponent)

    def test_award_literal_recipient(self):
        g = load('darksky-history-oake-pilot')
        focus = next(g.subjects(RDF.type, O.RecognitionAward))
        g.set((focus, O.recognitionRecipient, Literal('not an IRI')))
        self.assert_violation(g, 'core-pilot', focus, O.recognitionRecipient, SH.NodeKindConstraintComponent)

    def test_deployment_without_system(self):
        g = load('allsky-deployments')
        focus = next(g.subjects(RDF.type, S.Deployment))
        g.remove((focus, S.deployedSystem, None))
        self.assert_violation(g, 'observation-pilot', focus, S.deployedSystem, SH.MinCountConstraintComponent)

    def test_observation_without_sensor(self):
        g = load('tess-stars1523')
        focus = next(g.subjects(RDF.type, S.Observation))
        g.remove((focus, S.madeBySensor, None))
        self.assert_violation(g, 'observation-pilot', focus, S.madeBySensor, SH.MinCountConstraintComponent)
