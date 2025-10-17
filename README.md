# Persona Analysis System

AI-powered system for generating, analyzing, and clustering user personas using LLM analysis and machine learning.

## Features

- **Profile Generation**: Creates balanced user profiles using Latin Hypercube Sampling
- **LLM Analysis**: Analyzes profiles with OpenAI GPT or Google Gemini
- **Persona Clustering**: Identifies distinct personas using K-means clustering
- **Parallel Processing**: Concurrent LLM calls for improved performance
- **Configurable**: YAML-based configuration with environment variable support
- **Checkpointing**: Automatic progress saving and resume capability
- **Visualization**: Automated cluster analysis plots

## Project Structure

```
personas/
├── config/
│   ├── config.yaml          # Main configuration
│   └── .env.example         # API key template
├── src/
│   ├── profile_generator.py # Profile generation module
│   ├── llm_analyzer.py      # LLM analysis module
│   ├── persona_clusterer.py # Clustering module
│   └── utils/               # Utility modules
│       ├── config.py
│       ├── logger.py
│       └── validators.py
├── cli.py                   # Command-line interface
├── requirements.txt
├── setup.py
└── README.md
```

## Installation

### 1. Get the code

**If cloning from GitHub:**
```bash
git clone https://github.com/YOUR_USERNAME/persona-analysis.git
cd persona-analysis
```

**If starting from local files:**
```bash
cd /path/to/personas
# See GIT_WORKFLOW.md to set up version control
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Or install in development mode:

```bash
pip install -e .
```

### 4. Configure API keys

Copy the example environment file and add your API keys:

```bash
cp config/.env.example config/.env
```

Edit `config/.env`:

```env
OPENAI_API_KEY=your_openai_key_here
GOOGLE_API_KEY=your_google_key_here
```

**IMPORTANT**: Never commit `.env` to version control!

## Quick Start

### Run the complete pipeline

```bash
python cli.py pipeline
```

This will:
1. Generate 288 balanced user profiles
2. Analyze them with LLM (3 responses per profile)
3. Cluster them into optimal number of personas
4. Save results to `output/` directory

### Test with limited profiles

```bash
python cli.py pipeline --limit 10
```

Analyzes only the first 10 profiles (useful for testing).

## Usage

### Generate Profiles Only

```bash
python cli.py generate --output data/my_profiles.csv --report
```

Creates profiles using Latin Hypercube Sampling and displays a balance report.

### Analyze Existing Profiles

```bash
python cli.py analyze --input data/profiles.csv --output output/responses.jsonl
```

Analyzes profiles with LLM. Add `--limit N` to process only N profiles.

### Cluster Personas

```bash
python cli.py cluster \
  --profiles data/profiles.csv \
  --responses output/responses.jsonl \
  --output output/personas.csv
```

Clusters profiles into personas. Add `-k 6` to force 6 clusters (otherwise auto-selects).

### Advanced Options

```bash
# Use custom config file
python cli.py --config my_config.yaml pipeline

# Change log level
python cli.py --log-level DEBUG generate

# Skip LLM analysis (test clustering only)
python cli.py pipeline --skip-llm
```

## Configuration

Edit `config/config.yaml` to customize:

### Profile Generation

```yaml
profile_generation:
  n_slices: 72              # Number of balanced slices
  n_intra_slice: 4          # Profiles per slice
  age_min: 18
  age_max: 70
  random_seed: 42
```

### LLM Analysis

```yaml
llm_analysis:
  provider: "openai"        # "openai" or "google"
  model: "gpt-4o"          # or "gemini-2.0-flash-exp"
  temperatures: [0.6, 0.7, 0.9]
  max_retries: 2
  checkpoint_every: 50
```

### Clustering

```yaml
clustering:
  kmeans:
    k_range: [2, 10]        # Test cluster range
    auto_select: true       # Auto-select optimal k
  feature_columns:          # Features for clustering
    - "tööstaatus"
    - "eesmärk"
```

### Performance

```yaml
performance:
  parallel_llm_calls: true  # Enable parallel processing
  max_workers: 5            # Concurrent LLM calls
  use_cache: true
