"""Single source of truth for the experiment. Do not change values after Day 3
(changing them after seeing results is tuning on the test set)."""

PRIMARY_SEED = 42
SEEDS = [42, 1, 2, 3, 4]
TEST_SIZE = 0.20

MODEL_NAMES = ["nb", "lr", "svm"]
CONFIGS = ["base", "d1", "d2", "d1d2"]
CONDITIONS = ["clean", "a1", "a2", "a3", "combined"]

# Strengths swept only for the damage-vs-strength plot (baselines).
A1_STRENGTHS = [0.3, 0.6, 1.0]
A2_STRENGTHS = [5, 10, 20]
A3_STRENGTHS = [1, 2, 3]

# TODO(Day 3, P2+P3): freeze the main-table strengths, then never touch them.
MAIN = {"a1": 0.6, "a2": 10, "a3": 2}

TOP_SPAM_K = 60
TOP_HAM_K = 150

# Offset so training-time attacked copies never share randomness with test attacks.
AUGMENT_SEED_OFFSET = 10_000
