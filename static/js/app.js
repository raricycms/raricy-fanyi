const sourceSelect = document.getElementById('sourceSelect');
const targetSelect = document.getElementById('targetSelect');
const inputText = document.getElementById('inputText');
const outputText = document.getElementById('outputText');
const translateBtn = document.getElementById('translateBtn');
const swapBtn = document.getElementById('swapBtn');

async function loadLanguages() {
	try {
		const res = await fetch('/api/languages');
		const data = await res.json();
		const langs = data.languages || [];
		// Fill selects
		const makeOption = (code, name) => {
			const opt = document.createElement('option');
			opt.value = code; opt.textContent = name + ' (' + code + ')';
			return opt;
		};
		// Preserve existing 'auto' in source
		langs.forEach(l => sourceSelect.appendChild(makeOption(l.code, l.name)));
		langs.forEach(l => targetSelect.appendChild(makeOption(l.code, l.name)));
		// Defaults
		sourceSelect.value = 'auto';
		targetSelect.value = 'zh';
	} catch (e) {
		console.error(e);
	}
}

async function doTranslate() {
	const text = inputText.value || '';
	const source = sourceSelect.value;
	const target = targetSelect.value;
	if (!text.trim()) {
		outputText.value = '';
		return;
	}
	translateBtn.disabled = true;
	translateBtn.textContent = '翻译中…';
	try {
		const res = await fetch('/api/translate', {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ text, source, target })
		});
		const data = await res.json();
		if (data.ok) {
			outputText.value = data.result;
		} else {
			outputText.value = '错误: ' + (data.error || '未知错误');
		}
	} catch (e) {
		outputText.value = '网络或服务错误';
	} finally {
		translateBtn.disabled = false;
		translateBtn.textContent = '翻译';
	}
}

swapBtn.addEventListener('click', () => {
	const s = sourceSelect.value;
	const t = targetSelect.value;
	if (s !== 'auto') {
		sourceSelect.value = t;
		targetSelect.value = s;
	}
});

translateBtn.addEventListener('click', doTranslate);

// Ctrl/Cmd+Enter to translate
inputText.addEventListener('keydown', (e) => {
	if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
		doTranslate();
	}
});

loadLanguages();
