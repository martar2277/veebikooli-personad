<?php
/**
 * Plugin Name: Persona Analysis System
 * Plugin URI: https://your-domain.com/persona-analysis
 * Description: AI-powered persona generation, analysis, and clustering system integrated with WordPress
 * Version: 1.0.0
 * Author: Your Name
 * Author URI: https://your-domain.com
 * License: GPL v2 or later
 * License URI: https://www.gnu.org/licenses/gpl-2.0.html
 * Text Domain: persona-analysis
 */

// Exit if accessed directly
if (!defined('ABSPATH')) {
    exit;
}

// Define plugin constants
define('PERSONA_ANALYSIS_VERSION', '1.0.0');
define('PERSONA_ANALYSIS_PLUGIN_DIR', plugin_dir_path(__FILE__));
define('PERSONA_ANALYSIS_PLUGIN_URL', plugin_dir_url(__FILE__));

class PersonaAnalysisPlugin {

    private $api_url;

    public function __construct() {
        // Load settings
        $this->api_url = get_option('persona_analysis_api_url', 'http://localhost:5000/api');

        // Initialize hooks
        add_action('admin_menu', array($this, 'add_admin_menu'));
        add_action('admin_init', array($this, 'register_settings'));
        add_action('wp_enqueue_scripts', array($this, 'enqueue_frontend_assets'));
        add_action('admin_enqueue_scripts', array($this, 'enqueue_admin_assets'));

        // Register shortcodes
        add_shortcode('persona_analysis', array($this, 'persona_analysis_shortcode'));
        add_shortcode('persona_generator', array($this, 'persona_generator_shortcode'));
        add_shortcode('persona_results', array($this, 'persona_results_shortcode'));

        // Register AJAX handlers
        add_action('wp_ajax_persona_generate', array($this, 'ajax_generate'));
        add_action('wp_ajax_persona_analyze', array($this, 'ajax_analyze'));
        add_action('wp_ajax_persona_cluster', array($this, 'ajax_cluster'));
        add_action('wp_ajax_persona_pipeline', array($this, 'ajax_pipeline'));
        add_action('wp_ajax_persona_check_job', array($this, 'ajax_check_job'));

        // Allow public access (remove nopriv if you want logged-in only)
        add_action('wp_ajax_nopriv_persona_generate', array($this, 'ajax_generate'));
        add_action('wp_ajax_nopriv_persona_check_job', array($this, 'ajax_check_job'));
    }

    /**
     * Add admin menu
     */
    public function add_admin_menu() {
        add_menu_page(
            'Persona Analysis',
            'Persona Analysis',
            'manage_options',
            'persona-analysis',
            array($this, 'admin_page'),
            'dashicons-groups',
            30
        );

        add_submenu_page(
            'persona-analysis',
            'Settings',
            'Settings',
            'manage_options',
            'persona-analysis-settings',
            array($this, 'settings_page')
        );
    }

    /**
     * Register plugin settings
     */
    public function register_settings() {
        register_setting('persona_analysis_settings', 'persona_analysis_api_url');
        register_setting('persona_analysis_settings', 'persona_analysis_default_profiles');
    }

    /**
     * Enqueue frontend assets
     */
    public function enqueue_frontend_assets() {
        wp_enqueue_style(
            'persona-analysis-css',
            PERSONA_ANALYSIS_PLUGIN_URL . 'assets/css/frontend.css',
            array(),
            PERSONA_ANALYSIS_VERSION
        );

        wp_enqueue_script(
            'persona-analysis-js',
            PERSONA_ANALYSIS_PLUGIN_URL . 'assets/js/frontend.js',
            array('jquery'),
            PERSONA_ANALYSIS_VERSION,
            true
        );

        wp_localize_script('persona-analysis-js', 'personaAnalysis', array(
            'ajaxurl' => admin_url('admin-ajax.php'),
            'nonce' => wp_create_nonce('persona_analysis_nonce'),
            'apiUrl' => $this->api_url
        ));
    }

