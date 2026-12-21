"""Experimental local PNG recognition. Optional libraries live in a separate worker."""

import argparse
import json
import os
import resource
import select
import subprocess
import sys
from contextlib import closing
from hashlib import sha256
from importlib import import_module
from importlib.metadata import version
from io import BytesIO
from pathlib import Path
from time import perf_counter
from typing import Any, Protocol

from PIL import Image

type Record = dict[str, Any]
ROOT = Path("outputs/recognition")
MANIFEST = Path("docs/research/recognition-model-manifest.json")
PIN = "a47355e9ba44070d2b5fce68e08a049754b3a2390e75750ef24087ac81759638"
MAX_BYTES = 4_000_000
LIMIT = 128
TIMEOUT = 30
SUCCESS = "RECOGNIZED_UNVERIFIED"


def metadata() -> Record:
    raw = MANIFEST.read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Model manifest mismatch")
    info: Record = json.loads(raw)
    return info


def checked(path: Path, spec: Record) -> bytes:
    with path.open("rb") as f:
        raw = f.read(spec["size"] + 1)
    if len(raw) != spec["size"] or sha256(raw).hexdigest() != spec["sha256"]:
        raise ValueError("Artifact mismatch")
    return raw


def prepare(raw: bytes) -> tuple[Image.Image, Record]:
    if len(raw) > MAX_BYTES:
        raise ValueError("byte limit")
    with Image.open(BytesIO(raw), formats=["PNG"]) as img:
        w, h = img.size
        if max(w, h) > 4096 or w * h > 2_000_000 or getattr(img, "n_frames", 1) != 1:
            raise ValueError("image limits")
        rgb = Image.new("RGB", img.size, "white")
        rgba = img.convert("RGBA")
        rgb.paste(rgba, mask=rgba.getchannel("A"))
        square = rgb.resize((384, 384), Image.Resampling.BICUBIC)
        return square, dict(
            dimensions=[w, h],
            dpi=img.info.get("dpi"),
            resized_rgb_sha256=sha256(square.tobytes()).hexdigest(),
            aspect_changed=w != h,
            downsampled=max(w, h) > 384,
        )


class Recognizer(Protocol):
    def generate(self, image: Image.Image) -> tuple[str, list[int]]: ...


class Pix2Text:
    def __init__(self, folder: Path, info: Record) -> None:
        ort = import_module("onnxruntime")
        ort.disable_telemetry_events()
        self.np = import_module("numpy")
        tokenizer = import_module("tokenizers").Tokenizer
        for name, pin in info["environment"].items():
            if version(name) != pin:
                raise ImportError("Dependency mismatch")
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 2
        opts.inter_op_num_threads = 1

        def session(data: bytes) -> Any:
            return ort.InferenceSession(data, opts, providers=["CPUExecutionProvider"])

        for key, spec in info["files"].items():
            data = checked(folder / key, spec)
            if key == "encoder_model.onnx":
                self.encoder = session(data)
            elif key == "decoder_model.onnx":
                self.decoder = session(data)
            elif key == "tokenizer.json":
                self.tokenizer = tokenizer.from_str(data.decode())

    def generate(self, image: Image.Image) -> tuple[str, list[int]]:
        np = self.np
        pixels = np.asarray(image, dtype=np.float32) / 255
        tensor = np.ascontiguousarray(((pixels - 0.5) / 0.5).transpose(2, 0, 1)[None])
        state = self.encoder.run(["last_hidden_state"], {"pixel_values": tensor})[0]
        ids = [1]
        for _ in range(LIMIT):
            args = {
                "input_ids": np.array([ids], dtype=np.int64),
                "encoder_hidden_states": state,
            }
            scores = self.decoder.run(["logits"], args)[0][0, -1]
            if not np.isfinite(scores).all():
                raise ValueError("Nonfinite logits")
            ids.append(int(scores.argmax()))
            if ids[-1] == 2:
                break
        return self.tokenizer.decode(ids, skip_special_tokens=True), ids


def infer(model: Recognizer, raw: bytes) -> Record:
    start = perf_counter()
    digest = sha256(raw).hexdigest()
    result: Record = dict(
        input_sha256=digest,
        crop_id=digest,
        raw=None,
        confidence=None,
        warnings=[],
        status="UNSUPPORTED_INPUT",
    )
    try:
        image, prep = prepare(raw)
        result["preprocessing"] = prep
        if prep["aspect_changed"]:
            result["warnings"].append("aspect changed")
        if prep["downsampled"]:
            result["warnings"].append("downsampled")
        result["status"] = "INFERENCE_FAILED"
        output, ids = model.generate(image)
        if len(ids) > LIMIT + 1 or len(output) > 8192:
            raise ValueError("Output limit")
        result.update(
            raw=output,
            token_ids=ids,
            status="OUTPUT_TRUNCATED"
            if ids[-1] != 2
            else SUCCESS
            if output.strip()
            else "EMPTY_OUTPUT",
        )
        if any(i in (0, 1, 3, 4) for i in ids[1:]):
            result["warnings"].append("unexpected special token")
    except MemoryError:
        result["status"] = "RESOURCE_LIMIT"
    except (
        OSError,
        ValueError,
        Image.DecompressionBombError,
        RuntimeError,
        IndexError,
    ):
        result["warnings"].append("PNG validation or inference error")
    result["elapsed_ms"] = round((perf_counter() - start) * 1000, 3)
    return result


