// static/script.js
document.addEventListener('DOMContentLoaded', function() {
    const uploadForm = document.getElementById('uploadForm');
    const submitBtn = document.getElementById('submitBtn');
    const loadingIndicator = document.getElementById('loadingIndicator');
    const resultsArea = document.getElementById('resultsArea');

    // API Key Modal Elements
    const apiKeyBtn = document.getElementById('apiKeyBtn');
    const apiKeyModal = document.getElementById('apiKeyModal');
    const closeApiKeyModalBtn = document.getElementById('closeApiKeyModal');
    const apiKeyInput = document.getElementById('apiKeyInput');
    const saveApiKeyBtn = document.getElementById('saveApiKeyBtn');
    const apiKeyStatusEl = document.getElementById('apiKeyStatus');

    const API_KEY_STORAGE_KEY = 'deepseek_user_api_key'; // Changed key name for clarity

    // --- API Key Modal Logic ---
    function openApiKeyModal() {
        const storedApiKey = localStorage.getItem(API_KEY_STORAGE_KEY);
        if (storedApiKey) {
            apiKeyInput.value = storedApiKey;
            apiKeyStatusEl.textContent = '当前已保存 API Key。';
            apiKeyStatusEl.style.color = 'green';
        } else {
            apiKeyInput.value = '';
            apiKeyStatusEl.textContent = '尚未设置 API Key。将使用后端默认或环境变量中的Key。';
            apiKeyStatusEl.style.color = 'orange';
        }
        apiKeyModal.style.display = 'block';
    }

    function closeApiKeyModal() {
        apiKeyModal.style.display = 'none';
        apiKeyStatusEl.textContent = ''; // Clear status on close
    }

    if(apiKeyBtn) apiKeyBtn.addEventListener('click', openApiKeyModal);
    if(closeApiKeyModalBtn) closeApiKeyModalBtn.addEventListener('click', closeApiKeyModal);

    window.addEventListener('click', function(event) {
        if (event.target === apiKeyModal) {
            closeApiKeyModal();
        }
    });

    if(saveApiKeyBtn) saveApiKeyBtn.addEventListener('click', function() {
        const apiKey = apiKeyInput.value.trim();
        if (apiKey && apiKey.startsWith('sk-') && apiKey.length > 20) { // Basic validation
            localStorage.setItem(API_KEY_STORAGE_KEY, apiKey);
            apiKeyStatusEl.textContent = 'API Key 已成功保存到浏览器!';
            apiKeyStatusEl.style.color = 'green';
            setTimeout(closeApiKeyModal, 1200);
        } else if (!apiKey) {
            localStorage.removeItem(API_KEY_STORAGE_KEY);
            apiKeyStatusEl.textContent = 'API Key 已清除。将使用后端默认设置。';
            apiKeyStatusEl.style.color = 'orange';
             setTimeout(closeApiKeyModal, 1200);
        } else {
            apiKeyStatusEl.textContent = 'API Key 格式无效。应以 "sk-" 开头且长度合理。';
            apiKeyStatusEl.style.color = 'red';
        }
    });
    // --- End API Key Modal Logic ---


    // Result display elements
    const statusEl = document.getElementById('status');
    const messageEl = document.getElementById('message');
    const bestParamsSectionEl = document.getElementById('bestParamsSection');
    const bestParamsEl = document.getElementById('bestParams');
    const bestValueSectionEl = document.getElementById('bestValueSection');
    const bestValueLogEl = document.getElementById('bestValueLog');
    const dataSummaryDetailsEl = document.getElementById('dataSummaryDetails');
    const dataHeadEl = document.getElementById('dataHead');
    const dataInfoEl = document.getElementById('dataInfo');
    const targetInfoSectionEl = document.getElementById('targetInfoSection');
    const targetColEl = document.getElementById('targetCol');
    const targetUniqEl = document.getElementById('targetUniq');
    const targetDtypeEl = document.getElementById('targetDtype');
    const targetValCountsSectionEl = document.getElementById('targetValCountsSection');
    const targetValCountsEl = document.getElementById('targetValCounts');
    const llmInteractionDetailsEl = document.getElementById('llmInteractionDetails');
    const llmResponseEl = document.getElementById('llmResponse');
    const extractedCodeEl = document.getElementById('extractedCode');
    const executionOutputDetailsEl = document.getElementById('executionOutputDetails');
    const stdoutEl = document.getElementById('stdout');
    const stderrEl = document.getElementById('stderr');
    const returnCodeEl = document.getElementById('returnCode');

    function resetResultsDisplay() {
        resultsArea.style.display = 'none';
        statusEl.textContent = ''; messageEl.textContent = '';
        bestParamsSectionEl.style.display = 'none'; bestParamsEl.textContent = '';
        bestValueSectionEl.style.display = 'none'; bestValueLogEl.textContent = '';
        dataSummaryDetailsEl.style.display = 'none'; dataSummaryDetailsEl.open = false;
        dataHeadEl.textContent = ''; dataInfoEl.textContent = '';
        targetInfoSectionEl.style.display = 'none'; targetValCountsSectionEl.style.display = 'none';
        llmInteractionDetailsEl.style.display = 'none'; llmInteractionDetailsEl.open = false;
        llmResponseEl.textContent = ''; extractedCodeEl.textContent = '';
        executionOutputDetailsEl.style.display = 'none'; executionOutputDetailsEl.open = false;
        stdoutEl.textContent = ''; stderrEl.textContent = ''; returnCodeEl.textContent = '';
    }

    uploadForm.addEventListener('submit', async function(event) {
        event.preventDefault();
        const formData = new FormData();
        const dataFile = document.getElementById('dataFile').files[0];
        const codeFile = document.getElementById('codeFile').files[0];

        if (!dataFile) { alert('请选择一个数据文件。'); return; }
        formData.append('dataFile', dataFile);
        if (codeFile) { formData.append('codeFile', codeFile); }

        const userApiKey = localStorage.getItem(API_KEY_STORAGE_KEY);
        if (userApiKey) {
            formData.append('user_api_key', userApiKey);
            console.log("Sending user_api_key from localStorage:", userApiKey.substring(0,10) + "...");
        } else {
            console.log("No user_api_key found in localStorage. Backend will use its default.");
        }

        const selectedModel = document.getElementById('modelProvider').value;
        formData.append('model_provider', selectedModel);

        resetResultsDisplay();
        submitBtn.disabled = true; submitBtn.textContent = '正在优化...';
        loadingIndicator.style.display = 'block';

        try {
            const response = await fetch('/optimize', { method: 'POST', body: formData });
            const results = await response.json();

            resultsArea.style.display = 'block';
            statusEl.textContent = results.status || '未知';
            messageEl.textContent = results.message || '服务器没有返回信息。';

            if (results.best_params) {
                bestParamsSectionEl.style.display = 'block';
                bestParamsEl.textContent = JSON.stringify(results.best_params, null, 2);
            }
            if (results.best_value_log) {
                bestValueSectionEl.style.display = 'block';
                bestValueLogEl.textContent = results.best_value_log;
            }
            if (results.data_summary) {
                dataSummaryDetailsEl.style.display = 'block';
                dataHeadEl.textContent = results.data_summary.head || 'N/A';
                dataInfoEl.textContent = results.data_summary.info || 'N/A';
                if (results.data_summary.target_column_name && results.data_summary.target_column_name !== 'N/A') {
                    targetInfoSectionEl.style.display = 'block';
                    targetColEl.textContent = results.data_summary.target_column_name;
                    targetUniqEl.textContent = results.data_summary.target_nunique;
                    targetDtypeEl.textContent = results.data_summary.target_dtype;
                    if(results.data_summary.target_value_counts && results.data_summary.target_value_counts !== 'N/A' && !results.data_summary.target_value_counts.startsWith("Error:")){
                        targetValCountsSectionEl.style.display = 'block';
                        targetValCountsEl.textContent = results.data_summary.target_value_counts;
                    } else { targetValCountsSectionEl.style.display = 'none'; }
                } else { targetInfoSectionEl.style.display = 'none'; }
            }
            if (results.llm_response_text || results.extracted_code) {
                llmInteractionDetailsEl.style.display = 'block';
                llmResponseEl.textContent = results.llm_response_text || 'N/A';
                extractedCodeEl.textContent = results.extracted_code || 'N/A';
            }
            if (results.stdout !== undefined || results.stderr !== undefined || results.return_code !== undefined) {
                 executionOutputDetailsEl.style.display = 'block';
                stdoutEl.textContent = results.stdout || '(无标准输出)';
                stderrEl.textContent = results.stderr || '(无标准错误)';
                returnCodeEl.textContent = results.return_code !== undefined ? results.return_code : 'N/A';
            }
        } catch (error) {
            resultsArea.style.display = 'block';
            statusEl.textContent = '错误';
            messageEl.textContent = '与服务器通信失败或发生意外的客户端错误: ' + error.message;
            console.error('Fetch错误:', error);
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = '开始优化';
            loadingIndicator.style.display = 'none';
        }
    });
});
