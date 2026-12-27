"""Build the Kodi repository in zips/ and index.html from packages/*.zip and src/.

To publish a new add-on version: put its zip into packages/. The workflow runs this
script after each push. Of several versions of an add-on only the newest is kept.
"""
import hashlib
import html
import io
import re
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
        names = archive.namelist()
        for asset in root.findall('./extension/assets/*'):
            name = (asset.text or '').strip()
            if '..' in name or f'{folder}/{name}' not in names or name.endswith('/') or not name:
                continue
            path = target / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(archive.read(f'{folder}/{name}'))
    (target / f'{addon_id}-{version}.zip').write_bytes(data)
    return addon_id, version, root


def remove_old_packages():
    """Kodi lists one version per add-on, so older packages are deleted. Git keeps them."""
    newest = {}
    for path in sorted((ROOT / 'packages').glob('*.zip')):
        with zipfile.ZipFile(path) as archive:
            folder = archive.namelist()[0].split('/')[0]
            root = ET.fromstring(archive.read(f'{folder}/addon.xml'))
        key = [int(number) for number in re.findall(r'\d+', root.get('version'))]
        other = newest.get(root.get('id'))
        if other and other[0] > key:
            path.unlink()
            continue
        if other:
            other[1].unlink()
        newest[root.get('id')] = (key, path)


def write_versions(added):
    """Fill the version table in README.md."""
    rows = [f"| {root.get('name')} | {version} | {root.get('provider-name', '').replace('|', '/')} |" for addon_id, version, root in added]
    table = '\n'.join(['| Addon | Version | Entwickler |', '| --- | --- | --- |', *rows])
    readme = ROOT / 'README.md'
    start, end = '<!-- versionen -->', '<!-- /versionen -->'
    before, _, rest = readme.read_text('utf-8').partition(start)
    readme.write_text(f'{before}{start}\n{table}\n{end}{rest.partition(end)[2]}', 'utf-8')


def main():
    remove_old_packages()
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
    write_versions(added)
    for addon_id, version, root in added:
        print(addon_id, version)


if __name__ == '__main__':
    main()
