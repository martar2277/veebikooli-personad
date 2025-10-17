"""Profile generation using Latin Hypercube Sampling and balanced slicing."""

import random
from collections import defaultdict
from itertools import product, cycle
from typing import Dict, List, Tuple, Any

import numpy as np
import pandas as pd

from .utils.logger import get_logger

logger = get_logger(__name__)


class ProfileGenerator:
    """Generates balanced user profiles using Latin Hypercube Sampling."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize profile generator with configuration.

        Args:
            config: Configuration dictionary with profile_generation section
        """
        self.config = config['profile_generation']
        self.n_slices = self.config['n_slices']
        self.n_intra = self.config['n_intra_slice']
        self.age_min = self.config['age_min']
        self.age_max = self.config['age_max']
        self.random_seed = self.config['random_seed']

        self.primary_vars = self.config['primary_variables']
        self.secondary_vars = self.config['secondary_variables']

        # Set random seeds
        random.seed(self.random_seed)
        np.random.seed(self.random_seed)

        logger.info(f"Initialized ProfileGenerator: {self.n_slices} slices × {self.n_intra} profiles each")

    def generate(self) -> pd.DataFrame:
        """
        Generate balanced user profiles.

        Returns:
            DataFrame with generated profiles
        """
        logger.info("Starting profile generation...")

        # Step 1: Create balanced primary variable slices
        selected_slices = self._create_balanced_slices()
        logger.info(f"Created {len(selected_slices)} balanced slices")

        # Step 2: Generate secondary variable assignments
        total_profiles = len(selected_slices) * self.n_intra
        secondary_assignments = self._create_secondary_assignments(total_profiles)
        logger.info(f"Will generate {total_profiles} total profiles")

        # Step 3: Generate profiles with LHS for age
        profiles = self._generate_profiles(selected_slices, secondary_assignments)

        df = pd.DataFrame(profiles)
        logger.info(f"Profile generation complete: {len(df)} profiles created")

        return df

    def _create_balanced_slices(self) -> List[Tuple]:
        """
        Create balanced slices of primary variables.

        Returns:
            List of tuples representing primary variable combinations
        """
        # Calculate desired quotas for each level
        quotas = self._calculate_quotas(self.primary_vars, self.n_slices)

        # Generate all possible combinations
        all_combos = list(product(*self.primary_vars.values()))

        # Greedy selection to balance quotas
        selected = self._greedy_select_slices(all_combos, list(self.primary_vars.keys()), quotas)

        # Fill remaining if needed
        if len(selected) < self.n_slices:
            remaining_needed = self.n_slices - len(selected)
            leftovers = [c for c in all_combos if c not in selected]
            random.shuffle(leftovers)
            selected.extend(leftovers[:remaining_needed])

        return selected

    def _calculate_quotas(self, variables: Dict[str, List[str]], n_total: int) -> Dict[str, Dict[str, int]]:
        """
        Calculate balanced quotas for each variable level.

        Args:
            variables: Dictionary of variable names to level lists
            n_total: Total number of items to distribute

        Returns:
            Dictionary mapping variable names to level quotas
        """
        quotas = {}
        for var, levels in variables.items():
            base = n_total // len(levels)
            remainder = n_total % len(levels)

            level_quotas = {level: base for level in levels}

            # Distribute remainder
            for level in levels[:remainder]:
                level_quotas[level] += 1

            quotas[var] = level_quotas

        return quotas

    def _greedy_select_slices(
        self,
        all_combos: List[Tuple],
        var_keys: List[str],
        quotas: Dict[str, Dict[str, int]]
    ) -> List[Tuple]:
        """
        Greedily select slices to balance quota requirements.

        Args:
            all_combos: All possible variable combinations
            var_keys: Ordered list of variable names
            quotas: Desired quotas for each level

        Returns:
            List of selected combinations
        """
        remaining = {var: quotas[var].copy() for var in quotas}
        selected = []

        def score_combo(combo: Tuple) -> int:
            """Score combination based on remaining quotas."""
            total = 0
            for i, var in enumerate(var_keys):
                level = combo[i]
                total += remaining[var].get(level, 0)
            return total

        candidates = all_combos.copy()
        random.shuffle(candidates)

        for _ in range(self.n_slices * 5):  # Max iterations
            if len(selected) >= self.n_slices:
                break

            if not candidates:
                break

            # Find best candidate
            best = max(candidates, key=score_combo)

            if score_combo(best) <= 0:
                # Try to find any positive score
                positive = [c for c in candidates if score_combo(c) > 0]
                if not positive:
                    break
                best = max(positive, key=score_combo)

            selected.append(best)

            # Update remaining quotas
            for i, var in enumerate(var_keys):
                level = best[i]
                if remaining[var][level] > 0:
                    remaining[var][level] -= 1

            candidates.remove(best)

        return selected

    def _create_secondary_assignments(self, n_total: int) -> Dict[str, List[str]]:
        """
        Create balanced assignments for secondary variables.

        Args:
            n_total: Total number of assignments needed

        Returns:
            Dictionary mapping variable names to assignment lists
        """
        assignments = {}

        for var, levels in self.secondary_vars.items():
            # Cycle through levels to ensure balance
            order = list(levels)
            random.shuffle(order)
            cycled = []
            iterator = cycle(order)

            for _ in range(n_total):
                cycled.append(next(iterator))

            assignments[var] = cycled

        return assignments

    def _generate_profiles(
        self,
        slices: List[Tuple],
        secondary_assignments: Dict[str, List[str]]
    ) -> List[Dict[str, Any]]:
        """
        Generate complete profiles from slices and secondary assignments.

        Args:
            slices: Primary variable slices
            secondary_assignments: Pre-assigned secondary variables

        Returns:
            List of profile dictionaries
        """
        profiles = []
        primary_keys = list(self.primary_vars.keys())
        secondary_keys = list(self.secondary_vars.keys())

        sec_idx_track = {var: 0 for var in secondary_keys}
        rng = np.random.default_rng(self.random_seed + 100)

        for slice_id, combo in enumerate(slices):
            # Generate ages using Latin Hypercube Sampling
            ages = self._latin_hypercube_uniform(
                self.n_intra,
                low=self.age_min,
                high=self.age_max,
                rng=rng
            )
            ages = np.round(ages).astype(int)

            # Create profiles for this slice
            for intra_rank, age in enumerate(ages):
                profile = {
                    "slice_id": slice_id,
                    "lhs_rank": intra_rank,
                }

                # Add primary variables
                for i, var in enumerate(primary_keys):
                    profile[var] = combo[i]

                # Add age
                profile["vanus"] = int(age)

                # Add secondary variables
                for var in secondary_keys:
                    idx = sec_idx_track[var]
                    profile[var] = secondary_assignments[var][idx]
                    sec_idx_track[var] = (idx + 1) % len(secondary_assignments[var])

                profiles.append(profile)

        return profiles

    def _latin_hypercube_uniform(
        self,
        n: int,
        low: float = 0.0,
        high: float = 1.0,
        rng: np.random.Generator = None
    ) -> np.ndarray:
        """
        Generate samples using Latin Hypercube Sampling.

        Args:
            n: Number of samples
            low: Lower bound
            high: Upper bound
            rng: NumPy random generator

        Returns:
            Array of sampled values
        """
        if rng is None:
            rng = np.random.default_rng()

        # Divide range into n equal intervals
        intervals = np.linspace(0, 1, n + 1)

        # Sample uniformly within each interval
        samples = rng.random(n)
        samples = intervals[:-1] + samples * (intervals[1:] - intervals[:-1])

        # Shuffle to remove correlation
        rng.shuffle(samples)

        # Scale to desired range
        return low + samples * (high - low)

    def save_profiles(self, df: pd.DataFrame, output_csv: str, output_ndjson: str) -> None:
        """
        Save profiles to CSV and NDJSON formats.

        Args:
            df: Profiles DataFrame
            output_csv: Path for CSV output
            output_ndjson: Path for NDJSON output
        """
        import json

        logger.info(f"Saving profiles to {output_csv} and {output_ndjson}")

        # Save CSV
        df.to_csv(output_csv, index=False, encoding="utf-8")

        # Save NDJSON
        with open(output_ndjson, "w", encoding="utf-8") as f:
            for _, row in df.iterrows():
                json.dump(row.to_dict(), f, ensure_ascii=False)
                f.write("\n")

        logger.info(f"Saved {len(df)} profiles successfully")

    def generate_balance_report(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate balance report showing distribution of variables.

        Args:
            df: Profiles DataFrame

        Returns:
            Report DataFrame
        """
        import json

        report_rows = []

        # Overall stats
        report_rows.append({
            "metric": "N_slices_selected",
            "value": df['slice_id'].nunique()
        })
        report_rows.append({
            "metric": "Profiles_total",
            "value": len(df)
        })

        # Primary variable distributions
        for var in self.primary_vars.keys():
            if var in df.columns:
                counts = df[var].value_counts().to_dict()
                report_rows.append({
                    "metric": f"PRIMARY::{var}",
                    "value": json.dumps(counts, ensure_ascii=False)
                })

        # Age statistics
        if "vanus" in df.columns:
            age_stats = df["vanus"].describe().to_dict()
            report_rows.append({
                "metric": "AGE_summary",
                "value": json.dumps({k: float(v) for k, v in age_stats.items()})
            })

        # Selected secondary variable distributions
        for var in ["sugu", "haridustase", "maine", "töökontaktid"]:
            if var in df.columns:
                counts = df[var].value_counts().to_dict()
                report_rows.append({
                    "metric": f"SECONDARY::{var}",
                    "value": json.dumps(counts, ensure_ascii=False)
                })

        return pd.DataFrame(report_rows)
