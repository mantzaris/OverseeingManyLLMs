"""Audit saved figure inputs against independent scenario and application records.

These are provenance/estimand checks, not copies of plotting implementation.
Generate all five figures before running this artifact-dependent test module.
"""
import csv
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean
import unittest


ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT / "artifacts/review_breaking_points"
NEW = ROOT / "artifacts/review_figure_followup"


def rows(path):
    with gzip.open(path, "rt") if path.suffix == ".gz" else path.open() as stream:
        return list(csv.DictReader(stream))


def document(path):
    return json.loads(path.read_text())


def keyed_by_seed(records, policy, admission=None):
    selected = [r for r in records if r["policy"] == policy and
                (admission is None or r["admission"] == admission)]
    result = {int(r["seed"]): r for r in selected}
    if len(selected) != len(result):
        raise AssertionError("A policy has duplicated scenario seeds")
    return result


class FigureProvenanceTests(unittest.TestCase):
    def test_recorded_sources_match_current_files(self):
        manifest = document(NEW / "figure_manifest.json")
        self.assertEqual(len(manifest["figures"]), 5)
        for name, digest in manifest["sources_sha256"].items():
            with self.subTest(source=name):
                self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest)
        self.assertEqual(hashlib.sha256((ROOT / "research/review_figure_followup/plot.py").read_bytes()).hexdigest(),
                         manifest["python_plot_source_sha256"])

    def test_congestion_uses_paired_primary_slice_and_selected_baseline(self):
        declaration = document(OLD / "ab/confirmation_declaration.json")
        self.assertEqual(declaration["selected_simple"], "greedy")
        declared_seeds = set(declaration["seeds"])
        self.assertEqual(len(declared_seeds), 384)
        effects = rows(NEW / "plot_data/congestion_effect.csv")
        completions = rows(NEW / "plot_data/congestion_completion.csv")
        saved_pairs = rows(OLD / "ab/paired.csv")
        selected = [c for c in declaration["conditions"] if
                    c["family"] == "A" and c["c"] == .7 and c["h"] == .1]
        self.assertEqual(len(selected), 5)
        for condition in selected:
            with self.subTest(slack=condition["slack"]):
                raw = rows(OLD / "ab/confirmation" / (condition["condition_id"] + ".csv.gz"))
                search = keyed_by_seed(raw, "search", "signed")
                greedy = keyed_by_seed(raw, "greedy", "signed")
                self.assertEqual(set(search), declared_seeds)
                self.assertEqual(set(greedy), declared_seeds)
                for seed in declared_seeds:
                    self.assertEqual(search[seed]["initial_loss"], greedy[seed]["initial_loss"])
                shown = next(r for r in effects if float(r["slack"]) == condition["slack"])
                self.assertEqual(shown["source"], "main_confirmation")
                delta = mean(float(search[s]["loss"]) - float(greedy[s]["loss"]) for s in declared_seeds)
                self.assertAlmostEqual(float(shown["mean"]), delta)
                source = next(r for r in saved_pairs if r["condition_id"] == condition["condition_id"]
                              and r["admission"] == "signed" and r["comparison"] == "search_minus_greedy"
                              and r["metric"] == "loss")
                for key in ("mean", "ci_low", "ci_high"):
                    self.assertAlmostEqual(float(shown[key]), float(source[key]))
                for policy, block in (("search", search), ("greedy", greedy)):
                    completion = next(r for r in completions if float(r["slack"]) == condition["slack"]
                                      and r["policy"] == policy)
                    self.assertAlmostEqual(float(completion["mean"]),
                                           mean(float(r["timely_reviews"]) / 6 for r in block.values()))

    def test_abundance_control_remains_independent_and_exactly_tied(self):
        raw = rows(OLD / "ab/abundance_control/raw.csv.gz")
        declared_seeds = set(document(OLD / "ab/confirmation_declaration.json")["seeds"])
        review_policies = {r["policy"] for r in raw} - {"no_review"}
        reference = keyed_by_seed(raw, "search")
        self.assertEqual(len(reference), 384)
        self.assertTrue(set(reference).isdisjoint(declared_seeds))
        for policy in review_policies:
            block = keyed_by_seed(raw, policy)
            self.assertEqual(set(block), set(reference))
            for seed, row in block.items():
                self.assertEqual(float(row["timely_reviews"]), 6)
                self.assertEqual(float(row["loss"]), float(reference[seed]["loss"]))
        control = next(r for r in rows(NEW / "plot_data/congestion_effect.csv") if float(r["slack"]) == 24)
        self.assertEqual(control["source"], "independent_abundance_control")
        for key in ("mean", "ci_low", "ci_high"):
            self.assertEqual(float(control[key]), 0)

    def test_reviewer_counts_and_net_gain_match_same_grouped_cases(self):
        inputs = {"Qwen": rows(OLD / "empirical/hvac_transitions.csv"),
                  "Phi": rows(OLD / "reviewer/evaluation_transitions.csv")}
        summaries = {"Qwen": document(OLD / "empirical/historical_summary.json"),
                     "Phi": document(OLD / "reviewer/summary.json")["evaluation"]}
        plotted_counts = rows(NEW / "plot_data/reviewer_transitions.csv")
        plotted_gains = rows(NEW / "plot_data/reviewer_net_gain.csv")
        case_truth = []
        for model, raw in inputs.items():
            self.assertEqual(len(raw), 54)
            self.assertEqual(len({r["run_id"] for r in raw}), 18)
            self.assertEqual(sum(int(r["initial_error"]) for r in raw), 35)
            case_truth.append({r["case_id"]: (r["run_id"], r["mode"], r["initial_error"]) for r in raw})
            counts = {metric: sum(int(r[metric]) for r in raw) for metric in ("correction", "harm")}
            for metric, value in counts.items():
                shown = next(r for r in plotted_counts if r["reviewer"] == model and r["metric"] == metric)
                self.assertEqual(int(float(shown["count"])), value)
                self.assertEqual(int(float(shown["windows"])), len(raw))
            gain = next(r for r in plotted_gains if r["reviewer"] == model)
            self.assertAlmostEqual(float(gain["mean"]), (counts["correction"] - counts["harm"]) / len(raw))
            for display, source in (("ci_low", "low"), ("ci_high", "high")):
                self.assertEqual(float(gain[display]), summaries[model]["g_net_gain"][source])
        self.assertEqual(case_truth[0], case_truth[1])

    def test_planning_effect_uses_same_queues_and_each_planners_own_clock(self):
        raw = rows(OLD / "scaling/raw_metrics.csv")
        for shown in rows(NEW / "plot_data/planning_effect.csv"):
            size = int(float(shown["n"]))
            mapping = float(shown["seconds_per_tick"])
            self.assertEqual(shown["metric"], "expected_loss")
            self.assertEqual(shown["planner"], "exact")
            self.assertEqual(shown["comparator"], "greedy")
            blocks = {}
            for policy in ("exact", "greedy"):
                block = [r for r in raw if int(r["n"]) == size and r["planner"] == policy
                         and float(r["seconds_per_tick"]) == mapping]
                blocks[policy] = {int(r["seed"]): r for r in block}
                self.assertEqual(len(block), 32)
                self.assertEqual(len(blocks[policy]), 32)
                for row in block:
                    expected_delay = float(row["plan_elapsed_seconds"]) / mapping if mapping else 0
                    self.assertAlmostEqual(float(row["delay_ticks"]), expected_delay)
            self.assertEqual(set(blocks["exact"]), set(blocks["greedy"]))
            differences = []
            for seed, exact in blocks["exact"].items():
                greedy = blocks["greedy"][seed]
                self.assertEqual(exact["no_review_expected_loss"], greedy["no_review_expected_loss"])
                differences.append(float(exact["expected_loss"]) - float(greedy["expected_loss"]))
            self.assertAlmostEqual(float(shown["difference"]), mean(differences))

    def test_duration_grid_preserves_truth_and_paired_estimand(self):
        declaration = document(NEW / "duration_refinement/declaration.json")
        plotted = rows(NEW / "plot_data/duration_loss.csv")
        self.assertEqual(len(plotted), len(declaration["ratios"]))
        self.assertEqual({float(r["ratio"]) for r in plotted}, set(declaration["ratios"]))
        expected_seeds = set(range(declaration["seed_start"], declaration["seed_start"] + declaration["replications"]))
        self.assertEqual(len(expected_seeds), 1536)
        no_review_reference = None
        for shown in plotted:
            ratio = float(shown["ratio"])
            raw = rows(NEW / "duration_refinement/confirmation" / ("ratio_%.3f.csv.gz" % ratio))
            search = keyed_by_seed(raw, "search")
            greedy = keyed_by_seed(raw, "greedy")
            no_review = keyed_by_seed(raw, "no_review")
            for block in (search, greedy, no_review):
                self.assertEqual(set(block), expected_seeds)
            truth = {s: (r["loss"], r["expected_loss"]) for s, r in no_review.items()}
            if no_review_reference is None:
                no_review_reference = truth
            self.assertEqual(truth, no_review_reference)
            delta = mean(float(search[s]["loss"]) - float(greedy[s]["loss"]) for s in expected_seeds)
            self.assertAlmostEqual(float(shown["mean"]), delta)
            self.assertEqual(float(shown["n"]), len(expected_seeds))
            self.assertEqual(shown["comparison"], "search_minus_greedy")
            self.assertEqual(shown["metric"], "loss")
            self.assertLessEqual(float(shown["simultaneous_low"]), float(shown["ci_low"]))
            self.assertGreaterEqual(float(shown["simultaneous_high"]), float(shown["ci_high"]))

    def test_joint_display_uses_batch_means_and_joint_expectations(self):
        raw = rows(NEW / "joint_timing/raw.csv.gz")
        summary = rows(NEW / "joint_timing/summary.csv")
        shown = [r for r in summary if r["policy"] == "marginal_admission" and
                 r["metric"] in ("gain", "corrections", "harmful_changes")]
        groups = {}
        for row in raw:
            if row["policy"] == "marginal_admission":
                groups.setdefault(float(row["theta"]), []).append(row)
        initial_reference = None
        for theta, block in groups.items():
            self.assertEqual(len(block), 2048)
            self.assertEqual(len({r["seed"] for r in block}), 2048)
            self.assertEqual({int(r["trials"]) for r in block}, {32})
            initial = {r["seed"]: (r["initial_error_rate"], r["potential_correction_mass"],
                                   r["potential_harm_mass"]) for r in block}
            if initial_reference is None:
                initial_reference = initial
            self.assertEqual(initial, initial_reference)
            for row in block:
                self.assertAlmostEqual(float(row["gain"]), float(row["corrections"]) - float(row["harmful_changes"]))
            for metric in ("gain", "corrections", "harmful_changes"):
                point = next(r for r in shown if float(r["theta"]) == theta and r["metric"] == metric)
                self.assertEqual(int(point["independent_scenarios"]), 2048)
                self.assertAlmostEqual(float(point["mean"]), mean(float(r[metric]) for r in block))
                if metric == "gain":
                    exact = .05 + (.15 if theta < 0 else .20) * theta
                    self.assertAlmostEqual(float(point["analytic"]), exact)


if __name__ == "__main__":
    unittest.main()
