"""Build the Kodi repository in zips/ and index.html from packages/*.zip and src/.

To publish a new add-on version: put its zip into packages/, delete the old one,
and run: python3 tools/build_repo.py
"""
import hashlib
import html
import io
import shutil
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_ID = 'repository.asylumbyte'
ZIPS = ROOT / 'zips'


def build_source_zip(folder):
    """Zip an unpacked add-on with fixed timestamps, so that rebuilds are identical."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(folder.rglob('*')):
            if path.is_file():
                info = zipfile.ZipInfo(f'{folder.name}/{path.relative_to(folder).as_posix()}')
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                archive.writestr(info, path.read_bytes())
    return buffer.getvalue()


def add_package(data):
    """Store the zip and its artwork where Kodi expects them; return its id, version and addon.xml."""
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        folders = {name.split('/')[0] for name in archive.namelist()}
        if len(folders) != 1:
            raise ValueError(f'Expected one top folder, found {folders}')
        folder = folders.pop()
        root = ET.fromstring(archive.read(f'{folder}/addon.xml'))
        addon_id, version = root.get('id'), root.get('version')
        if addon_id != folder:
            raise ValueError(f'Folder {folder} does not match add-on id {addon_id}')
        target = ZIPS / addon_id
        target.mkdir(parents=True)
        for asset in root.findall('./extension/assets/*'):
            path = target / asset.text.strip()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(archive.read(f'{folder}/{asset.text.strip()}'))
    (target / f'{addon_id}-{version}.zip').write_bytes(data)
    return addon_id, version, root


def main():
    shutil.rmtree(ZIPS, ignore_errors=True)
    packages = [build_source_zip(ROOT / 'src' / REPO_ID)]
    packages += [path.read_bytes() for path in sorted((ROOT / 'packages').glob('*.zip'))]
    added = [add_package(data) for data in packages]
    ids = [addon_id for addon_id, version, root in added]
    if len(ids) != len(set(ids)):
        raise ValueError(f'More than one version of an add-on: {ids}')

    addons = ET.Element('addons')
    addons.extend(root for addon_id, version, root in added)
    data = ET.tostring(addons, encoding='UTF-8', xml_declaration=True)
    (ZIPS / 'addons.xml').write_bytes(data)
    (ZIPS / 'addons.xml.md5').write_text(hashlib.md5(data).hexdigest())

    repo_zip = f'{REPO_ID}-{added[0][1]}.zip'
    for old in ROOT.glob(f'{REPO_ID}-*.zip'):
        old.unlink()
    (ROOT / repo_zip).write_bytes(packages[0])
    # Kodi lists only links whose text equals their address.
    template = (ROOT / 'src' / 'index.html').read_text('utf-8')
    link = html.escape(repo_zip)
    (ROOT / 'index.html').write_text(template.replace('{{LINK}}', f'<a href="{link}">{link}</a><br>'), 'utf-8')
    for addon_id, version, root in added:
        print(addon_id, version)


if __name__ == '__main__':
    main()
