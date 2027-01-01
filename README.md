# ToviForm Base 01 — Your character. Your words.

A free, original toy-style avatar starter kit for creators who want to customize a rigged 3D character by describing it to an AI agent.

**Not just a model pack:** the included editable parts, appearance recipe and agent-ready builder let you create a new look, then change only what you ask for. An execution-capable AI agent (such as a coding assistant that can run Python and Blender) interprets the request, writes a validated recipe patch and builds a new model. An agent may implement a new part when a requested shape is not yet supported. The scripts are deterministic; the kit itself is not an AI model or a standalone online text-to-3D service.

## Download

**[Free ToviForm Base 01 v1.0 kit](https://github.com/crepzenstudio/toviform-vrm-avatar-kit/releases/download/v1.0.0/ToviForm-Base01-v1.0.zip)** (editable Blender models, VRM, recipes, script source and QA). Unzip before using.

[![Actual models from the revised demo — watch on YouTube](ToviForm-Cover-v2.png)](https://youtu.be/8FCEL5y70GU)

**[▶ Watch the 26-second demo on YouTube](https://youtu.be/8FCEL5y70GU)** — four actual toy-style avatars, a natural-language outfit change, facial expressions and rigged motion, set to original instrumental music.

[Reproduce the new demo's four looks](examples/demo-v2-recipes.md) using the unchanged v1.0 kit.

### Creation Lab — one avatar, two outfits

[![Watch the Creation Lab outfit customization demonstration](https://i.ytimg.com/vi/60DP8Ccyk4M/mqdefault.jpg)](https://youtu.be/60DP8Ccyk4M)

[Watch the 97-second Creation Lab walkthrough](https://youtu.be/60DP8Ccyk4M). Two actual derivatives, WinterExplorer and StudioExplorer, retain the same face, hair and rig while their clothing/accessories change. The recorded AI presenter explains independent reimport and structural checks, including the limits of glTF validation. This is a practical demonstration, not an unrestricted prompt-to-mesh service.

The manifest records the files inside the downloadable v1.0 ZIP; this landing-page README may be updated independently.

## Quick start

- For a ready-to-use starter: open models/Base.blend or import models/Base.vrm into a compatible tool.
- To customize: give this folder to your execution-capable AI agent. Ask it to read **source/AGENT.md** before changing anything.
- Try: "Make a cute toy-style female avatar with a dark plum bob, peach hoodie, cream trousers and ivory sneakers. Keep her round friendly face."
- Then: "Keep her face, hair and proportions. Change her outfit to deep teal overalls, dark trousers and round glasses; keep the ivory sneakers."
- The AI interprets your request; the builder exports new Blender and VRM files. The kit includes the original Artist and Host examples; the new demo's Mika, MikaRemix, Poppy and Nico are reproducible with the linked recipes, not static concept renders.

## Requirements
Blender 4.3.2 tested, Python 3, NumPy for validation. The free official VRM Add-on for Blender 4.10.8 archive is needed to build, export and independently validate VRM. Place the official release archive at dependencies/vrm.zip. SHA-256:
79fac6e19b618a53636e2a1c9b29c7ba4cb2f23fd0e1a12e7d3ce76226056f45

Official add-on: https://github.com/saturday06/VRM-Addon-for-Blender/releases/tag/v4.10.8 . Its separate license applies (MIT OR GPL-3.0-or-later). Not bundled. No new paid 3D generation API is required for the tested customization workflow; the AI agent you choose may have its own usage terms and costs.

## What is tested
Editable independent geometry, VRM 0.x export/reimport, 21 humanoid bones and 13 expression preset groups (including neutral, five vowel shapes, blinks and emotions). The Artist/Host example preserves 23 identity meshes and all 21 bone rest transforms after clothes/accessory/shoe changes. Each example was independently reimported and checked for 25 expression conditions and 10 sampled body poses; these are not exhaustive collision tests. The illustrated three-second arm/face motion is a Blender-rendered example. Warudo/OBS tracking, arbitrary garment fitting, finger rigging, unrestricted prompt-to-mesh, and ordinary chat-only execution are not verified.

## Reproducible command example

    python source/agent_edit.py recipes/Base.json recipes/01-request.txt recipes/01-patch.json my-artist.json
    blender -b -t 4 -noaudio --factory-startup --python-exit-code 1 -P source/build.py -- dependencies my-artist.json new_models
    python source/agent_edit.py my-artist.json recipes/02-request.txt recipes/02-patch.json my-host.json
    blender -b -t 4 -noaudio --factory-startup --python-exit-code 1 -P source/build.py -- dependencies my-host.json new_models
    python source/validate.py new_models/Artist.vrm new-artist-qa.json
    BLENDER_VRM_AUTOMATIC_LICENSE_CONFIRMATION=true blender -b -t 2 -noaudio --factory-startup --python-exit-code 1 -P source/verify_roundtrip.py -- dependencies new_models/Artist.vrm new-artist-roundtrip.json

The custom license may trigger the official VRM Add-on license confirmation dialog. Read LICENSE.md before confirming. The environment flag above is only for the supplied ToviForm models whose license you have accepted; never use it to skip third-party asset license review.

The request text is the original natural-language instruction; the execution-capable AI agent authors the structured patch and can extend geometry code. All three character files are separately editable; the examples are not the whole product.

## License
See LICENSE.md. Free personal and commercial creative use, modifications, and genuine customized derivative sharing at no charge with credit. Unmodified kit/model reuploads and resale are not permitted. This is not a CC or OSI-approved open-source license.

AI disclosure: procedural 3D geometry and documentation/code created with AI assistance and tested in Blender. No external character meshes, branded characters or AI-generated photographs included.
