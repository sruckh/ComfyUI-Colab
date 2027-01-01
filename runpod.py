"""Runpod launcher. Generate the template with --template or test it locally with --check."""
import hashlib, io, json, os, subprocess, sys, tarfile, tempfile, time
from pathlib import Path

ROOT = Path('/workspace')
APP = ROOT / 'ComfyUI'
PY = ROOT / 'comfy-venv/bin/python'
BASE = 'https://raw.githubusercontent.com/sruckh/ComfyUI-Colab/main/'
NOTEBOOK = 'd0e9b40b7b56519e4363b8b7bafa9341f00e2760dfd02d34f8c18719730778fa'
GOAT = '8b1f402e632f6c92d18707c6cb5266f5d66660054d058c9bbfabb406a068c0c4'
REALISM = '6fa5c209518719fbe32945c8424d0c74a975308e980ef436962ac3ff706b5357'
CADDY = 'a563843e11cbce39c557bd429ebb787d56f49d51d9bbb3292cd9b36b37a60cdf'


def verified(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Unexpected SHA-256; refusing to use download')
    return data


def cells(raw):
    c = {x['id']: ''.join(x['source']) for x in json.loads(verified(raw, NOTEBOOK))['cells']}
    install = c['install'].replace('/content', '/workspace')  # As on Colab.
    common = install.split('if not root.is_dir()')[0] + "\npip = [python, '-m', 'pip', 'install', '-q']\n"
    models = c['models'].split('workflow_nodes = set()')[0].replace('= False #@param', '= True #@param')
    models = ''.join(line for line in models.splitlines(True) if 'minimax_h3_fl2va_pruned_int8_convrot' not in line)
    for k, f in (('GOAT', 'goat'), ('LOOKSHEETS', 'looksheet')):
        models = models.replace(f'response = requests.get({k}, timeout=60)\n        response.raise_for_status()\n        graph = json.loads(response.content)', f"graph = json.loads((root / '{f}-source.json').read_bytes())")
    nodes = f"\nWORKFLOW_BASE = '{BASE}workflows/'\n(root / 'h3-nodes.json').write_text(json.dumps(sorted(prepare_nodes())))\n"
    return install, common + models + '\ndownload_models()', common + models + nodes


def starter():
    folder = APP / 'user/default/workflows'
    dest = folder / 'H3_Singularity_Image_to_Video.json'
    if dest.exists():
        return
    path = next((ROOT / 'comfy-venv/lib').glob('python*/site-packages/comfyui_workflow_templates_json/templates/video_minimax_h3_r2v.json'), None)
    raw = path.read_bytes() if path else b''
    # Node ids match this template; a newer release may differ.
    if hashlib.sha256(raw).hexdigest() != '20d2d5877aecde6a98a2055fb0b8cd2b69e27d529908cba2e80a4af4e3e2beb6':
        print('Skipped', dest.name, '- this ComfyUI release changed the stock Image to Video template.')
        return
    graph = json.loads(raw)
    n = {x['id']: x for x in graph['nodes']}
    graph['nodes'].remove(n[139])
    graph['links'] = [link for link in graph['links'] if link[0] != 282]
    next(i for i in n[136]['inputs'] if i.get('link') == 282)['link'] = None
    def setval(i, key, value):
        n[i]['widgets_values'][0] = n[i]['widgets_values_named'][key] = value
    for i, key, repo, name in [(127, 'unet_name', 'DataifyResearch/Minimax-h3_Singularity_V3', 'Minimax-h3_Singularity_ref2va_v3_pruned_int8.safetensors'), (145, 'lora_name', 'Pika-Labs/Pika-H3-Flex-Turbo-LoRA', 'pika_h3_flex_turbo_8step_hd_ref2va.safetensors')]:
        setval(i, key, name)
        n[i]['properties']['models'][0].update(name=name, url=f'https://huggingface.co/{repo}/resolve/main/{name}')
    setval(144, 'value', 8)
    setval(146, 'value', True)
    setval(123, 'sampler_name', 'heun')
    setval(162, 'value', True)  # Latent upscale.
    setval(137, 'image', 'example.png')
    setval(138, 'value', 'Use <Picture 1> as the visual reference. Slow camera push in, subtle natural motion and soft environmental sound.')
    setval(116, 'text', 'Upload a reference picture, then describe the motion using <Picture 1>. Duration is in seconds.')
    setval(117, 'text', 'Singularity V3 pruned INT8 with Pika Flex Turbo Ref2VA at 8 steps. Disable the LoRA switch for 20 steps.')
    dest.write_text(json.dumps(graph))


def fetch(url, token=None):
    import requests
    r = requests.get(url, headers={'Authorization': 'Bearer ' + token} if token else {}, timeout=120)
    if not r.ok:
        raise RuntimeError(f'Download failed: HTTP {r.status_code} from {url}')
    return r.content


WORKFLOWS = {'H3_Singularity_Image_to_Video-STEPPE.json': 'b234be8092af866779763d5d5c378b816a43d8e12a76af61e041e140dd290d02',
             'H3_Singularity_Image_to_Video-TAOMATE.json': '50865e77859dc70d367b05a521f88c71b96f6c3345ac7cdc7177c6d471ecb2ea'}
LOOKSHEETS = '8d2be261d2a98f7692e0712a72a2e438c7979f58fa93c8ad6484b12633831f5e'


def setup(hf, civitai):
    install, download, nodes = cells(fetch(BASE + 'ComfyUI-Colab.ipynb'))
    (ROOT / 'goat-source.json').write_bytes(verified(fetch(BASE + 'workflows/H3_GOAT_Realism.json'), GOAT))
    (ROOT / 'looksheet-source.json').write_bytes(verified(fetch(BASE + 'workflows/H3_LookSheets_Singularity.json'), LOOKSHEETS))
    extra = {name: verified(fetch(BASE + 'workflows/' + name), digest) for name, digest in WORKFLOWS.items()}
    archive = fetch('https://github.com/caddyserver/caddy/releases/download/v2.11.9/caddy_2.11.9_linux_amd64.tar.gz')
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        (ROOT / 'caddy').write_bytes(verified(tar.extractfile('caddy').read(), CADDY))
    (ROOT / 'caddy').chmod(0o700)
    subprocess.run([sys.executable, '-I', '-u', '-c', install], check=True)
    subprocess.run([PY, '-m', 'pip', 'install', '-q', 'huggingface_hub', 'hf_xet'], check=True)
    lora = APP / 'models/loras/MMH3-Realism-V2.safetensors'
    if not lora.exists():
        data = verified(fetch('https://civitai.com/api/download/models/3463554', civitai), REALISM)
        with tempfile.NamedTemporaryFile(dir=ROOT, delete=False) as f:
            f.write(data)
        Path(f.name).replace(lora)
    verified(lora.read_bytes(), REALISM)
    print('Realism V2 SHA-256 verified:', lora)
    with subprocess.Popen([PY, '-I', '-u', '-c', download], env={**os.environ, 'HF_TOKEN': hf}) as job:
        subprocess.run([PY, '-I', '-u', '-c', nodes], check=True)
        if job.wait():
            raise RuntimeError('Model download failed; see preceding log')
    starter()
    for name, data in extra.items():
        dest = APP / 'user/default/workflows' / name
        if not dest.exists():
            dest.write_bytes(data)


GATE = '''{
    admin off
    auto_https off
}
:8188 {
    basic_auth {
        comfy HASH
    }
    header Cache-Control "private, no-store"
    @external {
        method GET
        path /
        header Sec-Fetch-Site cross-site
        header Sec-Fetch-Mode navigate
        header Sec-Fetch-Dest document
    }
    route {
        rewrite @external /open
        header /open Content-Type "text/html; charset=utf-8"
        respond /open `<!doctype html><html lang="en"><head><title>Open ComfyUI</title><meta http-equiv="refresh" content="0;url=/"></head><body><a href="/">Open ComfyUI</a></body></html>` 200
        reverse_proxy 127.0.0.1:8189 {
            header_up -Authorization
        }
    }
}
'''


def serve(password):
    import re
    import requests
    caddy = ROOT / 'caddy'
    verified(caddy.read_bytes(), CADDY)
    digest = subprocess.check_output([caddy, 'hash-password', '--bcrypt-cost', '10'], input=password.encode()).decode().strip()
    config = Path('/root/Caddyfile')
    config.write_text(GATE.replace('HASH', digest))
    gate = subprocess.Popen([caddy, 'run', '--config', config])
    server = subprocess.Popen([PY, '-u', APP / 'main.py', '--enable-manager', '--listen', '127.0.0.1', '--port', '8189', '--disable-auto-launch', '--use-pytorch-cross-attention', '--max-upload-size', '1024'])
    base = 'http://127.0.0.1:8188'
    login = ('comfy', password)
    for _ in range(150):
        if server.poll() is not None or gate.poll() is not None:
            raise RuntimeError('Startup failed')
        try:
            r = requests.get(base + '/api/system_stats', auth=login, timeout=3)
            if r.status_code == 200:
                break
        except requests.ConnectionError:
            pass
        time.sleep(2)
    else:
        raise TimeoutError('ComfyUI did not become ready')
    if requests.get(base + '/', timeout=5).status_code != 401 or r.json()['devices'][0]['type'] != 'cuda':
        raise RuntimeError('Authentication or CUDA check failed')
    info = requests.get(base + '/api/object_info', auth=login, timeout=45).json()
    missing = set(json.loads((ROOT / 'h3-nodes.json').read_text())) - set(info)
    # Subgraph instances (UUID node types) resolve from the workflow definitions, not /object_info.
    missing = {t for t in missing if not re.fullmatch(r'[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}', t)}
    if missing:
        raise RuntimeError(f'Missing nodes: {sorted(missing)}')
    manager = requests.get(base + '/api/v2/manager/version', auth=login, timeout=5)
    manager.raise_for_status()
    print('Manager', manager.text.strip(), '| ComfyUI ready: https://' + os.environ['RUNPOD_POD_ID'] + '-8188.proxy.runpod.net/open')
    while server.poll() is None and gate.poll() is None:
        time.sleep(2)
    raise SystemExit(1)


def secret(name):
    value = os.environ.pop(name, '')
    if not value.strip() or value.lstrip().startswith('{{'):
        raise RuntimeError('Set Runpod secret ' + name)
    return value


def link_loras(shared, local):
    for src in shared.glob('*.safetensors'):
        dest = local / src.name
        if not dest.is_symlink() and not dest.exists() and src.is_file():
            dest.symlink_to(src)


def main():
    if not os.environ.get('RUNPOD_POD_ID'):
        sys.exit('Run on a Runpod GPU Pod or use --check')
    os.chdir('/')
    os.umask(0o077)
    password = secret('COMFY_PASSWORD')
    if not (16 <= len(password) <= 64 and password.isascii() and password.isprintable() and password.strip() == password):
        sys.exit('Use 16-64 printable ASCII characters without surrounding whitespace for COMFY_PASSWORD')
    os.environ['PATH'] = str(PY.parent) + ':' + os.environ['PATH']
    ready = ROOT / ('.singularity-v3-ready-' + NOTEBOOK[:12])
    if not ready.exists():
        setup(secret('HF_TOKEN').strip(), secret('CIVITAI_TOKEN').strip())
        ready.touch()
    os.environ.pop('HF_TOKEN', None)
    os.environ.pop('CIVITAI_TOKEN', None)
    link_loras(Path('/workspace-global/models/loras'), APP / 'models/loras')
    serve(password)


def template():
    # The console caps serialized dockerArgs at 4000 characters and edits env values as single lines.
    source = Path(__file__).read_text(encoding='utf-8').split('\ndef template():')[0] + '\nmain()\n'
    here = Path(__file__).resolve().parent
    if (here / '.git').exists():
        dirty = subprocess.check_output(['git', 'status', '--porcelain', '--', 'ComfyUI-Colab.ipynb', 'workflows'], cwd=here)
        if not dirty:
            revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=here, text=True).strip()
            source = source.replace(BASE, BASE.replace('/main/', f'/{revision}/'))
        elif sys.argv[1:] == ['--template']:
            print('Unpublished files: preview only. Regenerate from the published commit before deploying.', file=sys.stderr)
    a, b = len(source) // 3, 2 * len(source) // 3
    env = {key: json.dumps(part) for key, part in zip(('H3_CORE', 'H3_SETUP', 'H3_SERVER'), (source[:a], source[a:b], source[b:]))}
    digest = hashlib.sha256(source.encode()).hexdigest()
    loader = f"""import os,json,hashlib
src=''.join(json.loads(os.environ.pop(k)) for k in ('H3_CORE','H3_SETUP','H3_SERVER'))
if hashlib.sha256(src.encode()).hexdigest()!='{digest}': raise SystemExit('Invalid H3 launcher digest')
exec(compile(src,'runpod.py','exec'))"""
    args = json.dumps({'cmd': [loader], 'entrypoint': ['/usr/local/bin/python3', '-I', '-u', '-c']}, separators=(',', ':'))
    if max(map(len, [args, *env.values()])) > 4000:
        raise ValueError('Runpod field exceeds 4000 characters')
    return args, env


