# -*- coding: utf-8 -*-
import os, sys, json, time, argparse
import torch
from PIL import Image, ImageFilter
import numpy as np
from diffusers import StableDiffusionPipeline, LCMScheduler, AutoencoderKL
from diffusers.utils.torch_utils import randn_tensor
from compel import Compel

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MODEL = os.path.join(ROOT, ".tools", "models", "dreamshaper-8")
LCM = os.path.join(ROOT, ".tools", "models", "lcm-lora-sdv1-5")
PROD = os.path.join(ROOT, ".tools", "prod")
OUT = os.path.join(PROD, "out")
os.makedirs(OUT, exist_ok=True)

ap = argparse.ArgumentParser()
ap.add_argument("--manifest", default=os.path.join(PROD,"manifest_all.json"))
ap.add_argument("--ids", default="")
ap.add_argument("--category", default="")
ap.add_argument("--start", type=int, default=0)
ap.add_argument("--count", type=int, default=0)
ap.add_argument("--steps", type=int, default=0)
ap.add_argument("--force", action="store_true")
args = ap.parse_args()

man = json.load(open(args.manifest, encoding="utf-8"))
assets = man["assets"]
if args.ids:
    wanted = [x.strip() for x in args.ids.split(",") if x.strip()]
    assets = [a for a in assets if a["id"] in wanted or any(w in a["id"] for w in wanted)]
if args.category:
    cats = [x.strip() for x in args.category.split(",") if x.strip()]
    assets = [a for a in assets if any(a["category"]==c or a["id"].startswith(c) for c in cats)]
if args.start: assets = assets[args.start:]
if args.count: assets = assets[:args.count]
if not args.force: assets = [a for a in assets if not os.path.exists(os.path.join(OUT, a["id"].replace("/","__")+".png"))]
print("to generate:", len(assets), [a["id"] for a in assets], flush=True)
if not assets: sys.exit(0)

t0=time.time()
pipe = StableDiffusionPipeline.from_pretrained(MODEL, torch_dtype=torch.float16, variant="fp16", safety_checker=None, requires_safety_checker=False, local_files_only=True)
pipe.load_lora_weights(LCM, weight_name="pytorch_lora_weights.safetensors", adapter_name="lcm")
pipe.set_adapters(["lcm"], adapter_weights=[0.9])
pipe.fuse_lora()
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
pipe = pipe.to("cuda")
vae = AutoencoderKL.from_pretrained(MODEL, subfolder="vae", torch_dtype=torch.float32, variant="fp16", local_files_only=True).to("cuda")
pipe.vae = vae
pipe.set_progress_bar_config(disable=True)
compel = Compel(tokenizer=pipe.tokenizer, text_encoder=pipe.text_encoder, truncate_long_prompts=False)
sched = pipe.scheduler
vae_mean = torch.tensor([0.485,0.456,0.406], device="cuda").view(1,3,1,1)
vae_std = torch.tensor([0.229,0.224,0.225], device="cuda").view(1,3,1,1)
print("loaded in", round(time.time()-t0,1), "s", flush=True)

for n,a in enumerate(assets):
    aid = a["id"]; outraw = os.path.join(OUT, aid.replace("/","__")+".png")
    W,H = a["gen_w"], a["gen_h"]
    prompt = a["prompt"]; negative = a["negative"]
    steps = args.steps if args.steps else a.get("steps",8)
    t1 = time.time()
    try:
        init = Image.open(a["init"]).convert("RGB")
        with torch.no_grad():
            arr = torch.from_numpy(np.array(init)).float().permute(2,0,1).unsqueeze(0)/127.5 - 1.0
            arr = arr.to("cuda", dtype=torch.float32)
            init_lat = pipe.vae.encode(arr).latent_dist.sample(generator=torch.Generator("cuda").manual_seed(0)) * pipe.vae.config.scaling_factor
            init_lat = init_lat.to(dtype=torch.float16).cpu()
            pe = compel(prompt)
            npe = compel(negative)
            sched.set_timesteps(steps, device="cuda")
            g = torch.Generator(device="cuda").manual_seed(int(a["seed"]))
            noise = randn_tensor((1,4,H//8,W//8), generator=g, device=torch.device("cuda"), dtype=torch.float16)
            init_timestep = min(int(steps * float(a["strength"])), steps)
            t_start = max(steps - init_timestep, 0)
            timesteps = sched.timesteps[t_start * sched.order:]
            latents = sched.add_noise(init_lat.to("cuda"), noise, timesteps[:1])
            for t in timesteps:
                inp = sched.scale_model_input(latents, t)
                nu = pipe.unet(inp, t, encoder_hidden_states=npe).sample
                nc = pipe.unet(inp, t, encoder_hidden_states=pe).sample
                npred = nu + float(a["guidance"]) * (nc - nu)
                latents = sched.step(npred, t, latents).prev_sample
            lat = latents.to(pipe.vae.dtype) / pipe.vae.config.scaling_factor
            dec = pipe.vae.decode(lat, return_dict=False)[0]
            img = pipe.image_processor.postprocess(dec, output_type="pil")[0]
        if img.size != (W,H): img = img.resize((W,H), Image.LANCZOS)
        img.save(outraw)
        # cutout with mask
        if a.get("mask"):
            raw = img.convert("RGBA")
            m = Image.open(a["mask"]).convert("L")
            m = m.filter(ImageFilter.GaussianBlur(1.0))
            raw.putalpha(m)
            raw.save(os.path.join(OUT, aid.replace("/","__")+"_cut.png"))
        print(f"[{n+1}/{len(assets)}] {aid} ok {round(time.time()-t1,1)}s", flush=True)
    except Exception as e:
        print(f"[{n+1}/{len(assets)}] {aid} ERROR {type(e).__name__}: {e}", flush=True)
        torch.cuda.empty_cache()
print("ALL DONE in", round((time.time()-t0)/60,1), "min", flush=True)
