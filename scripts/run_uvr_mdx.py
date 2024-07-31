#!/usr/bin/env python3
"""AVL-6: run UVR/MDX-Net configs on S1 clip set via audio-separator."""
from pathlib import Path
import shutil
import sys

from audio_separator.separator import Separator

ROOT = Path(__file__).resolve().parents[1]
CLIPS = ROOT / "assets" / "s1" / "clips"
OUT = ROOT / "assets" / "s1" / "uvr_mdx"
MODELS = [
    "UVR-MDX-NET-Inst_HQ_3.onnx",
    "Kim_Vocal_2.onnx",
]


def main() -> int:
    clips = sorted(CLIPS.glob("*.wav"))
    if len(clips) != 4:
        print("Need 4 WAV clips under assets/s1/clips (AVL-4).", file=sys.stderr)
        return 1

    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "_tmp"
    models_dir = OUT / "_models"
    tmp.mkdir(exist_ok=True)
    models_dir.mkdir(exist_ok=True)

    for model in MODELS:
        tag = model.replace(".onnx", "")
        print("MODEL", tag)
        sep = Separator(output_dir=str(tmp), model_file_dir=str(models_dir))
        sep.load_model(model_filename=model)
        for clip in clips:
            print("  clip", clip.name)
            outputs = sep.separate(str(clip))
            dest = OUT / tag / clip.stem
            dest.mkdir(parents=True, exist_ok=True)
            for o in outputs:
                p = Path(o)
                if not p.is_file():
                    p = tmp / o
                if p.is_file():
                    shutil.copy2(p, dest / p.name)
                    print("   ->", p.name)
    print("DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
