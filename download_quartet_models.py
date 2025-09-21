import os
import shutil
import itertools

try:
	import argostranslate.package as argos_package
	has_argos = True
except Exception:
	print("Argos Translate is not installed. Please run: pip install -r requirements.txt")
	has_argos = False

LANG_CODES = ["zh", "en", "ja", "ru"]
MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
os.makedirs(MODELS_DIR, exist_ok=True)


def main() -> int:
	if not has_argos:
		return 1

	print("Updating Argos package index...")
	argos_package.update_package_index()
	available = argos_package.get_available_packages()
	available_pairs = {(p.from_code, p.to_code): p for p in available}

	# Only pairs that involve English as source or target
	pairs_all = [(a, b) for a, b in itertools.product(LANG_CODES, LANG_CODES) if a != b]
	target_pairs = [pair for pair in pairs_all if "en" in pair]
	print(f"Planned downloads: {len(target_pairs)} pairs -> {target_pairs}")

	success = 0
	skipped = 0
	failed = 0
	for from_code, to_code in target_pairs:
		key = (from_code, to_code)
		pkg = available_pairs.get(key)
		if not pkg:
			print(f"[skip] No package available for {from_code}->{to_code}")
			skipped += 1
			continue
		try:
			print(f"[download] {from_code}->{to_code}")
			path = pkg.download()
			print("[install] Installing model...")
			argos_package.install_from_path(path)
			try:
				dst_path = os.path.join(MODELS_DIR, os.path.basename(path))
				if not os.path.exists(dst_path):
					shutil.copyfile(path, dst_path)
					print(f"[cache] Copied model to {dst_path}")
			except Exception as copy_exc:
				print(f"[warn] Failed to cache model file: {copy_exc}")
			success += 1
		except Exception as exc:
			print(f"[fail] {from_code}->{to_code}: {exc}")
			failed += 1

	print(f"Done. success={success}, skipped={skipped}, failed={failed}")
	return 0 if failed == 0 else 2


if __name__ == "__main__":
	exit(main())
