<div class="persona-analysis-generator">
    <div class="pa-card">
        <h2>Generate User Personas</h2>
        <p>Create balanced user profiles using advanced Latin Hypercube Sampling</p>

        <form id="pa-generator-form" class="pa-form">
            <div class="pa-form-group">
                <label for="pa-n-profiles">Number of Profiles:</label>
                <input type="number"
                       id="pa-n-profiles"
                       name="n_profiles"
                       value="<?php echo esc_attr($atts['default_count']); ?>"
                       min="10"
                       max="1000"
                       step="10">
                <small>Recommended: 288 (72 slices × 4 profiles each)</small>
            </div>

            <div class="pa-form-group">
                <label>
                    <input type="checkbox" id="pa-run-analysis" name="run_analysis" checked>
                    Run LLM analysis after generation
                </label>
            </div>

            <div class="pa-form-group" id="pa-analysis-options" style="margin-left: 20px;">
                <label for="pa-limit-analysis">Limit analysis to (optional):</label>
                <input type="number"
                       id="pa-limit-analysis"
                       name="limit_analysis"
                       placeholder="Leave empty for all"
                       min="1">
                <small>For testing: analyze only first N profiles</small>
            </div>

            <div class="pa-form-group">
                <label>
                    <input type="checkbox" id="pa-run-clustering" name="run_clustering" checked>
                    Run clustering after analysis
                </label>
            </div>

            <button type="submit" class="pa-btn pa-btn-primary">
                <span class="pa-btn-text">Generate Personas</span>
                <span class="pa-spinner" style="display: none;">⏳</span>
            </button>
        </form>

        <div id="pa-progress" class="pa-progress" style="display: none;">
            <h3>Processing...</h3>
            <div class="pa-progress-bar">
                <div class="pa-progress-fill" style="width: 0%"></div>
            </div>
            <p class="pa-progress-status">Initializing...</p>
        </div>

        <div id="pa-results" class="pa-results" style="display: none;">
            <h3>Results</h3>
            <div class="pa-results-content"></div>
            <div class="pa-results-actions">
                <a href="#" class="pa-btn pa-btn-download" data-type="csv">Download CSV</a>
                <a href="#" class="pa-btn pa-btn-download" data-type="plot">View Plot</a>
                <a href="#" class="pa-btn pa-btn-download" data-type="report">View Report</a>
            </div>
        </div>

        <div id="pa-error" class="pa-error" style="display: none;">
            <h3>Error</h3>
            <p class="pa-error-message"></p>
        </div>
    </div>
</div>

<style>
.persona-analysis-generator {
    max-width: 800px;
    margin: 2rem auto;
}

.pa-card {
    background: #fff;
    border: 1px solid #ddd;
    border-radius: 8px;
    padding: 2rem;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.pa-form-group {
    margin-bottom: 1.5rem;
}

.pa-form-group label {
    display: block;
    margin-bottom: 0.5rem;
    font-weight: 600;
}

.pa-form-group input[type="number"] {
    width: 100%;
    padding: 0.75rem;
    border: 1px solid #ddd;
    border-radius: 4px;
    font-size: 1rem;
}

.pa-form-group small {
    display: block;
    margin-top: 0.25rem;
    color: #666;
    font-size: 0.875rem;
}

.pa-btn {
    display: inline-block;
    padding: 0.75rem 1.5rem;
    border: none;
    border-radius: 4px;
    font-size: 1rem;
    cursor: pointer;
    text-decoration: none;
    transition: all 0.3s;
}

.pa-btn-primary {
    background: #0073aa;
    color: #fff;
}

.pa-btn-primary:hover {
    background: #005a87;
}

.pa-btn-primary:disabled {
    background: #ccc;
    cursor: not-allowed;
}

.pa-progress, .pa-results, .pa-error {
    margin-top: 2rem;
    padding: 1.5rem;
    border-radius: 4px;
}

.pa-progress {
    background: #f0f9ff;
    border: 1px solid #0073aa;
}

.pa-progress-bar {
    width: 100%;
    height: 30px;
    background: #fff;
    border-radius: 15px;
    overflow: hidden;
    margin: 1rem 0;
}

.pa-progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #0073aa, #005a87);
    transition: width 0.5s ease;
}

.pa-results {
    background: #f0fff4;
    border: 1px solid #10b981;
}

