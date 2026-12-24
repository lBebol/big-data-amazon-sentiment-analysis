import unittest
from evaluate import metrics
from preprocess import candidates, feature_pipeline, normalize
from cluster import session
from pyspark.sql import functions as F


class MetricTests(unittest.TestCase):
    def test_macro_zero_division(self):
        m = metrics([[5, 0], [5, 0]])
        self.assertEqual(m["accuracy"], .5)
        self.assertEqual(m["precision"], .25)
        self.assertAlmostEqual(m["f1"], 1/3)

    def test_empty(self):
        with self.assertRaises(ValueError):
            metrics([[0, 0], [0, 0]])


class SparkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = session("Pipeline tests")

    @classmethod
    def tearDownClass(cls):
        cls.s.stop()

    def test_duplicates_conflicts_and_invalids(self):
        df = self.s.createDataFrame([("1", None, "It isn't good!"), ("2", "A", "it ISN'T good"),
                                     ("0", "x", "bad label"), ("1", "", None), ("1", "x", "!!!")],
                                    ["class_index", "review_title", "review_text"])
        groups = candidates(df).collect()
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0].copies, 2)
        self.assertNotEqual(groups[0].label, groups[0].upper)

    def test_negation_and_nonnegativity(self):
        df = self.s.createDataFrame([("not good",), ("NO <b>good</b>",), ("terrible",)], ["raw"])
        df = df.select(normalize(F.col("raw")).alias("text"))
        rows = feature_pipeline().fit(df).transform(df).collect()
        self.assertIn("not", rows[0].words)
        self.assertIn("no", rows[1].words)
        self.assertTrue(all((r.features.values >= 0).all() for r in rows))


if __name__ == "__main__":
    unittest.main()
