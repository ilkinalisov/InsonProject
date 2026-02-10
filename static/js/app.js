/**
 * inson - AI Text Humanizer - Frontend JavaScript
 */

document.addEventListener('DOMContentLoaded', function() {
    // DOM Elements
    const inputText = document.getElementById('inputText');
    const outputText = document.getElementById('outputText');
    const humanizeBtn = document.getElementById('humanizeBtn');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const loadSampleBtn = document.getElementById('loadSampleBtn');
    const clearInputBtn = document.getElementById('clearInputBtn');
    const copyOutputBtn = document.getElementById('copyOutputBtn');
    const themeToggle = document.getElementById('themeToggle');
    const sideBySideBtn = document.getElementById('sideBySideBtn');
    const toggleViewBtn = document.getElementById('toggleViewBtn');
    const editorsContainer = document.getElementById('editorsContainer');
    const changesPanel = document.getElementById('changesPanel');
    const changesList = document.getElementById('changesList');
    const changesCount = document.getElementById('changesCount');
    const toast = document.getElementById('toast');
    const toastMessage = document.getElementById('toastMessage');

    // Stats elements
    const inputStats = document.getElementById('inputStats');
    const outputStats = document.getElementById('outputStats');
    const inputScoreValue = document.getElementById('inputScoreValue');
    const outputScoreValue = document.getElementById('outputScoreValue');
    const scoreBefore = document.getElementById('scoreBefore');
    const scoreAfter = document.getElementById('scoreAfter');
    const scoreReduction = document.getElementById('scoreReduction');

    // State
    let isToggleView = false;
    let showingOriginal = false;

    // Initialize theme
    initTheme();

    // Event Listeners
    inputText.addEventListener('input', handleInputChange);
    humanizeBtn.addEventListener('click', humanizeText);
    analyzeBtn.addEventListener('click', analyzeText);
    loadSampleBtn.addEventListener('click', loadSample);
    clearInputBtn.addEventListener('click', clearInput);
    copyOutputBtn.addEventListener('click', copyOutput);
    themeToggle.addEventListener('click', toggleTheme);
    sideBySideBtn.addEventListener('click', () => setViewMode('sideBySide'));
    toggleViewBtn.addEventListener('click', () => setViewMode('toggle'));

    /**
     * Initialize theme from localStorage or system preference
     */
    function initTheme() {
        const savedTheme = localStorage.getItem('theme');
        if (savedTheme) {
            document.documentElement.setAttribute('data-theme', savedTheme);
        } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
            document.documentElement.setAttribute('data-theme', 'dark');
        }
    }

    /**
     * Toggle between light and dark themes
     */
    function toggleTheme() {
        const currentTheme = document.documentElement.getAttribute('data-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);
    }

    /**
     * Handle input text changes
     */
    function handleInputChange() {
        const text = inputText.value;
        updateStats(inputStats, text);

        // Enable/disable buttons based on input
        const hasText = text.trim().length > 0;
        humanizeBtn.disabled = !hasText;
        analyzeBtn.disabled = !hasText;

        // Clear input score when text changes
        inputScoreValue.textContent = '--';
        inputScoreValue.className = 'score-value';
    }

    /**
     * Update character and word count stats
     */
    function updateStats(element, text) {
        const charCount = text.length;
        const wordCount = text.trim() ? text.trim().split(/\s+/).length : 0;
        element.textContent = `${charCount.toLocaleString()} characters | ${wordCount.toLocaleString()} words`;
    }

    /**
     * Set view mode (side-by-side or toggle)
     */
    function setViewMode(mode) {
        if (mode === 'sideBySide') {
            isToggleView = false;
            editorsContainer.classList.remove('toggle-view', 'show-original');
            sideBySideBtn.classList.add('active');
            toggleViewBtn.classList.remove('active');
        } else {
            isToggleView = true;
            showingOriginal = false;
            editorsContainer.classList.add('toggle-view');
            editorsContainer.classList.remove('show-original');
            sideBySideBtn.classList.remove('active');
            toggleViewBtn.classList.add('active');
            toggleViewBtn.textContent = 'Show Original';
        }
    }

    /**
     * Toggle between original and humanized in toggle view
     */
    toggleViewBtn.addEventListener('dblclick', function() {
        if (!isToggleView) return;

        showingOriginal = !showingOriginal;
        if (showingOriginal) {
            editorsContainer.classList.add('show-original');
            toggleViewBtn.textContent = 'Show Humanized';
        } else {
            editorsContainer.classList.remove('show-original');
            toggleViewBtn.textContent = 'Show Original';
        }
    });

    /**
     * Humanize the input text
     */
    async function humanizeText() {
        const text = inputText.value.trim();
        if (!text) return;

        setLoading(true);

        try {
            const response = await fetch('/humanize', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    text: text,
                    use_api: true
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to humanize text');
            }

            // Update output
            outputText.value = data.humanized;
            outputText.dataset.originalText = text;
            updateStats(outputStats, data.humanized);
            copyOutputBtn.disabled = false;

            // Update scores
            const scoreBefore = data.analysis_before ? data.analysis_before.score : 0;
            const scoreAfter = data.analysis_after ? data.analysis_after.score : 0;
            updateScoreDisplay(inputScoreValue, scoreBefore);
            updateScoreDisplay(outputScoreValue, scoreAfter);

            // Update changes panel
            displayChanges(data.changes, {
                ai_score_before: scoreBefore,
                ai_score_after: scoreAfter,
                score_reduction: scoreBefore - scoreAfter
            });

            // Show appropriate message
            let message = `Made ${data.changes.length} changes.`;
            if (data.api_used) {
                message += ' (Claude API used)';
            } else {
                message += ' (Rule-based only)';
            }
            showToast(message);

        } catch (error) {
            showToast(error.message, 'error');
        } finally {
            setLoading(false);
        }
    }

    /**
     * Analyze text without humanizing
     */
    async function analyzeText() {
        const text = inputText.value.trim();
        if (!text) return;

        analyzeBtn.disabled = true;
        analyzeBtn.textContent = 'Analyzing...';

        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ text: text })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to analyze text');
            }

            updateScoreDisplay(inputScoreValue, data.score);

            // Show detailed analysis
            let details = `AI Score: ${data.score}% - ${data.verdict}`;
            if (data.markers && data.markers.length > 0) {
                details += `\n${data.markers.join(', ')}`;
            }
            showToast(details);

            // Show analysis in changes panel
            displayAnalysis(data);

        } catch (error) {
            showToast(error.message, 'error');
        } finally {
            analyzeBtn.disabled = false;
            analyzeBtn.textContent = 'Analyze Only';
        }
    }

    /**
     * Display analysis results in changes panel
     */
    function displayAnalysis(data) {
        changesPanel.style.display = 'block';

        // Update count with verdict
        changesCount.textContent = data.verdict;

        // Update score comparison (only showing before score for analysis)
        scoreBefore.textContent = data.score + '%';
        scoreAfter.textContent = '--';
        scoreReduction.querySelector('.reduction-value').textContent = 'N/A';
        scoreReduction.style.background = 'var(--text-muted)';

        // Update markers list
        changesList.innerHTML = '';

        // Add markers
        if (data.markers && data.markers.length > 0) {
            data.markers.forEach(marker => {
                const li = document.createElement('li');
                li.textContent = marker;
                changesList.appendChild(li);
            });
        }

        // Add overused words
        if (data.overused_words && data.overused_words.length > 0) {
            const li = document.createElement('li');
            const words = data.overused_words.map(w => `${w.word} (${w.count}x)`).join(', ');
            li.textContent = `Overused words: ${words}`;
            changesList.appendChild(li);
        }

        // Add indicator phrases
        if (data.indicator_phrases && data.indicator_phrases.length > 0) {
            const li = document.createElement('li');
            const phrases = data.indicator_phrases.map(p => `"${p.phrase}"`).slice(0, 3).join(', ');
            li.textContent = `AI phrases: ${phrases}${data.indicator_phrases.length > 3 ? '...' : ''}`;
            changesList.appendChild(li);
        }

        if (changesList.children.length === 0) {
            const li = document.createElement('li');
            li.textContent = 'No significant AI markers detected';
            changesList.appendChild(li);
        }
    }

    /**
     * Update score display with appropriate color class
     */
    function updateScoreDisplay(element, score) {
        element.textContent = score + '%';
        element.className = 'score-value';

        if (score > 60) {
            element.classList.add('high');
        } else if (score > 30) {
            element.classList.add('medium');
        } else {
            element.classList.add('low');
        }
    }

    /**
     * Display changes in the changes panel
     */
    function displayChanges(changes, stats) {
        changesPanel.style.display = 'block';

        // Update count
        changesCount.textContent = `${changes.length} change${changes.length !== 1 ? 's' : ''}`;

        // Update score comparison
        scoreBefore.textContent = stats.ai_score_before + '%';
        scoreAfter.textContent = stats.ai_score_after + '%';

        const reduction = stats.score_reduction;
        scoreReduction.querySelector('.reduction-value').textContent =
            reduction >= 0 ? `-${reduction}%` : `+${Math.abs(reduction)}%`;
        scoreReduction.style.background = reduction >= 0 ? 'var(--success)' : 'var(--warning)';

        // Update changes list
        changesList.innerHTML = '';
        changes.forEach(change => {
            const li = document.createElement('li');
            li.textContent = change;
            changesList.appendChild(li);
        });
    }

    /**
     * Load sample AI text
     */
    async function loadSample() {
        try {
            const response = await fetch('/sample');
            const data = await response.json();

            inputText.value = data.text;
            handleInputChange();
            showToast('Sample text loaded');
        } catch (error) {
            showToast('Failed to load sample', 'error');
        }
    }

    /**
     * Clear input text
     */
    function clearInput() {
        inputText.value = '';
        outputText.value = '';
        handleInputChange();
        updateStats(outputStats, '');
        copyOutputBtn.disabled = true;
        changesPanel.style.display = 'none';
        inputScoreValue.textContent = '--';
        inputScoreValue.className = 'score-value';
        outputScoreValue.textContent = '--';
        outputScoreValue.className = 'score-value';
    }

    /**
     * Copy output to clipboard
     */
    async function copyOutput() {
        const text = outputText.value;
        if (!text) return;

        try {
            await navigator.clipboard.writeText(text);
            showToast('Copied to clipboard!');
        } catch (error) {
            // Fallback for older browsers
            outputText.select();
            document.execCommand('copy');
            showToast('Copied to clipboard!');
        }
    }

    /**
     * Set loading state
     */
    function setLoading(loading) {
        humanizeBtn.disabled = loading;

        const btnText = humanizeBtn.querySelector('.btn-text');
        const btnLoading = humanizeBtn.querySelector('.btn-loading');

        if (loading) {
            btnText.style.display = 'none';
            btnLoading.style.display = 'flex';
        } else {
            btnText.style.display = 'inline';
            btnLoading.style.display = 'none';

            // Re-enable button if there's text
            humanizeBtn.disabled = !inputText.value.trim();
        }
    }

    /**
     * Show toast notification
     */
    function showToast(message, type = 'success') {
        toastMessage.textContent = message;
        toast.style.display = 'block';
        toast.style.background = type === 'error' ? 'var(--error)' : 'var(--text-primary)';

        setTimeout(() => {
            toast.style.display = 'none';
        }, 3000);
    }

    // Keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + Enter to humanize
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            if (!humanizeBtn.disabled) {
                humanizeText();
            }
        }

        // Ctrl/Cmd + Shift + C to copy output
        if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'C') {
            if (!copyOutputBtn.disabled) {
                copyOutput();
            }
        }
    });
});
