"""Persona clustering using K-means with optimal cluster selection."""

from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.metrics import silhouette_score

from .utils.logger import get_logger

logger = get_logger(__name__)


class PersonaClusterer:
    """Clusters profiles into personas using K-means algorithm."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize persona clusterer with configuration.

        Args:
            config: Configuration dictionary with clustering section
        """
        self.config = config['clustering']
        self.kmeans_config = self.config.get('kmeans', {})
        self.k_range = self.kmeans_config.get('k_range', [2, 10])
        self.n_init = self.kmeans_config.get('n_init', 10)
        self.random_state = self.kmeans_config.get('random_state', 42)
        self.auto_select = self.kmeans_config.get('auto_select', True)

        self.feature_columns = self.config.get('feature_columns', [])
        self.plot_results = self.config.get('plot_results', True)
        self.plot_format = self.config.get('plot_format', 'png')

        logger.info(
            f"Initialized PersonaClusterer: k_range={self.k_range}, "
            f"auto_select={self.auto_select}"
        )

    def cluster(
        self,
        original_df: pd.DataFrame,
        llm_responses_df: pd.DataFrame,
        n_clusters: Optional[int] = None,
        output_dir: Optional[str] = None
    ) -> Tuple[pd.DataFrame, int]:
        """
        Cluster profiles into personas.

        Args:
            original_df: Original profile DataFrame
            llm_responses_df: LLM analysis results
            n_clusters: Number of clusters (if None, will auto-select)
            output_dir: Directory for output files and plots

        Returns:
            Tuple of (clustered DataFrame, optimal k)
        """
        logger.info("Starting persona clustering...")

        # Merge data
        full_df = self._merge_dataframes(original_df, llm_responses_df)

        # Prepare features
        encoded_df, feature_names = self._prepare_features(full_df)

        # Scale features
        scaled_features = self._scale_features(encoded_df)

        # Determine optimal k
        if n_clusters is None and self.auto_select:
            optimal_k = self._find_optimal_k(scaled_features, output_dir)
        elif n_clusters is None:
            optimal_k = 6  # Default
            logger.info(f"Using default number of clusters: {optimal_k}")
        else:
            optimal_k = n_clusters
            logger.info(f"Using specified number of clusters: {optimal_k}")

        # Perform clustering
        persona_labels = self._perform_clustering(scaled_features, optimal_k)

        # Add labels to original data
        result_df = full_df.copy()
        result_df['persona_id'] = persona_labels

        # Generate analysis
        if output_dir:
            self._analyze_personas(result_df, output_dir)

        logger.info(f"Clustering complete: {optimal_k} personas identified")

        return result_df, optimal_k

    def _merge_dataframes(
        self,
        original_df: pd.DataFrame,
        llm_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Merge original profiles with LLM responses.

        Args:
            original_df: Original profile data
            llm_df: LLM analysis results

        Returns:
            Merged DataFrame
        """
        logger.info("Merging original profiles with LLM responses...")

        # Add profile_id to original if missing
        if 'profile_id' not in original_df.columns:
            original_df = original_df.reset_index(drop=True)
            original_df['profile_id'] = original_df.index

        # Parse LLM responses
        if 'parsed_json' in llm_df.columns:
            parsed_df = pd.json_normalize(llm_df['parsed_json'].dropna())

            if len(parsed_df) > 0:
                # Handle profile_id linkage
                if 'profile_id' in llm_df.columns:
                    parsed_df['profile_id'] = llm_df[llm_df['parsed_json'].notna()]['profile_id'].values
                elif len(parsed_df) == len(llm_df.dropna(subset=['parsed_json'])):
                    parsed_df['profile_id'] = llm_df.dropna(subset=['parsed_json'])['profile_id'].values

                # Rename columns to avoid conflicts
                rename_map = {
                    'Sobivaim kombinatsioon': 'Sobivaim kombinatsioon_parsed',
                    'Väljakutsed': 'Väljakutsed_parsed',
                    'Vajadused.õppimismeetod': 'Vajadused.õppimismeetod_parsed'
                }

                parsed_df = parsed_df.rename(columns=rename_map)

                # Merge
                full_df = pd.merge(original_df, parsed_df, on='profile_id', how='left')
            else:
                logger.warning("No parsed LLM responses found")
                full_df = original_df
        else:
            logger.warning("No parsed_json column in LLM responses")
            full_df = original_df

        logger.info(f"Merged DataFrame shape: {full_df.shape}")
        return full_df

    def _prepare_features(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """
        Prepare features for clustering.

        Args:
            df: Input DataFrame

        Returns:
            Tuple of (encoded DataFrame, feature names list)
        """
        logger.info("Preparing features for clustering...")

        # Select feature columns that exist
        available_features = [col for col in self.feature_columns if col in df.columns]

        if not available_features:
            logger.warning(f"No configured feature columns found. Available: {list(df.columns)}")
            # Fallback to some default columns
            available_features = [col for col in ['tööstaatus', 'eesmärk', 'vanus'] if col in df.columns]

        logger.info(f"Using features: {available_features}")

        # Create copy with selected features
        feature_df = df[available_features].copy()

        # Handle list columns (like Väljakutsed)
        for col in feature_df.columns:
            if feature_df[col].dtype == 'object':
                feature_df[col] = feature_df[col].apply(
                    lambda x: ', '.join(map(str, x)) if isinstance(x, list) else str(x)
                )

        # Drop rows with NaN
        feature_df = feature_df.dropna()

        # One-hot encode categorical variables
        encoded_df = pd.get_dummies(feature_df, columns=available_features)

        logger.info(f"Encoded features shape: {encoded_df.shape}")

        return encoded_df, list(encoded_df.columns)

    def _scale_features(self, df: pd.DataFrame) -> np.ndarray:
        """
        Scale features using StandardScaler.

        Args:
            df: Encoded features DataFrame

        Returns:
            Scaled features array
        """
        scaler = StandardScaler()
        scaled = scaler.fit_transform(df)
        logger.debug(f"Scaled features shape: {scaled.shape}")
        return scaled

    def _find_optimal_k(
        self,
        scaled_features: np.ndarray,
        output_dir: Optional[str]
    ) -> int:
        """
        Find optimal number of clusters using elbow method and silhouette score.

        Args:
            scaled_features: Scaled feature matrix
            output_dir: Directory for saving plots

        Returns:
            Optimal k value
        """
        logger.info(f"Finding optimal k in range {self.k_range}...")

        K = range(self.k_range[0], self.k_range[1] + 1)
        inertia_values = []
        silhouette_scores = []

        for k in K:
            kmeans = KMeans(
                n_clusters=k,
                random_state=self.random_state,
                n_init=self.n_init
            )
            kmeans.fit(scaled_features)

            inertia_values.append(kmeans.inertia_)
            if k > 1:  # Silhouette requires at least 2 clusters
                score = silhouette_score(scaled_features, kmeans.labels_)
                silhouette_scores.append(score)
            else:
                silhouette_scores.append(0)

        # Normalize and combine scores
        optimal_k = self._calculate_optimal_k(
            list(K),
            inertia_values,
            silhouette_scores
        )

        # Plot if requested
        if self.plot_results and output_dir:
            self._plot_cluster_analysis(
                list(K),
                inertia_values,
                silhouette_scores,
                optimal_k,
                output_dir
            )

        logger.info(f"Optimal k determined: {optimal_k}")
        return optimal_k

    def _calculate_optimal_k(
        self,
        k_values: List[int],
        inertia: List[float],
        silhouette: List[float]
    ) -> int:
        """
        Calculate optimal k by combining normalized metrics.

        Args:
            k_values: List of k values tested
            inertia: Inertia scores
            silhouette: Silhouette scores

        Returns:
            Optimal k value
        """
        # Normalize silhouette (higher is better)
        silhouette_scaler = MinMaxScaler()
        scaled_silhouette = silhouette_scaler.fit_transform(
            np.array(silhouette).reshape(-1, 1)
        ).flatten()

        # Normalize and invert inertia (lower is better)
        inertia_scaler = MinMaxScaler()
        scaled_inertia_inverted = 1 - inertia_scaler.fit_transform(
            np.array(inertia).reshape(-1, 1)
        ).flatten()

        # Calculate average score
        average_score = (scaled_silhouette + scaled_inertia_inverted) / 2

        # Find k with highest average score
        optimal_idx = np.argmax(average_score)
        return k_values[optimal_idx]

    def _plot_cluster_analysis(
        self,
        k_values: List[int],
        inertia: List[float],
        silhouette: List[float],
        optimal_k: int,
        output_dir: str
    ) -> None:
        """
        Create visualization of cluster analysis.

        Args:
            k_values: List of k values
            inertia: Inertia scores
            silhouette: Silhouette scores
            optimal_k: Optimal k value
            output_dir: Output directory
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Create side-by-side plots
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

        # Elbow plot
        ax1.plot(k_values, inertia, 'bx-')
        ax1.axvline(x=optimal_k, color='r', linestyle='--', label=f'Optimal k={optimal_k}')
        ax1.set_xlabel('Number of Clusters (k)')
        ax1.set_ylabel('Inertia')
        ax1.set_title('Elbow Method For Optimal k')
        ax1.legend()
        ax1.grid(True)

        # Silhouette plot
        ax2.plot(k_values, silhouette, 'go-')
        ax2.axvline(x=optimal_k, color='r', linestyle='--', label=f'Optimal k={optimal_k}')
        ax2.set_xlabel('Number of Clusters (k)')
        ax2.set_ylabel('Silhouette Score')
        ax2.set_title('Silhouette Score For Optimal k')
        ax2.legend()
        ax2.grid(True)

        plt.suptitle('Cluster Analysis: Inertia vs. Silhouette Score', fontsize=16)

        plot_file = output_path / f'cluster_analysis.{self.plot_format}'
        plt.savefig(plot_file, dpi=150, bbox_inches='tight')
        plt.close()

        logger.info(f"Saved cluster analysis plot to {plot_file}")

    def _perform_clustering(
        self,
        scaled_features: np.ndarray,
        n_clusters: int
    ) -> np.ndarray:
        """
        Perform K-means clustering.

        Args:
            scaled_features: Scaled feature matrix
            n_clusters: Number of clusters

        Returns:
            Cluster labels array
        """
        logger.info(f"Performing K-means clustering with k={n_clusters}...")

        kmeans = KMeans(
            n_clusters=n_clusters,
            random_state=self.random_state,
            n_init=self.n_init
        )
        labels = kmeans.fit_predict(scaled_features)

        return labels

    def _analyze_personas(self, df: pd.DataFrame, output_dir: str) -> None:
        """
        Generate persona analysis report.

        Args:
            df: DataFrame with persona labels
            output_dir: Output directory
        """
        logger.info("Generating persona analysis...")

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("PERSONA ANALYSIS REPORT")
        report_lines.append("=" * 80)
        report_lines.append("")

        n_personas = df['persona_id'].nunique()

        for persona_id in range(n_personas):
            persona_group = df[df['persona_id'] == persona_id]

            report_lines.append(f"\n{'=' * 80}")
            report_lines.append(f"PERSONA {persona_id}")
            report_lines.append(f"{'=' * 80}")
            report_lines.append(f"Size: {len(persona_group)} profiles ({len(persona_group)/len(df)*100:.1f}%)")
            report_lines.append("")

            # Analyze key features
            for col in self.feature_columns:
                if col in persona_group.columns:
                    report_lines.append(f"\n{col}:")
                    counts = persona_group[col].value_counts(normalize=True).head(3)
                    for value, pct in counts.items():
                        report_lines.append(f"  - {value}: {pct:.1%}")

        # Save report
        report_file = output_path / 'persona_analysis.txt'
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))

        logger.info(f"Saved persona analysis to {report_file}")
