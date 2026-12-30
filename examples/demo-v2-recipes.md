# Demo v2 — reproducible looks

These are exact recipe outputs, requests and validated patches from the revised demo, built using the released v1.0 kit. The downloadable v1.0 release remains unchanged. The example recipes here use its existing modules; no new mesh assets are needed. All recipes and patches are provided under the repository license.

Save each full recipe as `<Name>.json`, then from the extracted kit run:

```sh
blender -b -t 4 -noaudio --factory-startup --python-exit-code 1 -P source/build.py -- dependencies <Name>.json new_models
```

To reproduce the natural-language patch workflow, save the request and patch with their named filenames. Use `recipes/Base.json` as the source for Mika, Nico and Poppy, and the generated `Mika.json` as the source for MikaRemix. Use `python source/agent_edit.py <source.json> <request.txt> <patch.json> <output.json>` first, then build the output. These are reproducible examples of what an execution-capable agent can customize, not a standalone text-to-3D service.

## Mika

**Request (`Mika-request.txt`)**

> Make a cute toy-style female avatar with a dark plum bob, peach hoodie, cream trousers and ivory sneakers. Keep her round friendly face.

**Patch (`Mika-patch.json`)**

```json
{"name":"Mika","colors":{"skin":"#F0C19E","hair":"#4F365A","eyes":"#38262C","top":"#E79A84","bottom":"#DDD3BD","shoes":"#F5EEE5"},"shapes":{"eye_opening":0.12,"face_width":-0.10,"brow_angle":-0.15,"hair_volume":0.2},"modules":{"hair":"bob","outfit":"hoodie","accessory":"none","footwear":"sneakers"},"fit":0.45,"proportion":0.04}
```

**Full recipe (`Mika.json`)**

```json
{
  "name": "Mika",
  "colors": {
    "skin": "#F0C19E",
    "hair": "#4F365A",
    "eyes": "#38262C",
    "top": "#E79A84",
    "bottom": "#DDD3BD",
    "shoes": "#F5EEE5"
  },
  "shapes": {
    "eye_opening": 0.12,
    "face_width": -0.1,
    "brow_angle": -0.15,
    "hair_volume": 0.2
  },
  "modules": {
    "hair": "bob",
    "outfit": "hoodie",
    "accessory": "none",
    "footwear": "sneakers"
  },
  "fit": 0.45,
  "proportion": 0.04
}
```

## MikaRemix

**Request (`MikaRemix-request.txt`)**

> Keep her face, hair and proportions. Change her outfit to deep teal overalls, dark trousers and round glasses; keep the ivory sneakers.

**Patch (`MikaRemix-patch.json`)**

```json
{"name":"MikaRemix","colors":{"top":"#167A83","bottom":"#39536D"},"modules":{"outfit":"overalls","accessory":"round_glasses"},"fit":0.15}
```

**Full recipe (`MikaRemix.json`)**

```json
{
  "name": "MikaRemix",
  "colors": {
    "skin": "#F0C19E",
    "hair": "#4F365A",
    "eyes": "#38262C",
    "top": "#167A83",
    "bottom": "#39536D",
    "shoes": "#F5EEE5"
  },
  "shapes": {
    "eye_opening": 0.12,
    "face_width": -0.1,
    "brow_angle": -0.15,
    "hair_volume": 0.2
  },
  "modules": {
    "hair": "bob",
    "outfit": "overalls",
    "accessory": "round_glasses",
    "footwear": "sneakers"
  },
  "fit": 0.15,
  "proportion": 0.04
}
```

## Poppy

**Request (`Poppy-request.txt`)**

> Make a playful female toy-style adventurer with copper double buns, blue padded vest, dark navy trousers, warm cream sneakers and a soft scarf.

**Patch (`Poppy-patch.json`)**

```json
{"name":"Poppy","colors":{"skin":"#DEAD8A","hair":"#9A4933","eyes":"#2A3038","top":"#497FB8","bottom":"#33466D","shoes":"#F3E4CC"},"shapes":{"eye_opening":0.2,"face_width":0.1,"hair_volume":0.2},"modules":{"hair":"buns","outfit":"puffer_vest","accessory":"scarf","footwear":"sneakers"},"fit":0.4}
```

**Full recipe (`Poppy.json`)**

```json
{
  "name": "Poppy",
  "colors": {
    "skin": "#DEAD8A",
    "hair": "#9A4933",
    "eyes": "#2A3038",
    "top": "#497FB8",
    "bottom": "#33466D",
    "shoes": "#F3E4CC"
  },
  "shapes": {
    "eye_opening": 0.2,
    "face_width": 0.1,
    "hair_volume": 0.2
  },
  "modules": {
    "hair": "buns",
    "outfit": "puffer_vest",
    "accessory": "scarf",
    "footwear": "sneakers"
  },
  "fit": 0.4,
  "proportion": 0
}
```

## Nico

**Request (`Nico-request.txt`)**

> Make an original tiny cheerful toy-style character with dark brown curls, a mint short-sleeved top, rust trousers and white sneakers.

**Patch (`Nico-patch.json`)**

```json
{"name":"Nico","colors":{"skin":"#BC8259","hair":"#422E2B","eyes":"#24363D","top":"#62A99D","bottom":"#A6573B","shoes":"#F0E5D4"},"shapes":{"eye_opening":0.2,"face_width":0.15,"hair_volume":0.25},"modules":{"hair":"curls","outfit":"tee","accessory":"none","footwear":"sneakers"},"fit":0.1}
```

**Full recipe (`Nico.json`)**

```json
{
  "name": "Nico",
  "colors": {
    "skin": "#BC8259",
    "hair": "#422E2B",
    "eyes": "#24363D",
    "top": "#62A99D",
    "bottom": "#A6573B",
    "shoes": "#F0E5D4"
  },
  "shapes": {
    "eye_opening": 0.2,
    "face_width": 0.15,
    "hair_volume": 0.25
  },
  "modules": {
    "hair": "curls",
    "outfit": "tee",
    "accessory": "none",
    "footwear": "sneakers"
  },
  "fit": 0.1,
  "proportion": 0
}
```

All four models were generated and independently reimported as VRM; 21 humanoid bones and 13 expression groups were confirmed. Each passed 25 sampled facial checks and sampled body poses; not an exhaustive collision test or a live tracking test. Mika → MikaRemix preserves 17 identity meshes and all 21 rest bone transforms exactly.