if __name__ == '__main__':
    if sys.argv[1:] == ['--template']:
        args, env = template()
        print('Container Start Command:', args)
        print('HTTP port: 8188  Label: ComfyUI')
        for key, value in env.items():
            print(key + ':', value)
    elif sys.argv[1:] == ['--check']:
        here = Path(__file__).resolve().parent
        scripts = cells((here / 'ComfyUI-Colab.ipynb').read_bytes())
        verified((here / 'workflows/H3_GOAT_Realism.json').read_bytes(), GOAT)
        verified((here / 'workflows/H3_LookSheets_Singularity.json').read_bytes(), LOOKSHEETS)
        for name, digest in WORKFLOWS.items():
            verified((here / 'workflows' / name).read_bytes(), digest)
        for script in scripts:
            compile(script, '<cell>', 'exec')
        assert scripts[1].count('= True #@param') == 10 and 'fl2va_pruned' not in scripts[1]
        assert 'download_fast_h3 = True' in scripts[2]
        import ast
        manifest = next(n.value for n in ast.parse(scripts[2]).body if isinstance(n, ast.Assign) and
                        getattr(n.targets[0], 'id', None) == 'FAST_WORKFLOWS')
        fast = ast.literal_eval(manifest)
        assert len(fast) == 4
        for name, digest in fast.items():
            graph = json.loads(verified((here / 'workflows' / name).read_bytes(), digest))
            nodes = {n['id']: n for n in graph['nodes']}
            for link, src, out, dest, inp, kind in graph['links']:
                assert link in nodes[src]['outputs'][out]['links'] and nodes[dest]['inputs'][inp]['link'] == link
            edges = {(dest, nodes[dest]['inputs'][inp]['name']): src for _, src, _, dest, inp, _ in graph['links']}
            assert nodes[271]['type'] == 'LiteCaFeatureCache' and edges[124, 'model'] == 271
            assert nodes[274]['type'] == 'MiniMaxH3CrispVAELoader'
            assert edges[276, 'on_true'] == 274 and edges[276, 'on_false'] == 119
            # REALISM encodes with the stock VAE; its switch only changes the final decode.
            assert edges[136, 'vae'] == (119 if 'REALISM' in name else 276)
            assert edges[122, 'vae'] == 276 and edges[121, 'vae'] == 120
            assert edges[272 if 'SELFLIFT' in name else 126, 'model'] == 271
            if 163 in nodes:
                assert edges[edges[163, 'guider'], 'model'] == 152
        assert "tag = latest(repo)['tag_name']" in scripts[0], 'ComfyUI must follow the latest release'
        assert 'requests.get(GOAT' not in scripts[2] and 'goat-source.json' in scripts[2]
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp, patch.object(Path, 'symlink_to', autospec=True) as link:
            local = Path(tmp)
            shared = local / 'shared'
            link_loras(shared, local)
            shared.mkdir()
            (shared / 'extra.safetensors').touch()
            (shared / 'existing.safetensors').touch()
            (local / 'existing.safetensors').touch()
            link_loras(shared, local)
            link.assert_called_once_with(local / 'extra.safetensors', shared / 'extra.safetensors')
        args, env = template()
        command = json.loads(args)
        probe = subprocess.run([sys.executable, *command['entrypoint'][1:], *command['cmd']], env={**os.environ, **env, 'RUNPOD_POD_ID': ''}, capture_output=True, text=True)
        assert probe.returncode == 1 and probe.stderr.strip() == 'Run on a Runpod GPU Pod or use --check', probe.stderr
        print(f'Notebook, workflow checksums, four FAST graphs and launcher verified. dockerArgs: {len(args)}/4000 characters.')
    else:
        main()
