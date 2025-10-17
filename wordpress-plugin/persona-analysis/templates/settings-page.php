<div class="wrap">
    <h1>Persona Analysis Settings</h1>

    <form method="post" action="options.php">
        <?php settings_fields('persona_analysis_settings'); ?>
        <?php do_settings_sections('persona_analysis_settings'); ?>

        <table class="form-table">
            <tr valign="top">
                <th scope="row">API Server URL</th>
                <td>
                    <input type="text"
                           name="persona_analysis_api_url"
                           value="<?php echo esc_attr(get_option('persona_analysis_api_url', 'http://localhost:5000/api')); ?>"
                           class="regular-text"
                           placeholder="http://localhost:5000/api">
                    <p class="description">
                        URL of your Python API server (without trailing slash)<br>
                        Example: http://localhost:5000/api or https://api.yourserver.com/api
                    </p>
                </td>
            </tr>

            <tr valign="top">
                <th scope="row">Default Profile Count</th>
                <td>
                    <input type="number"
                           name="persona_analysis_default_profiles"
                           value="<?php echo esc_attr(get_option('persona_analysis_default_profiles', 288)); ?>"
                           min="10"
                           max="1000"
                           step="10">
                    <p class="description">
                        Default number of profiles to generate
                    </p>
                </td>
            </tr>
        </table>

        <?php submit_button(); ?>
    </form>

    <hr>

    <h2>Test API Connection</h2>
    <button type="button" id="test-api-connection" class="button button-secondary">Test Connection</button>
    <div id="api-test-result" style="margin-top: 10px;"></div>

    <hr>

    <h2>Documentation</h2>

    <h3>Setup Instructions</h3>
    <ol>
        <li><strong>Start the API server:</strong>
            <pre>cd /path/to/personas
python api_server.py</pre>
        </li>
        <li><strong>Configure the API URL above</strong> (default: http://localhost:5000/api)</li>
        <li><strong>Add shortcode to any page:</strong>
            <pre>[persona_generator]</pre>
        </li>
    </ol>

    <h3>Available Shortcodes</h3>
    <ul>
        <li><code>[persona_generator]</code> - Simple generator interface</li>
        <li><code>[persona_analysis]</code> - Full analysis interface</li>
        <li><code>[persona_results job_id="xxx"]</code> - Display specific results</li>
    </ul>

    <h3>Server Requirements</h3>
    <ul>
        <li>Python 3.8+</li>
        <li>Flask server running (api_server.py)</li>
        <li>OpenAI or Google API keys configured</li>
        <li>Network access from WordPress to API server</li>
    </ul>
</div>

<script>
jQuery(document).ready(function($) {
    $('#test-api-connection').on('click', function() {
        const button = $(this);
        const resultDiv = $('#api-test-result');

        button.prop('disabled', true).text('Testing...');
        resultDiv.html('<p>Connecting...</p>');

        const apiUrl = $('input[name="persona_analysis_api_url"]').val();

        $.ajax({
            url: apiUrl + '/health',
            method: 'GET',
            timeout: 5000,
            success: function(response) {
                resultDiv.html('<p style="color: green;">✓ Connection successful! API is running.</p><pre>' + JSON.stringify(response, null, 2) + '</pre>');
            },
            error: function(xhr, status, error) {
                resultDiv.html('<p style="color: red;">✗ Connection failed: ' + error + '</p><p>Make sure the API server is running and the URL is correct.</p>');
            },
            complete: function() {
                button.prop('disabled', false).text('Test Connection');
            }
        });
    });
});
</script>