    /**
     * Enqueue admin assets
     */
    public function enqueue_admin_assets($hook) {
        if (strpos($hook, 'persona-analysis') === false) {
            return;
        }

        wp_enqueue_style(
            'persona-analysis-admin-css',
            PERSONA_ANALYSIS_PLUGIN_URL . 'assets/css/admin.css',
            array(),
            PERSONA_ANALYSIS_VERSION
        );

        wp_enqueue_script(
            'persona-analysis-admin-js',
            PERSONA_ANALYSIS_PLUGIN_URL . 'assets/js/admin.js',
            array('jquery'),
            PERSONA_ANALYSIS_VERSION,
            true
        );

        wp_localize_script('persona-analysis-admin-js', 'personaAnalysis', array(
            'ajaxurl' => admin_url('admin-ajax.php'),
            'nonce' => wp_create_nonce('persona_analysis_nonce'),
            'apiUrl' => $this->api_url
        ));
    }

    /**
     * Main admin page
     */
    public function admin_page() {
        include PERSONA_ANALYSIS_PLUGIN_DIR . 'templates/admin-page.php';
    }

    /**
     * Settings page
     */
    public function settings_page() {
        include PERSONA_ANALYSIS_PLUGIN_DIR . 'templates/settings-page.php';
    }

    /**
     * Shortcode: [persona_analysis]
     * Full interface with all features
     */
    public function persona_analysis_shortcode($atts) {
        $atts = shortcode_atts(array(
            'mode' => 'full', // full, generate, analyze, cluster
        ), $atts);

        ob_start();
        include PERSONA_ANALYSIS_PLUGIN_DIR . 'templates/shortcode-full.php';
        return ob_get_clean();
    }

    /**
     * Shortcode: [persona_generator]
     * Simple generator form
     */
    public function persona_generator_shortcode($atts) {
        $atts = shortcode_atts(array(
            'default_count' => 288,
        ), $atts);

        ob_start();
        include PERSONA_ANALYSIS_PLUGIN_DIR . 'templates/shortcode-generator.php';
        return ob_get_clean();
    }

    /**
     * Shortcode: [persona_results job_id="xxx"]
     * Display results from a specific job
     */
    public function persona_results_shortcode($atts) {
        $atts = shortcode_atts(array(
            'job_id' => '',
        ), $atts);

        if (empty($atts['job_id'])) {
            return '<p>Error: job_id required</p>';
        }

        ob_start();
        include PERSONA_ANALYSIS_PLUGIN_DIR . 'templates/shortcode-results.php';
        return ob_get_clean();
    }

    /**
     * AJAX: Generate profiles
     */
    public function ajax_generate() {
        check_ajax_referer('persona_analysis_nonce', 'nonce');

        $n_profiles = isset($_POST['n_profiles']) ? intval($_POST['n_profiles']) : 288;

        $response = $this->api_request('generate', 'POST', array(
            'n_profiles' => $n_profiles
        ));

        wp_send_json($response);
    }

    /**
     * AJAX: Run full pipeline
     */
    public function ajax_pipeline() {
        check_ajax_referer('persona_analysis_nonce', 'nonce');

        $params = array();

        if (isset($_POST['limit_analysis'])) {
            $params['limit_analysis'] = intval($_POST['limit_analysis']);
        }

        if (isset($_POST['n_clusters'])) {
            $params['n_clusters'] = intval($_POST['n_clusters']);
        }

        $response = $this->api_request('pipeline', 'POST', $params);

        wp_send_json($response);
    }

    /**
     * AJAX: Check job status
     */
    public function ajax_check_job() {
        check_ajax_referer('persona_analysis_nonce', 'nonce');

        $job_id = isset($_POST['job_id']) ? sanitize_text_field($_POST['job_id']) : '';

        if (empty($job_id)) {
            wp_send_json_error(array('message' => 'Job ID required'));
        }

        $response = $this->api_request("jobs/{$job_id}", 'GET');

        wp_send_json($response);
    }

    /**
     * Make API request
     */
    private function api_request($endpoint, $method = 'GET', $data = null) {
        $url = rtrim($this->api_url, '/') . '/' . ltrim($endpoint, '/');

        $args = array(
            'method' => $method,
            'timeout' => 120,
            'headers' => array(
                'Content-Type' => 'application/json',
            ),
        );

        if ($data && $method !== 'GET') {
            $args['body'] = json_encode($data);
        }

        $response = wp_remote_request($url, $args);

        if (is_wp_error($response)) {
            return array(
                'success' => false,
                'error' => $response->get_error_message()
            );
        }

        $body = wp_remote_retrieve_body($response);
        $decoded = json_decode($body, true);

        return $decoded !== null ? $decoded : array('success' => false, 'error' => 'Invalid response');
    }
}

// Initialize plugin
new PersonaAnalysisPlugin();
