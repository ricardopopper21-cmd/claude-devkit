---
name: video-code-stack
description: Build low-token, code-driven 3D models, skeletal rigs, motion graphics, and edited MP4 videos using Sculta, Blender headless rigging, HyperFrames, Three.js, FFmpeg, yt-dlp, and Whisper.
---

# Code-First 3D & Video Stack

Write 3D assets, rigs, and edits as compact code instead of large binary dumps to cut token usage and stay deterministic.

## Pipeline
1. **Analyze a reference video (optional Style-DNA)**:
   ```bash
   hyperframes measure reference.mp4
   ```
2. **Generate 3D meshes as code (`Sculta-Pipe` -> `.glb` in ~15ms, zero GPU)**:
   ```bash
   npx -y sculta-3d eval --scene --critique --out asset.glb --render preview.png --view quad asset.sculta
   ```
3. **Auto-rig & bake skeletal animations (Blender headless `bpy`)**:
   - Name character parts `head`, `torso`, `arm_l`, `arm_r`, `leg_l`, `leg_r` in `.sculta`.
   - Bind to a humanoid armature and export rigged `.glb` with embedded `AnimationClip`s (`idle`, `walk`, `sprint`, `attack`, `float`).
   - Load into Three.js or HyperFrames via `GLTFLoader` + `THREE.AnimationMixer`.
4. **Render code-to-video compositions**:
   - HTML/CSS/GSAP/Three.js motion graphics & Shorts: `npx hyperframes render`
   - Local FFmpeg editing, reframing, loudness (`-14 LUFS`), and platform exports: `npx ffmpeg-skill`
5. **Verify visually**: Always inspect a 4-view Sculta PNG (`--view quad`) and a 16-frame contact sheet from the final encoded MP4 before delivery.
