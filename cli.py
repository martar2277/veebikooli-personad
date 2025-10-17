#!/usr/bin/env python3
"""Command-line interface for persona analysis system."""

import argparse
import sys
from pathlib import Path

import pandas as pd

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.profile_generator import ProfileGenerator
from src.llm_analyzer import LLMAnalyzer
from src.persona_clusterer import PersonaClusterer
from src.utils.config import load_config, validate_config, get_output_path, ConfigError
from src.utils.logger import setup_from_config, get_logger
from src.utils.validators import validate_csv_file, ValidationError


def cmd_generate(args, config):
    """Generate profiles command."""
    logger = get_logger()
    logger.info("=" * 80)
    logger.info("STEP 1: PROFILE GENERATION")
    logger.info("=" * 80)

    # Initialize generator
    generator = ProfileGenerator(config)

    # Generate profiles
    df = generator.generate()

    # Determine output paths
    if args.output:
        csv_path = args.output
        ndjson_path = args.output.replace('.csv', '.ndjson')
    else:
        csv_path = get_output_path(config, config['output']['profiles_csv'])
        ndjson_path = get_output_path(config, config['output']['profiles_ndjson'])

    # Save profiles
    generator.save_profiles(df, str(csv_path), str(ndjson_path))

    # Generate and display report
    if args.report:
        report = generator.generate_balance_report(df)
        print("\n" + "=" * 80)
        print("BALANCE REPORT")
        print("=" * 80)
        print(report.to_string(index=False))

    logger.info(f"\nProfiles saved to: {csv_path}")
    logger.info("Profile generation complete!")


def cmd_analyze(args, config):
    """Analyze profiles with LLM command."""
    logger = get_logger()
    logger.info("=" * 80)
    logger.info("STEP 2: LLM ANALYSIS")
    logger.info("=" * 80)

    # Load profiles
    try:
        df = validate_csv_file(args.input)
        logger.info(f"Loaded {len(df)} profiles from {args.input}")
    except ValidationError as e:
        logger.error(f"Error loading profiles: {e}")
        sys.exit(1)

    # Initialize analyzer
    analyzer = LLMAnalyzer(config)

    # Determine output path
    if args.output:
        output_path = args.output
    else:
        output_path = get_output_path(config, config['output']['llm_responses'])

    # Analyze profiles
    responses_df = analyzer.analyze_profiles(
        df,
        checkpoint_path=str(output_path),
        limit=args.limit
    )

    # Save final results
    responses_df.to_csv(str(output_path).replace('.jsonl', '.csv'), index=False)

    logger.info(f"\nAnalysis results saved to: {output_path}")
    logger.info("LLM analysis complete!")


def cmd_cluster(args, config):
    """Cluster personas command."""
    logger = get_logger()
    logger.info("=" * 80)
    logger.info("STEP 3: PERSONA CLUSTERING")
    logger.info("=" * 80)

    # Load original profiles
    try:
        profiles_df = validate_csv_file(args.profiles)
        logger.info(f"Loaded {len(profiles_df)} profiles from {args.profiles}")
    except ValidationError as e:
        logger.error(f"Error loading profiles: {e}")
        sys.exit(1)

    # Load LLM responses
    try:
        if args.responses.endswith('.jsonl'):
            responses_df = pd.read_json(args.responses, lines=True)
        else:
            responses_df = pd.read_csv(args.responses)
        logger.info(f"Loaded {len(responses_df)} responses from {args.responses}")
    except Exception as e:
        logger.error(f"Error loading LLM responses: {e}")
        sys.exit(1)

    # Initialize clusterer
    clusterer = PersonaClusterer(config)

    # Determine output directory
    if args.output_dir:
        output_dir = args.output_dir
    else:
        output_dir = get_output_path(config, '').parent

    # Perform clustering
    clustered_df, optimal_k = clusterer.cluster(
        profiles_df,
        responses_df,
        n_clusters=args.n_clusters,
        output_dir=str(output_dir)
    )

    # Save results
    if args.output:
        output_path = args.output
    else:
        output_path = get_output_path(config, config['output']['clustered_personas'])

    clustered_df.to_csv(output_path, index=False)

    logger.info(f"\nClustered personas saved to: {output_path}")
    logger.info(f"Identified {optimal_k} distinct personas")
    logger.info("Persona clustering complete!")


