"""Check installed PyTorch and all three notebook models using synthetic data only."""
import argparse
import ast
import json
import os
from pathlib import Path
import random
import tempfile
from types import SimpleNamespace

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")

import nbformat
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.data import DataLoader, Dataset

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    parser.add_argument("--notebook", type=Path,
                        default=ROOT / "notebooks/TCN/TCN-cicids2017.ipynb")
    args = parser.parse_args()
    if args.device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA requested but unavailable")
    device = torch.device("cuda" if args.device == "auto" and torch.cuda.is_available()
                          else "cpu" if args.device == "auto" else args.device)
    nb = nbformat.read(args.notebook.expanduser().resolve(), as_version=4)
    nbformat.validate(nb)

    def cell(tag):
        matches = [c for c in nb.cells if tag in c.metadata.get("tags", [])]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one cell tagged {tag}")
        return matches[0]

    scope = dict(Path=Path, random=random, np=np, torch=torch, nn=nn, F=F,
                 Dataset=Dataset, DataLoader=DataLoader)
    exec(compile(cell("parameters").source, "parameters", "exec"), scope)
    # Deliberately F != L; these are fixture sizes, not benchmark metadata.
    features, classes, length = 7, 3, 16
    rng = np.random.default_rng(42)
    fake = SimpleNamespace(scaled=rng.normal(size=(12, features)).astype(np.float32),
        y=np.arange(12) % classes, histories=[np.arange(i + 1) for i in range(12)],
        target_ids=[f"synthetic:{i}" for i in range(12)])
    scope.update(data=SimpleNamespace(features=[f"f{i}" for i in range(features)],
                                     labels=[f"label_{i}" for i in range(classes)]),
                 SEQUENCE_LENGTH=length, class_weights=np.array([0.5, 1.0, 2.0], dtype=np.float32),
                 train=fake, device=device, BATCH_SIZE=4)
    seed_def = next(n for n in ast.parse(cell("environment").source).body
                    if isinstance(n, ast.FunctionDef) and n.name == "seed_all")
    exec(compile(ast.Module(body=[seed_def], type_ignores=[]), "seed", "exec"), scope)
    torch.set_num_threads(scope["TORCH_THREADS"])
    for tag in ("torch-dataset", "model-definition", "model-smoke"):
        exec(compile(cell(tag).source, tag, "exec"), scope)
    verified = []
    for variant in scope["MODEL_CONFIGS"]:
        scope["seed_all"](scope["SEED"])
        cfg = scope["architecture"](variant["readout"])
        model = scope["FlowTCN"](**cfg).to(device)
        x = torch.randn(4, features, length, device=device)
        mask = torch.arange(length, device=device)[None, :] >= torch.tensor([0, 8, 12, 15], device=device)[:, None]
        y = torch.tensor([0, 1, 2, 1], device=device)
        weights = scope["loss_weights"](variant, device)
        logits = model(x, mask)
        numerator = F.cross_entropy(logits, y, weight=weights, reduction="sum")
        denominator = weights[y].sum() if weights is not None else logits.new_tensor(len(y))
        loss = numerator / denominator
        torch.testing.assert_close(loss, F.cross_entropy(logits, y, weight=weights))
        loss.backward()
        assert torch.isfinite(loss) and all(torch.isfinite(p.grad).all() for p in model.parameters() if p.grad is not None)
        model.eval()
        with torch.inference_mode():
            expected = model(x, mask).cpu()
            with tempfile.TemporaryDirectory(prefix="tcn-checkpoint-smoke-") as directory:
                path = Path(directory) / "model.pt"
                torch.save({"model_state": {k: v.detach().cpu() for k, v in model.state_dict().items()},
                            "architecture": cfg, "loss": variant["loss"]}, path)
                checkpoint = torch.load(path, map_location="cpu", weights_only=True)
                reloaded = scope["FlowTCN"](**checkpoint["architecture"]).to(device)
                reloaded.load_state_dict(checkpoint["model_state"])
                reloaded.eval()
                torch.testing.assert_close(reloaded(x, mask).cpu(), expected, rtol=0, atol=1e-6)
        if device.type == "cuda":
            torch.cuda.synchronize()
        verified.append({"id": variant["id"], "loss": variant["loss"],
                         "readout": variant["readout"], "forward_backward_reload": "PASS"})
    print(json.dumps({"torch": str(torch.__version__), "cuda_runtime": torch.version.cuda,
        "cuda_available": torch.cuda.is_available(), "device": str(device),
        "gpu": torch.cuda.get_device_name(0) if device.type == "cuda" else None,
        "models": verified, "data_scope": "synthetic only; no benchmark training/test"}, indent=2))


if __name__ == "__main__":
    main()