.pa-error {
    background: #fff1f2;
    border: 1px solid #ef4444;
}

.pa-results-actions {
    margin-top: 1rem;
}

.pa-results-actions .pa-btn {
    margin-right: 0.5rem;
    margin-bottom: 0.5rem;
    background: #10b981;
    color: #fff;
}

.pa-results-actions .pa-btn:hover {
    background: #059669;
}
</style>

<script>
jQuery(document).ready(function($) {
    const form = $('#pa-generator-form');
    const progressDiv = $('#pa-progress');
    const resultsDiv = $('#pa-results');
    const errorDiv = $('#pa-error');

    // Toggle analysis options
    $('#pa-run-analysis').change(function() {
        $('#pa-analysis-options').toggle(this.checked);
        $('#pa-run-clustering').prop('disabled', !this.checked);
    });

    form.on('submit', function(e) {
        e.preventDefault();

        const runAnalysis = $('#pa-run-analysis').is(':checked');
        const runClustering = $('#pa-run-clustering').is(':checked');

        // Hide previous results
        resultsDiv.hide();
        errorDiv.hide();

        // Show progress
        progressDiv.show();
        $('.pa-progress-fill').css('width', '0%');
        $('.pa-progress-status').text('Starting...');

        // Disable form
        form.find('button').prop('disabled', true);
        $('.pa-spinner').show();
        $('.pa-btn-text').hide();

        // Determine action
        let action = 'persona_generate';
        let data = {
            action: action,
            nonce: personaAnalysis.nonce,
            n_profiles: $('#pa-n-profiles').val()
        };

        if (runAnalysis && runClustering) {
            action = 'persona_pipeline';
            data.action = action;
            if ($('#pa-limit-analysis').val()) {
                data.limit_analysis = $('#pa-limit-analysis').val();
            }
        }

        // Make request
        $.post(personaAnalysis.ajaxurl, data, function(response) {
            if (response.error) {
                showError(response.error);
                return;
            }

            if (response.job_id) {
                // Poll for status
                pollJobStatus(response.job_id);
            }
        }).fail(function() {
            showError('Failed to connect to server');
            form.find('button').prop('disabled', false);
            $('.pa-spinner').hide();
            $('.pa-btn-text').show();
        });
    });

    function pollJobStatus(jobId) {
        const interval = setInterval(function() {
            $.post(personaAnalysis.ajaxurl, {
                action: 'persona_check_job',
                nonce: personaAnalysis.nonce,
                job_id: jobId
            }, function(response) {
                if (response.status === 'completed') {
                    clearInterval(interval);
                    showResults(response);
                } else if (response.status === 'failed') {
                    clearInterval(interval);
                    showError(response.error || 'Job failed');
                } else {
                    // Update progress
                    const progress = response.progress || 0;
                    $('.pa-progress-fill').css('width', progress + '%');
                    $('.pa-progress-status').text('Processing... ' + progress + '%');
                }
            });
        }, 2000); // Poll every 2 seconds
    }

    function showResults(response) {
        progressDiv.hide();

        const result = response.result;
        let html = '<ul>';

        if (result.profiles_count) {
            html += '<li><strong>Profiles generated:</strong> ' + result.profiles_count + '</li>';
        }

        if (result.optimal_k) {
            html += '<li><strong>Personas identified:</strong> ' + result.optimal_k + '</li>';
        }

        html += '</ul>';

        $('.pa-results-content').html(html);

        // Set download URLs
        if (result.download_url) {
            $('.pa-btn-download[data-type="csv"]').attr('href', personaAnalysis.apiUrl.replace('/api', '') + result.download_url);
        }
        if (result.plot_url) {
            $('.pa-btn-download[data-type="plot"]').attr('href', personaAnalysis.apiUrl.replace('/api', '') + result.plot_url);
        }
        if (result.report_url) {
            $('.pa-btn-download[data-type="report"]').attr('href', personaAnalysis.apiUrl.replace('/api', '') + result.report_url);
        }

        resultsDiv.show();

        // Re-enable form
        form.find('button').prop('disabled', false);
        $('.pa-spinner').hide();
        $('.pa-btn-text').show();
    }

    function showError(message) {
        progressDiv.hide();
        $('.pa-error-message').text(message);
        errorDiv.show();

        form.find('button').prop('disabled', false);
        $('.pa-spinner').hide();
        $('.pa-btn-text').show();
    }
});
</script>
