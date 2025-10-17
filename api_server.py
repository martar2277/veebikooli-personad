#!/usr/bin/env python3
"""
REST API Server for Persona Analysis System
Provides HTTP endpoints for WordPress integration
"""

import os
import sys
import json
import uuid
from pathlib import Path
from datetime import datetime
from typing import Optional

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import pandas as pd

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.profile_generator import ProfileGenerator
from src.llm_analyzer import LLMAnalyzer
from src.persona_clusterer import PersonaClusterer
from src.utils.config import load_config, get_output_path
from src.utils.logger import setup_from_config, get_logger

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for WordPress

# Load configuration
try:
    config = load_config()
    logger = setup_from_config(config)
    logger.info("API Server initialized")
except Exception as e:
    print(f"Error loading config: {e}")
    sys.exit(1)

# Job storage (in production, use Redis or database)
jobs = {}
results_dir = Path("api_results")
results_dir.mkdir(exist_ok=True)


class Job:
    """Represents an analysis job."""

    def __init__(self, job_id: str, job_type: str):
        self.job_id = job_id
        self.job_type = job_type
        self.status = "pending"
        self.progress = 0
        self.result = None
        self.error = None
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()


# ========================================
# API Endpoints
# ========================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'ok',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration (sanitized)."""
    safe_config = {
        'profile_generation': config['profile_generation'],
        'clustering': config['clustering'],
        'llm_analysis': {
            'provider': config['llm_analysis']['provider'],
            'model': config['llm_analysis']['model'],
            'temperatures': config['llm_analysis']['temperatures']
        }
    }
    return jsonify(safe_config)


@app.route('/api/generate', methods=['POST'])
def generate_profiles():
    """
    Generate profiles.

    Body params:
    - n_profiles (optional): Number of profiles to generate
    """
    try:
        job_id = str(uuid.uuid4())
        job = Job(job_id, 'generate')
        jobs[job_id] = job

        logger.info(f"[{job_id}] Starting profile generation")

        # Override config if specified
        data = request.get_json() or {}
        if 'n_profiles' in data:
            # Calculate slices needed
            n_intra = config['profile_generation']['n_intra_slice']
            n_slices = data['n_profiles'] // n_intra
            config['profile_generation']['n_slices'] = n_slices

        # Generate profiles
        generator = ProfileGenerator(config)
        df = generator.generate()

        # Save to job-specific file
        job_file = results_dir / f"{job_id}_profiles.csv"
        df.to_csv(job_file, index=False)

        # Update job
        job.status = "completed"
        job.progress = 100
        job.result = {
            'profiles_count': len(df),
            'file_path': str(job_file),
            'download_url': f"/api/download/{job_id}_profiles.csv"
        }
        job.updated_at = datetime.now().isoformat()

        logger.info(f"[{job_id}] Generated {len(df)} profiles")

        return jsonify({
            'job_id': job_id,
            'status': job.status,
            'result': job.result
        })

    except Exception as e:
        logger.error(f"Error generating profiles: {e}")
        if 'job' in locals():
            job.status = "failed"
            job.error = str(e)
        return jsonify({'error': str(e)}), 500


@app.route('/api/analyze', methods=['POST'])
def analyze_profiles():
    """
    Analyze profiles with LLM.

    Body params:
    - file: CSV file with profiles (multipart/form-data)
    OR
    - job_id: Job ID from previous generation
    - limit (optional): Limit number of profiles
    """
    try:
        job_id = str(uuid.uuid4())
        job = Job(job_id, 'analyze')
        jobs[job_id] = job

        # Get profiles
        if 'file' in request.files:
            file = request.files['file']
            profiles_path = results_dir / f"{job_id}_input_profiles.csv"
            file.save(profiles_path)
        elif request.is_json and 'job_id' in request.get_json():
            source_job_id = request.get_json()['job_id']
            profiles_path = results_dir / f"{source_job_id}_profiles.csv"
        else:
            return jsonify({'error': 'No profiles provided'}), 400

        if not profiles_path.exists():
            return jsonify({'error': 'Profiles file not found'}), 404

        logger.info(f"[{job_id}] Starting LLM analysis")

        # Load profiles
        df = pd.read_csv(profiles_path)

        # Get limit if specified
        data = request.get_json() or {}
        limit = data.get('limit')

        # Analyze
        analyzer = LLMAnalyzer(config)
        responses_path = results_dir / f"{job_id}_responses.jsonl"

        responses_df = analyzer.analyze_profiles(
            df,
            checkpoint_path=str(responses_path),
            limit=limit
        )

        # Save results
        responses_csv = results_dir / f"{job_id}_responses.csv"
        responses_df.to_csv(responses_csv, index=False)

        # Update job
        job.status = "completed"
        job.progress = 100
        job.result = {
            'responses_count': len(responses_df),
            'file_path': str(responses_csv),
            'download_url': f"/api/download/{job_id}_responses.csv"
        }
        job.updated_at = datetime.now().isoformat()

        logger.info(f"[{job_id}] Analyzed {len(responses_df)} profiles")

        return jsonify({
            'job_id': job_id,
            'status': job.status,
            'result': job.result
        })

    except Exception as e:
        logger.error(f"Error analyzing profiles: {e}")
        if 'job' in locals():
            job.status = "failed"
            job.error = str(e)
        return jsonify({'error': str(e)}), 500


