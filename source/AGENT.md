# ToviForm agent interface — use ordinary language
Read ../README.md and ../LICENSE.md. Users want their own avatar, not a preset list.
1. Interpret the user's prompt. Inspect modular_spec.py, modules.py and personal_styles.py; pick a valid shape and palette or add an original geometry module for a genuinely new requested shape. Do not silently substitute a different appearance. Avoid third-party meshes without verified rights.
2. Create a new validated recipe patch and record the natural-language request. agent_edit.py deterministically merges partial edits. It does not call an LLM: the execution-capable agent interprets the prompt. Preserve unchanged face, hairstyle, proportions and rig when asked.
3. Run the build into a fresh folder. Run validate.py and verify_roundtrip.py. For identity-preserving edits, use verify_identity.py on the two real VRMs. Render front, three-quarter, rear and expression/pose views; inspect for visible issues.
4. Return clearly named .blend/.vrm, previews, instructions and limitations. Never claim unsupported real-time tracking or unrestricted arbitrary modeling. Preserve all user originals.
You may directly edit the editable Blender meshes, but verify weights, morphs and export afterward. Follow the kit license and any user's separate permissions.
