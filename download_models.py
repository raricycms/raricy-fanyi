import os
import argparse
import shutil

try:
	import argostranslate.package as argos_package
	has_argos = True
except Exception as exc:
	print("Argos Translate is not installed. Please run: pip install -r requirements.txt")
	has_argos = False

MODELS_DIR = os.path.join(os.path.dirname(__file__), 'models')
os.makedirs(MODELS_DIR, exist_ok=True)


def main():
	parser = argparse.ArgumentParser(description='Download Argos Translate model for a language pair (only pairs involving English are supported)')
	parser.add_argument('from_code', help='source language code, e.g., en')
	parser.add_argument('to_code', help='target language code, e.g., zh')
	args = parser.parse_args()

	if not has_argos:
		return 1

	# Only allow pairs involving English to reduce failures; other directions pivot via English at runtime
	if args.from_code != 'en' and args.to_code != 'en':
		print(f"This downloader only supports pairs involving English. Requested: {args.from_code}->{args.to_code}. Use English pivot (e.g., {args.from_code}->en and en->{args.to_code}).")
		return 2

	print('Updating Argos package index...')
	argos_package.update_package_index()
	available_packages = argos_package.get_available_packages()
	pkg = next((p for p in available_packages if p.from_code == args.from_code and p.to_code == args.to_code), None)
	if not pkg:
		print(f'No package found for {args.from_code}->{args.to_code}')
		return 1

	print(f'Downloading model {pkg.from_code}->{pkg.to_code}')
	download_path = pkg.download()
	print('Installing model...')
	argos_package.install_from_path(download_path)

	# Persist a copy into local models/ for future offline installs
	try:
		dst_path = os.path.join(MODELS_DIR, os.path.basename(download_path))
		if not os.path.exists(dst_path):
			shutil.copyfile(download_path, dst_path)
			print(f'Copied model file to {dst_path}')
	except Exception as copy_exc:
		print(f'Warning: failed to copy model file to models/: {copy_exc}')

	print('Done.')
	return 0


if __name__ == '__main__':
	exit(main())
