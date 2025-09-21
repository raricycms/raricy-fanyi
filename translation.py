import os
import glob
from typing import Dict, List

try:
	import argostranslate.package as argos_package
	import argostranslate.translate as argos_translate
	has_argos = True
except Exception:
	has_argos = False

# Minimal fallback dictionary for zh<->en
FALLBACK_DICTIONARY_ZH_EN = {
	"你好": "hello",
	"世界": "world",
	"早上好": "good morning",
	"晚上好": "good evening",
	"谢谢": "thank you",
	"请": "please",
	"再见": "goodbye",
	"我": "I",
	"你": "you",
	"我们": "we",
	"是": "am/is/are",
	"的": "of",
	"在": "at/in/on",
	"中国": "China",
	"英语": "English",
}

FALLBACK_DICTIONARY_EN_ZH = {v: k for k, v in FALLBACK_DICTIONARY_ZH_EN.items()}

LANGUAGE_NAMES: Dict[str, str] = {
	"auto": "Auto",
	"en": "English",
	"zh": "中文",
}


def _detect_language_simple(text: str) -> str:
	for ch in text:
		if '\u4e00' <= ch <= '\u9fff':
			return "zh"
	return "en"


class TranslatorService:
	def __init__(self, models_dir: str) -> None:
		self.models_dir = models_dir
		os.makedirs(self.models_dir, exist_ok=True)
		self._install_local_models()

	def _install_local_models(self) -> None:
		if not has_argos:
			return
		# Install any .argosmodel files located in models_dir
		model_paths = sorted(glob.glob(os.path.join(self.models_dir, "*.argosmodel")))
		for model_path in model_paths:
			try:
				argos_package.install_from_path(model_path)
			except Exception:
				# Ignore models that are already installed or invalid
				pass

	def _get_argos_languages(self):
		if not has_argos:
			return []
		try:
			return argos_translate.get_installed_languages()
		except Exception:
			return []

	def get_supported_languages(self) -> List[Dict[str, str]]:
		codes = {"en", "zh"}
		# Include any Argos-installed languages
		for lang in self._get_argos_languages():
			try:
				code = getattr(lang, "code") if hasattr(lang, "code") else getattr(lang, "get_code")()
			except Exception:
				code = None
			if code:
				codes.add(code)
		return [{"code": c, "name": LANGUAGE_NAMES.get(c, c)} for c in sorted(codes)]

	def _has_argos_pair(self, source_lang: str, target_lang: str) -> bool:
		if not has_argos:
			return False
		languages = self._get_argos_languages()
		if not languages:
			return False
		try:
			source = next((l for l in languages if getattr(l, "code", None) == source_lang), None)
			target = next((l for l in languages if getattr(l, "code", None) == target_lang), None)
			if not source or not target:
				return False
			_ = source.get_translation(target)  # may raise if not available
			return True
		except Exception:
			return False

	def _translate_direct(self, text: str, source_lang: str, target_lang: str):
		# Try Argos model first
		if self._has_argos_pair(source_lang, target_lang):
			try:
				languages = self._get_argos_languages()
				source = next(l for l in languages if getattr(l, "code", None) == source_lang)
				target = next(l for l in languages if getattr(l, "code", None) == target_lang)
				translator = source.get_translation(target)
				return translator.translate(text)
			except Exception:
				pass
		# Fallback limited dictionary for zh<->en
		if source_lang == "zh" and target_lang == "en":
			return self._fallback_zh_to_en(text)
		if source_lang == "en" and target_lang == "zh":
			return self._fallback_en_to_zh(text)
		return None

	def translate(self, text: str, source_lang: str, target_lang: str) -> str:
		text = (text or "").strip()
		if not text:
			return ""

		if source_lang == "auto":
			source_lang = _detect_language_simple(text)

		if source_lang == target_lang:
			return text

		# Direct translation if possible
		direct = self._translate_direct(text, source_lang, target_lang)
		if direct is not None:
			return direct

		# Try English pivot if neither side is English
		if source_lang != "en" and target_lang != "en":
			mid = self._translate_direct(text, source_lang, "en")
			if mid is not None and mid.strip():
				final = self._translate_direct(mid, "en", target_lang)
				if final is not None:
					return final

		# Last resort: return original text
		return text

	def _fallback_zh_to_en(self, text: str) -> str:
		words: List[str] = []
		buffer = ""
		# greedy longest match over dictionary keys
		idx = 0
		while idx < len(text):
			matched = None
			# try longest match among dictionary keys up to max len 4
			for length in range(4, 0, -1):
				chunk = text[idx:idx+length]
				if chunk in FALLBACK_DICTIONARY_ZH_EN:
					matched = FALLBACK_DICTIONARY_ZH_EN[chunk]
					idx += length
					break
			if matched:
				words.append(matched)
				continue
			ch = text[idx]
			if ch.isspace():
				if buffer:
					words.append(buffer)
					buffer = ""
				idx += 1
				continue
			# Non-dictionary char: append as-is
			buffer += ch
			idx += 1
		if buffer:
			words.append(buffer)
		return " ".join(words)

	def _fallback_en_to_zh(self, text: str) -> str:
		result: List[str] = []
		for token in text.strip().split():
			lower_token = token.lower()
			mapped = FALLBACK_DICTIONARY_EN_ZH.get(lower_token)
			result.append(mapped if mapped else token)
		return "".join(result)