def cmd_pipeline(args, config):
    """Run complete pipeline command."""
    logger = get_logger()
    logger.info("=" * 80)
    logger.info("FULL PIPELINE EXECUTION")
    logger.info("=" * 80)

    # Step 1: Generate profiles
    logger.info("\nSTEP 1/3: Generating profiles...")
    generator = ProfileGenerator(config)
    profiles_df = generator.generate()

    profiles_csv = get_output_path(config, config['output']['profiles_csv'])
    profiles_ndjson = get_output_path(config, config['output']['profiles_ndjson'])
    generator.save_profiles(profiles_df, str(profiles_csv), str(profiles_ndjson))

    # Step 2: Analyze with LLM
    if not args.skip_llm:
        logger.info("\nSTEP 2/3: Analyzing profiles with LLM...")
        analyzer = LLMAnalyzer(config)
        responses_path = get_output_path(config, config['output']['llm_responses'])

        responses_df = analyzer.analyze_profiles(
            profiles_df,
            checkpoint_path=str(responses_path),
            limit=args.limit
        )
    else:
        logger.info("\nSTEP 2/3: Skipping LLM analysis (--skip-llm)")
        responses_df = profiles_df  # Use profiles as placeholder

    # Step 3: Cluster personas
    logger.info("\nSTEP 3/3: Clustering personas...")
    clusterer = PersonaClusterer(config)
    output_dir = get_output_path(config, '').parent

    clustered_df, optimal_k = clusterer.cluster(
        profiles_df,
        responses_df,
        n_clusters=args.n_clusters,
        output_dir=str(output_dir)
    )

    final_output = get_output_path(config, config['output']['clustered_personas'])
    clustered_df.to_csv(final_output, index=False)

    logger.info("\n" + "=" * 80)
    logger.info("PIPELINE COMPLETE!")
    logger.info("=" * 80)
    logger.info(f"Final results: {final_output}")
    logger.info(f"Personas identified: {optimal_k}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Persona Analysis System - Generate, analyze, and cluster user personas',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run full pipeline
  python cli.py pipeline

  # Generate profiles only
  python cli.py generate --output data/profiles.csv --report

  # Analyze existing profiles
  python cli.py analyze --input data/profiles.csv --limit 10

  # Cluster personas
  python cli.py cluster --profiles data/profiles.csv --responses output/responses_long.jsonl

  # Use custom config
  python cli.py --config my_config.yaml pipeline
        """
    )

    parser.add_argument(
        '--config',
        type=str,
        help='Path to configuration file (default: config/config.yaml)'
    )

    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Override logging level from config'
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Generate command
    gen_parser = subparsers.add_parser('generate', help='Generate user profiles')
    gen_parser.add_argument('-o', '--output', type=str, help='Output CSV file path')
    gen_parser.add_argument('--report', action='store_true', help='Display balance report')

    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze profiles with LLM')
    analyze_parser.add_argument('-i', '--input', type=str, required=True, help='Input profiles CSV')
    analyze_parser.add_argument('-o', '--output', type=str, help='Output JSONL file path')
    analyze_parser.add_argument('--limit', type=int, help='Limit number of profiles to analyze')

    # Cluster command
    cluster_parser = subparsers.add_parser('cluster', help='Cluster profiles into personas')
    cluster_parser.add_argument('--profiles', type=str, required=True, help='Original profiles CSV')
    cluster_parser.add_argument('--responses', type=str, required=True, help='LLM responses file')
    cluster_parser.add_argument('-o', '--output', type=str, help='Output CSV file path')
    cluster_parser.add_argument('--output-dir', type=str, help='Output directory for plots')
    cluster_parser.add_argument('-k', '--n-clusters', type=int, help='Number of clusters (auto if not specified)')

    # Pipeline command
    pipeline_parser = subparsers.add_parser('pipeline', help='Run complete pipeline')
    pipeline_parser.add_argument('--limit', type=int, help='Limit LLM analysis to N profiles')
    pipeline_parser.add_argument('--skip-llm', action='store_true', help='Skip LLM analysis step')
    pipeline_parser.add_argument('-k', '--n-clusters', type=int, help='Number of clusters')

    args = parser.parse_args()

    # Show help if no command
    if not args.command:
        parser.print_help()
        sys.exit(0)

    try:
        # Load configuration
        config = load_config(args.config)
        validate_config(config)

        # Override log level if specified
        if args.log_level:
            config['logging']['level'] = args.log_level

        # Setup logging
        logger = setup_from_config(config)
        logger.info(f"Persona Analysis System v1.0.0")
        logger.info(f"Command: {args.command}")

        # Execute command
        if args.command == 'generate':
            cmd_generate(args, config)
        elif args.command == 'analyze':
            cmd_analyze(args, config)
        elif args.command == 'cluster':
            cmd_cluster(args, config)
        elif args.command == 'pipeline':
            cmd_pipeline(args, config)

    except ConfigError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(1)
    except ValidationError as e:
        print(f"Validation error: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nOperation cancelled by user", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
