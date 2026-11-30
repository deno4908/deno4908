"""Load only the explicitly selected public GitHub avatar."""

from io import BytesIO
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from PIL import Image

MAX_BYTES = 10 * 1024 * 1024


def load_avatar(root: Path, config, refresh=False):
    target = (root / config["file"]).resolve()
    if not target.is_relative_to(root.resolve() / "assets" / "profile"):
        raise ValueError("Avatar must stay inside assets/profile.")
    source = urlparse(config["url"])
    if source.scheme != "https" or source.hostname != "avatars.githubusercontent.com":
        raise ValueError("Use the selected public GitHub avatar URL.")
    if target.exists() and not refresh:
        with Image.open(target) as image:
            image.verify()
        return target

    request = Request(config["url"], headers={
        "User-Agent": "deno4908-profile-builder",
        "Accept": "image/png,image/jpeg,image/webp,image/*;q=0.8",
    })
    with urlopen(request, timeout=30) as response:
        if urlparse(response.geturl()).hostname != "avatars.githubusercontent.com":
            raise ValueError("Unexpected avatar redirect.")
        payload = response.read(MAX_BYTES + 1)
    if len(payload) > MAX_BYTES:
        raise ValueError("Avatar download exceeds 10 MiB.")
    with Image.open(BytesIO(payload)) as image:
        if image.format not in {"PNG", "JPEG", "WEBP", "GIF"}:
            raise ValueError("Unsupported GitHub avatar format.")
        if not (16 <= image.width <= 4096 and 16 <= image.height <= 4096):
            raise ValueError("Unexpected avatar dimensions.")
        # Keep the actual avatar pixels; normalization removes incidental metadata.
        normalized = image.convert("RGB")
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_suffix(".tmp.png")
        normalized.save(temporary, format="PNG")
    temporary.replace(target)
    return target
