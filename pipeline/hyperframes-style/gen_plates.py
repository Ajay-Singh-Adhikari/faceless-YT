#!/usr/bin/env python3
"""Reusable plate generator for the locked Hyperframes-illustrated style.
DreamShaper-8 SD1.5 on MPS -> 512x832 -> LANCZOS upscale to 2160x3840.
Consistency sidestep: silhouette / backlit / hands / objects / environments — no clear recurring faces.

  python gen_plates.py <plan.json> <out_dir> [name1 name2 ...]

plan.json:
  { "plates": { "p01_name": {"prompt": "...", "seed": 101}, ... },
    "style": "<optional STYLE suffix override>",
    "neg":   "<optional NEG override>" }

Set STUB_PLATES=1 to write blank 2160x3840 PNGs instead of running the model (fast offline test)."""
import json
import os
import sys
import time
from pathlib import Path

W, H = 2160, 3840

DEFAULT_NEG = ("nsfw, nude, nudity, suggestive, extra fingers, deformed hands, mutated hands, fused fingers, bad anatomy, "
               "deformed face, disfigured, extra limbs, two heads, duplicate, ugly, creepy, gore, blurry, lowres, low quality, "
               "watermark, text, letters, logo, signature, jpeg artifacts, photorealistic, photograph, 3d render, modern city, "
               "cars, plastic, face, portrait, facial features, person looking at camera, close-up face, selfie")

DEFAULT_STYLE = (", warm painterly 2D storybook illustration, cinematic composition, soft golden volumetric light, "
                 "atmospheric haze, rich earthy historical palette, hand-painted, clean, highly detailed, depth, "
                 "vertical 9:16 composition")


def _upscale(img, ImageFilter, Image):
    return img.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=3))


def main():
    if len(sys.argv) < 3:
        print("usage: gen_plates.py <plan.json> <out_dir> [names...]", file=sys.stderr)
        sys.exit(2)
    plan = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    plates = plan["plates"]
    neg = plan.get("neg", DEFAULT_NEG)
    style = plan.get("style", DEFAULT_STYLE)
    want = sys.argv[3:] or list(plates)

    from PIL import Image, ImageFilter

    if os.environ.get("STUB_PLATES") == "1":
        for name in want:
            Image.new("RGB", (W, H), (40, 30, 20)).save(out / f"{name}.png")
            print(f"{name}: STUB", flush=True)
        print("PLATES DONE (stub)", flush=True)
        return

    import torch
    from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler
    print(f"generating {len(want)} plates on MPS...", flush=True)
    pipe = StableDiffusionPipeline.from_pretrained('Lykon/dreamshaper-8', torch_dtype=torch.float16, variant='fp16',
        safety_checker=None, requires_safety_checker=False, use_safetensors=True)
    try:
        pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, algorithm_type='dpmsolver++', use_karras_sigmas=True)
    except Exception as e:
        print('scheduler default:', e)
    pipe = pipe.to('mps'); pipe.enable_attention_slicing()
    try:
        pipe.enable_vae_slicing()
    except Exception:
        pass
    for name in want:
        spec = plates[name]
        prompt = spec["prompt"] + style
        seed = int(spec.get("seed", abs(hash(name)) % 100000))
        t = time.time()
        g = torch.Generator('cpu').manual_seed(seed)
        im = pipe(prompt, negative_prompt=neg, num_inference_steps=28, guidance_scale=7.0,
                  width=512, height=832, generator=g).images[0]
        _upscale(im, ImageFilter, Image).save(out / f"{name}.png")
        try:
            torch.mps.empty_cache()
        except Exception:
            pass
        print(f'{name}: {time.time()-t:.0f}s seed={seed}', flush=True)
    print('PLATES DONE', flush=True)


if __name__ == '__main__':
    main()
