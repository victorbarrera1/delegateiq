import unittest, json
from iq import description, features, MARK, metrics, evaluate, Path

class Tests(unittest.TestCase):
    def test_boundary(self):
        self.assertEqual(description('Read it\n'+MARK+' delegate'), 'Read it')
        for text in ['Read',MARK*2]:
            with self.assertRaises(ValueError):
                description(text)
        self.assertEqual(features('Read\nUse sub-agents'),features('Read'))
    def test_metrics(self):
        self.assertEqual(metrics([(0,1),(1,1)])['matrix'],[[0,1],[0,1]])
    def test_holdout(self):
        rows=[(str(i),str(i//4),i%2,[i]) for i in range(12)]
        def first(r):
            res=evaluate(r)
            return res['thresholds']['0'], [c['actions'] for c in res['cases'][:4]]
        self.assertEqual(first(rows),first([(i,d,1-y if d=='0' else y,x) for i,d,y,x in rows]))
    def test_report(self):
        r=json.loads(Path('report.json').read_text())
        self.assertEqual(len(set(c['id'] for c in r['cases'])),166)
        self.assertEqual(sum(c['y'] for c in r['cases']),89)
    def test_review(self):
        from iq import selective,route
        self.assertEqual(route(dict(uncertainty=.9,delegate=False),.9),2)
        cases=[dict(y=y,actions={'a':a}) for y,a in [(1,0),(1,1),(1,2),(0,0)]]
        m=selective(cases,'a')
        self.assertEqual((m['coverage'],m['recall_auto'],m['recall_all'],m['omission_auto']),(.75,.5,1/3,1/3))
        self.assertIsNone(selective(cases[2:3],'a')['omission_auto'])