```

## Output Files

After running the pipeline, you'll find:

```
output/
├── profiilid.csv              # Generated profiles
├── profiilid.ndjson           # Profiles in NDJSON format
├── responses_long.jsonl       # LLM responses (checkpoint)
├── personas_clustered.csv     # Final clustered personas
├── cluster_analysis.png       # Elbow & silhouette plots
└── persona_analysis.txt       # Persona characteristics report

logs/
└── persona_analysis.log       # Execution logs
```

## Examples

### Example 1: Quick test run

```bash
# Generate 10 profiles, analyze, and cluster
python cli.py generate --output test_profiles.csv
python cli.py analyze --input test_profiles.csv --limit 10 --output test_responses.jsonl
python cli.py cluster --profiles test_profiles.csv --responses test_responses.jsonl
```

### Example 2: Production run with custom settings

```bash
# Edit config.yaml first, then:
python cli.py pipeline --log-level INFO
```

### Example 3: Resume interrupted analysis

If analysis was interrupted, simply re-run:

```bash
python cli.py analyze --input data/profiles.csv
```

It will resume from the checkpoint file.

### Example 4: Experiment with different cluster counts

```bash
python cli.py cluster --profiles data/profiles.csv \
  --responses output/responses.jsonl -k 4
python cli.py cluster --profiles data/profiles.csv \
  --responses output/responses.jsonl -k 6
python cli.py cluster --profiles data/profiles.csv \
  --responses output/responses.jsonl -k 8
```

Compare the `persona_analysis.txt` reports to choose the best segmentation.

## Development

### Running tests

```bash
pip install -e ".[dev]"
pytest tests/
```

### Code formatting

```bash
black src/ cli.py
flake8 src/ cli.py
```

### Type checking

```bash
mypy src/ cli.py
```

## Troubleshooting

### API Key Errors

```
ConfigError: API key not found
```

**Solution**: Ensure `.env` file exists in `config/` directory with valid API keys.

### Import Errors

```
ModuleNotFoundError: No module named 'openai'
```

**Solution**: Install dependencies with `pip install -r requirements.txt`

### Memory Issues

If you encounter memory errors with large datasets:

1. Process in smaller batches using `--limit`
2. Reduce `max_workers` in config
3. Disable parallel processing: set `parallel_llm_calls: false`

### Rate Limiting

If you hit API rate limits:

1. Reduce `max_workers` in config
2. Add delays between calls (modify `retry_sleep` in config)
3. Process in multiple smaller batches

## Performance Tips

1. **Use parallel processing**: Set `parallel_llm_calls: true` in config
2. **Adjust worker count**: Balance between speed and rate limits
3. **Enable checkpointing**: Automatically enabled, saves progress every 50 profiles
4. **Use appropriate models**:
   - Fast: `gpt-4o-mini`, `gemini-2.0-flash-exp`
   - Quality: `gpt-4o`, `gemini-2.0-pro`

## License

MIT License - see LICENSE file for details

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Citation

If you use this system in your research, please cite:

```bibtex
@software{persona_analysis_2025,
  author = {Your Name},
  title = {Persona Analysis System},
  year = {2025},
  url = {https://github.com/yourusername/persona-analysis}
}
```

## Support

For issues and questions:
- Open an issue on GitHub
- Check existing issues for solutions
- Review the troubleshooting section above

## WordPress Integration

This system can run on your WordPress homepage! See **[WORDPRESS_INTEGRATION.md](WORDPRESS_INTEGRATION.md)** for complete setup guide.

### Quick Setup

1. **Start API server:**
   ```bash
   python api_server.py
   ```

2. **Install WordPress plugin:**
   ```bash
   cp -r wordpress-plugin/persona-analysis/ /path/to/wordpress/wp-content/plugins/
   ```

3. **Activate plugin** in WordPress admin

4. **Add shortcode** to any page:
   ```
   [persona_generator]
   ```

See full documentation: **[WORDPRESS_INTEGRATION.md](WORDPRESS_INTEGRATION.md)**

## Changelog

### Version 1.0.0 (2025-01-XX)

- Initial release
- Profile generation with Latin Hypercube Sampling
- LLM analysis with OpenAI and Google Gemini
- K-means clustering with automatic k selection
- CLI interface with multiple commands
- REST API server for web integration
- WordPress plugin with shortcodes
- Comprehensive logging and error handling
- Checkpointing and resume capability
