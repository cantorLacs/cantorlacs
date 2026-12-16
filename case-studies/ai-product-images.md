# Hybrid 3D + AI product images for fine jewelry

> **Professional work · private repository** · Sep–Nov 2026 · Python, Blender, Google Gemini, ComfyUI, NumPy
> Built with an AI coding assistant. I designed the pipeline, made the technical decisions, reviewed every change, and validated the output with the marketing team.

## The problem

A fine-jewelry company needed the same set of catalog images for every piece: 4 poses in 3 gold colors, 12 images per piece at 2000×2000 px.
Each approach on its own failed:

- **A pure 3D render** gets the metal and the setting exactly right, but the center diamond looks flat or blown out.
- **Pure AI image generation** makes better-looking stones, but it invents details on the metal, the setting and the background. On a product page that is a misrepresentation.

## The approach: AI only where it helps

The 3D render stays untouched. The AI redraws **only the center stone**, inside an exact mask taken from the render.

```mermaid
flowchart LR
    A[3D product model] --> B[Blender + Octane<br/>7 render layers per pose]
    B --> C{Outline check<br/>vs approved reference}
    C -- mismatch --> X[Stop before any API call]
    C -- ok --> D[Mask + tone-match<br/>center stone]
    D --> E[Gemini: 5 candidates<br/>per pose]
    E --> F[Automatic scoring<br/>vs reference]
    F --> G[ESRGAN ×2 upscale<br/>in ComfyUI]
    G --> H[Paste through exact mask<br/>+ stone-only grading]
    H --> I[Reuse stone in all<br/>3 gold colors]
    I --> J[QA report, contact sheet,<br/>run record]
    J --> K[Human review]
```

## What I built

- **The whole first version of the pipeline:** Blender render scripts, the AI stone stage, the scorer, the upscaling and compositing, the three gold variants and a QA report.
- **Automatic candidate selection.** Each candidate gets a score against an approved reference: tone percentiles, facet-edge orientation, definition and facet density. Penalties apply when gold is redrawn inside the stone or when anything changes outside it. The lowest score wins, and a reviewer can override the pick with a reason code.
- **A versioned reference registry.** Approved references are organized by stone color, shape and cut style. They are immutable, and every version is kept.
- **A content-addressed dataset store.** It records every run (renders, candidates, scores, seeds, versions) without changing the run's results, plus an add-only mirror.
- **A browser tool for tuning the diamond compositor** on exported EXR files, without opening Blender. It uses NumPy ports of Blender's curve and glare nodes.
- **Delivery scripts:** contact sheets and delivery to the store and to a file share.

## Key decisions

| Decision | Why |
|---|---|
| AI touches only the center stone | Everything else stays identical to the render. The QA metric for change outside the stone is 0.000. |
| Store every render and candidate | Octane and Gemini are not deterministic. With stored inputs, a run replays **12/12 images identical** with no API calls. |
| Compare outline shape signatures, not silhouette overlap (IoU) | IoU scored an oval against a cushion cut at 0.95, so it could not tell the shapes apart. |
| Check the outline before calling the AI | A mismatch fails fast instead of spending API calls on a piece that cannot pass. |
| Approval is always an explicit human command | The scorer proposes and a person decides. Marketing picks count as evidence only. |
| A local store with an add-only mirror instead of Git LFS | Lower cost for large image files, and Git keeps only the small registry. |
| Fix general causes, never a single product | A fix for one piece tends to break the next one. |

## Results

- **12 final images per piece** at 2000×2000 px, in about **4–6 minutes**.
- **5 AI candidates per pose**, chosen automatically and reviewed by a person.
- **308 unit tests** that run in about a minute with no API calls.
- **20 review rounds** with marketing. **About 90 dated decisions and 43 dead ends** are written down, so the next person does not repeat them.

## Stack

Python · Blender (Python API) + Octane · Google Gemini · OpenAI image generation (optional engine) · ComfyUI + Real-ESRGAN · NumPy · OpenEXR · JSON Schema · unittest