@app.route('/api/cluster', methods=['POST'])
def cluster_personas():
    """
    Cluster profiles into personas.

    Body params:
    - profiles_job_id: Job ID with profiles
    - responses_job_id: Job ID with LLM responses
    - n_clusters (optional): Number of clusters
    """
    try:
        job_id = str(uuid.uuid4())
        job = Job(job_id, 'cluster')
        jobs[job_id] = job

        data = request.get_json()

        # Get file paths
        profiles_path = results_dir / f"{data['profiles_job_id']}_profiles.csv"
        responses_path = results_dir / f"{data['responses_job_id']}_responses.csv"

        if not profiles_path.exists() or not responses_path.exists():
            return jsonify({'error': 'Input files not found'}), 404

        logger.info(f"[{job_id}] Starting clustering")

        # Load data
        profiles_df = pd.read_csv(profiles_path)
        responses_df = pd.read_csv(responses_path)

        # Cluster
        clusterer = PersonaClusterer(config)
        output_dir = results_dir / f"{job_id}_cluster_output"
        output_dir.mkdir(exist_ok=True)

        clustered_df, optimal_k = clusterer.cluster(
            profiles_df,
            responses_df,
            n_clusters=data.get('n_clusters'),
            output_dir=str(output_dir)
        )

        # Save results
        output_file = results_dir / f"{job_id}_personas.csv"
        clustered_df.to_csv(output_file, index=False)

        # Update job
        job.status = "completed"
        job.progress = 100
        job.result = {
            'optimal_k': optimal_k,
            'personas_count': optimal_k,
            'profiles_count': len(clustered_df),
            'file_path': str(output_file),
            'download_url': f"/api/download/{job_id}_personas.csv",
            'plot_url': f"/api/download/{job_id}_cluster_output/cluster_analysis.png",
            'report_url': f"/api/download/{job_id}_cluster_output/persona_analysis.txt"
        }
        job.updated_at = datetime.now().isoformat()

        logger.info(f"[{job_id}] Clustered into {optimal_k} personas")

        return jsonify({
            'job_id': job_id,
            'status': job.status,
            'result': job.result
        })

    except Exception as e:
        logger.error(f"Error clustering: {e}")
        if 'job' in locals():
            job.status = "failed"
            job.error = str(e)
        return jsonify({'error': str(e)}), 500


@app.route('/api/pipeline', methods=['POST'])
def run_pipeline():
    """
    Run complete pipeline.

    Body params:
    - n_profiles (optional): Number of profiles to generate
    - limit_analysis (optional): Limit LLM analysis
    - n_clusters (optional): Number of clusters
    """
    try:
        job_id = str(uuid.uuid4())
        job = Job(job_id, 'pipeline')
        jobs[job_id] = job

        data = request.get_json() or {}

        logger.info(f"[{job_id}] Starting full pipeline")

        # Step 1: Generate
        job.status = "running"
        job.progress = 10

        generator = ProfileGenerator(config)
        profiles_df = generator.generate()
        profiles_path = results_dir / f"{job_id}_profiles.csv"
        profiles_df.to_csv(profiles_path, index=False)

        # Step 2: Analyze
        job.progress = 30

        analyzer = LLMAnalyzer(config)
        responses_path = results_dir / f"{job_id}_responses.jsonl"

        responses_df = analyzer.analyze_profiles(
            profiles_df,
            checkpoint_path=str(responses_path),
            limit=data.get('limit_analysis')
        )

        responses_csv = results_dir / f"{job_id}_responses.csv"
        responses_df.to_csv(responses_csv, index=False)

        # Step 3: Cluster
        job.progress = 80

        clusterer = PersonaClusterer(config)
        output_dir = results_dir / f"{job_id}_cluster_output"
        output_dir.mkdir(exist_ok=True)

        clustered_df, optimal_k = clusterer.cluster(
            profiles_df,
            responses_df,
            n_clusters=data.get('n_clusters'),
            output_dir=str(output_dir)
        )

        output_file = results_dir / f"{job_id}_personas.csv"
        clustered_df.to_csv(output_file, index=False)

        # Complete
        job.status = "completed"
        job.progress = 100
        job.result = {
            'profiles_count': len(profiles_df),
            'optimal_k': optimal_k,
            'download_url': f"/api/download/{job_id}_personas.csv",
            'plot_url': f"/api/download/{job_id}_cluster_output/cluster_analysis.png",
            'report_url': f"/api/download/{job_id}_cluster_output/persona_analysis.txt"
        }
        job.updated_at = datetime.now().isoformat()

        logger.info(f"[{job_id}] Pipeline complete: {optimal_k} personas")

        return jsonify({
            'job_id': job_id,
            'status': job.status,
            'result': job.result
        })

    except Exception as e:
        logger.error(f"Error in pipeline: {e}")
        if 'job' in locals():
            job.status = "failed"
            job.error = str(e)
        return jsonify({'error': str(e)}), 500


@app.route('/api/jobs/<job_id>', methods=['GET'])
def get_job_status(job_id):
    """Get job status."""
    if job_id not in jobs:
        return jsonify({'error': 'Job not found'}), 404

    job = jobs[job_id]
    return jsonify({
        'job_id': job.job_id,
        'type': job.job_type,
        'status': job.status,
        'progress': job.progress,
        'result': job.result,
        'error': job.error,
        'created_at': job.created_at,
        'updated_at': job.updated_at
    })


@app.route('/api/download/<path:filename>', methods=['GET'])
def download_file(filename):
    """Download result file."""
    file_path = results_dir / filename

    if not file_path.exists():
        return jsonify({'error': 'File not found'}), 404

    return send_file(file_path, as_attachment=True)


@app.route('/api/jobs', methods=['GET'])
def list_jobs():
    """List all jobs."""
    return jsonify({
        'jobs': [
            {
                'job_id': job.job_id,
                'type': job.job_type,
                'status': job.status,
                'created_at': job.created_at
            }
            for job in jobs.values()
        ]
    })


if __name__ == '__main__':
    port = int(os.getenv('API_PORT', 5000))
    debug = os.getenv('API_DEBUG', 'false').lower() == 'true'

    logger.info(f"Starting API server on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)