def worker(folder: Path) -> None:
    model = None
    for request in sys.stdin:
        try:
            path = Path(json.loads(request))
            if not path.is_file() or path.stat().st_size > MAX_BYTES:
                print('{"status":"UNSUPPORTED_INPUT"}', flush=True)
                continue
            with path.open("rb") as f:
                raw = f.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                raise ValueError
        except (OSError, ValueError):
            print('{"status":"UNSUPPORTED_INPUT"}', flush=True)
            continue
        if model is None:
            try:
                model = Pix2Text(folder, metadata())
            except ImportError:
                print('{"status":"DEPENDENCIES_UNAVAILABLE"}', flush=True)
                return
            except Exception:
                print('{"status":"MODEL_UNAVAILABLE"}', flush=True)
                return
        try:
            result = infer(model, raw)
        except Exception:
            result = dict(
                status="INFERENCE_FAILED", input_sha256=sha256(raw).hexdigest()
            )
        result["peak_rss"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(json.dumps(result, allow_nan=False), flush=True)


def serialize(record: Record) -> bytes:
    return (json.dumps(record, sort_keys=True, allow_nan=False) + "\n").encode()


class Local:
    """Serial single-image RPC. Reset after timeouts and broken pipes."""

    def __init__(
        self, python: Path = ROOT / "env/bin/python", folder: Path = ROOT / "model"
    ) -> None:
        self.python = python
        self.folder = folder
        self.child: subprocess.Popen[bytes] | None = None

    def close(self) -> None:
        if self.child:
            self.child.kill()
            self.child.wait()
            if self.child.stdin:
                self.child.stdin.close()
            if self.child.stdout:
                self.child.stdout.close()
            self.child = None

    def call(self, path: Path) -> Record:
        if not self.python.is_file():
            return dict(status="DEPENDENCIES_UNAVAILABLE")
        if not self.folder.is_dir():
            return dict(status="MODEL_UNAVAILABLE")
        if self.child is None:
            self.child = subprocess.Popen(
                [self.python, "-I", __file__, "--worker", self.folder],
                env={"HF_HUB_OFFLINE": "1", "TOKENIZERS_PARALLELISM": "false"},
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
            )
        proc = self.child
        assert proc.stdin and proc.stdout
        proc.stdin.write((json.dumps(str(path)) + "\n").encode())
        proc.stdin.flush()
        buf = bytearray()
        deadline = perf_counter() + TIMEOUT
        while len(buf) < 100000:
            if not select.select(
                [proc.stdout], [], [], max(0, deadline - perf_counter())
            )[0]:
                self.close()
                return dict(status="INFERENCE_TIMEOUT")
            part = os.read(proc.stdout.fileno(), 8192)
            if not part:
                break
            buf.extend(part)
            if buf.endswith(b"\n"):
                result: Record = json.loads(buf)
                return result
        raise ValueError("Invalid worker response")

    def run(self, path: Path) -> Record:
        start = perf_counter()
        cold = self.child is None
        try:
            info = metadata()
        except (OSError, ValueError):
            info = dict(manifest_sha256=PIN)
            result: Record = dict(status="MODEL_UNAVAILABLE")
        else:
            try:
                result = self.call(path)
            except (OSError, ValueError):
                self.close()
                result = dict(status="INFERENCE_FAILED")
        return dict(
            schema_version="recognition-1.0",
            model=info,
            cold=cold,
            wall_ms=round((perf_counter() - start) * 1000, 3),
            configuration=dict(
                device="CPUExecutionProvider",
                threads=2,
                inter_threads=1,
                generation="greedy",
                batch_size=1,
                max_new_tokens=LIMIT,
                bos=1,
                eos=2,
                timeout_seconds=TIMEOUT,
                cache=False,
                processor="RGB white, bicubic 384x384, (x/255-0.5)/0.5 NCHW float32",
            ),
            **result,
        )


def main() -> None:
    from docproof.cli import publish

    parser = argparse.ArgumentParser(description="Experimental local PNG recognition")
    parser.add_argument("source", type=Path)
    parser.add_argument("--model", choices=["pix2text"], required=True)
    parser.add_argument("--python", type=Path, default=ROOT / "env/bin/python")
    parser.add_argument("--model-dir", type=Path, default=ROOT / "model")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.output and os.path.lexists(args.output):
        sys.exit("Output already exists")
    with closing(Local(args.python, args.model_dir)) as client:
        record = client.run(args.source)
    if args.output:
        try:
            publish(args.output, serialize(record))
        except OSError:
            sys.exit("Cannot create evidence file")
    else:
        sys.stdout.buffer.write(serialize(record))
    if record["status"] != SUCCESS:
        sys.exit("Recognition error: " + record["status"])


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--worker":
        worker(Path(sys.argv[2]))
    else:
        main()
