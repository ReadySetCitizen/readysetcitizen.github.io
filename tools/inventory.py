"""CycloneDX direct inventory. Includes optional research and CI tools."""
import json
from pathlib import Path
import re

components = set()
for workflow in Path(".github/workflows").glob("*.yml"):
    for ref in re.findall(r"uses: (\S+)", workflow.read_text()):
        name, revision = ref.split("@")
        if not re.fullmatch("[0-9a-f]{40}", revision):
            raise ValueError("Unpinned action: " + name)
        components.add(("application", name, revision, "optional"))
for line in Path("tools/speech-benchmark-requirements.txt").read_text().splitlines():
    if line and not line.startswith("#"):
        name, version = line.split("==")
        components.add(("library", name, version, "optional"))
for model, data in json.loads(Path("tools/speech-models.json").read_text()).items():
    components.add(("machine-learning-model", model, data["revision"], "optional"))
prep = Path("tools/prepare_whisper.py").read_text()
revision = re.search(r"revision = '([a-f0-9]{40})'", prep)[1]
version = re.search(r"transformers-([0-9.]+)\.tgz", prep)[1]
components.add(("machine-learning-model", "whisper-base.en", revision, "optional"))
components.add(("library", "@huggingface/transformers", version, "optional"))
print(json.dumps({
    "bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
    "components": [dict(type=t, name=n, version=v, scope=s)
                   for t, n, v, s in sorted(components)]
}, indent=2))
