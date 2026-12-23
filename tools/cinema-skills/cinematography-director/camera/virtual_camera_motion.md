# Virtual camera motion - how a moving camera FEELS (D04b)

`camera/movement_and_zoom.md` decides WHICH move and WHY (motivation gate). This file decides HOW the move behaves in a virtual camera (Blender, Unreal, Unity, 2D motion graphics, previs): its curve, weight, speed, lag, shake, rig and the math. A virtual camera has no mass, no operator and no rails, so every one of those qualities must be designed. A camera with no designed weight reads as "computer camera".

Sources: S44-S45 pan speed; S46-S47 follow/framing and blends (Unity Cinemachine); S48 shake (Eiserloh, GDC 2016); S49-S51 rigs (Blender, Unreal); S52 drone vocabulary; S54 motion match. Entries marked "craft convention" are standard animation/previs practice, not one source. Numbers marked "start value" are a first setting to tune by looking at frames, not laws.

## 1. Pick a camera BODY first (weight class)
Before keyframes, name the imagined physical camera. It sets every curve below. Keep one body per sequence unless the story changes.

| Body | Feels like | Ease | Overshoot | Lag behind subject | Shake |
|---|---|---|---|---|---|
| Tripod / fluid head | authority, calm, explainer | ease in-out, long | none | n/a | none |
| Dolly / slider / rail | designed, smooth, premium | ease in-out, symmetric | none | none (pre-planned) | none |
| Crane / jib / Technocrane | grand, orienting | slow start, long ease-out (arm mass) | small settle at the end | small | none |
| Steadicam / gimbal | floating presence | soft ease, slight drift | gentle (1-3 %) | 0.2-0.5 s start value | very low, slow sway |
| Handheld | truth, urgency, subjective | none / organic | yes, operator corrects | 0.1-0.3 s start value | low-mid, layered noise |
| Drone | aerial, scale, freedom | long eases, banked turns | small | yes | low wind drift |
| FPV drone | speed, thrill, impossible path | fast, banked, rolls into turns | yes | yes | mid, high-frequency |
| Mo-co (motion control) / "virtual" | precise, product, VFX | exact curves, can be linear-in-the-middle | none | none | none |

Rule: a calm explainer uses tripod or dolly bodies only. Handheld and FPV need a SUBJECTIVE or EXPRESSIVE motivation (`movement_and_zoom.md` §1).

## 2. Motion curves (easing)
- Never start or stop a camera at full speed from zero (linear key) unless the body is handheld or the cut hides the start. A linear start reads as a mechanical jolt. Unity documents linear blends as "mechanical-looking" (S47).
- **Ease in-out (S-curve)**: default for designed moves (dolly, slider, crane). GSAP `sine.inOut` / `power2.inOut`; Blender `SINE` or `BEZIER` + `EASE_IN_OUT`.
- **Ease-out only** (fast start, soft land): a move that starts ON a cut or on an impact - the energy carries in from the previous shot. GSAP `power3.out`.
- **Ease-in only** (soft start, fast end): a move that ends ON a cut (the cut catches the speed). Use it for "camera rushes towards ... cut".
- **Constant speed in the middle**: long tracking and drone moves. Ease the first and last 15-25 % of the duration only (start value), keep the middle linear so the speed reads as steady travel.
- **Asymmetric weight**: heavy bodies (crane, drone) take longer to stop than to start (ease-out 1.5-2x the ease-in, start value).
- Rotation and position share ONE timing curve when they belong to one move; two different curves make the camera "swim".

## 3. Overshoot and settle
- What: the camera passes the target framing by a small amount and returns. Effect: weight, a human or a spring holding the camera.
- Use when: gimbal, handheld, crane end-frames, energetic 2D motion graphics landings. Avoid when: tripod/dolly bodies; on text cards (the text must be still on arrival); calm explainers.
- Amount: 1-3 % of the framing change for real-camera bodies; 3-8 % only for a playful 2D style (start values). One overshoot, then settle within 0.3-0.6 s. More than one bounce reads as a cartoon spring.
- Execution: Blender - add a key past the target and a settle key, or the `BACK` interpolation; GSAP `back.out(1.2)` (low values) or `elastic` only for comedy.

## 4. Follow behaviour: dead zone, soft zone, damping, lookahead
A virtual follow camera must not glue the subject to one pixel. Unity Cinemachine documents the model (S46):
- **Dead zone**: a box in the frame where the subject can move with NO camera reaction. Effect: a calm frame; the subject's motion is visible.
- **Soft zone**: outside the dead zone, the camera corrects back towards it with **damping** (seconds to catch up). Larger damping = heavier camera; Unity calls this the lag a real operator has with a heavy camera.
- **Hard limit**: the subject never leaves this box (outside the soft zone).
- **Lookahead**: aim at where the subject WILL be (0.2-0.5 s ahead, start value). This gives lead room automatically (`composition/frame_design.md`, lead room). Add smoothing, or the camera twitches on every step.
- **Bias**: put the dead zone off-centre so the subject sits on a third with the room in front of it.

Start values for a walking subject, 24-30 fps: dead zone 10-20 % of the frame width; damping 0.3-0.8 s (gimbal) or 0.1-0.3 s (handheld); lookahead 0.3 s, ignore vertical lookahead for walking (stops the camera bobbing with steps).

Blender has no follow solver: fake it by (a) a target empty that follows the subject with smoothed keys (Smooth / Gaussian smooth the F-curves, or bake + `Euler filter`), (b) the camera on a Damped Track to that empty, NOT to the subject. The empty is the operator's intention; the subject can wander inside the frame.

## 5. Speed limits (strobing and judder)
- **7-second rule**: at 24 fps with a 180° shutter, a pan should not move faster than one full image width every 7 seconds (RED, S44; Sony gives the same 7 s, S45). It is a guideline, not a hard limit: faster pans judder more. Near objects cross faster than the background, so judge by the fastest thing the viewer looks at.
- At 50/60 fps the limit relaxes roughly in proportion to the frame rate (craft convention; check frames). The project frame rate is fixed by the mode (for example 60 fps for the KG film); state it.
- Motion blur hides judder: a virtual camera renders NO blur unless you enable it (Blender Render > Motion Blur, 0.5 frames = 180°). Without blur, any fast virtual move strobes. Rule: blur ON for every moving shot in 3D renders; in 2D, add directional blur only during fast moves.
- Fast moves faster than the limit are allowed only as whip pans or crash moves, which use blur as the effect and last < 0.5 s.
- Screen speed check for a planned move: screen widths per second = (angle turned / horizontal FOV) / duration. Keep it <= 1/7 per second at 24 fps for a smooth pan.

## 6. Camera shake (designed, never random)
Model (Eiserloh, GDC 2016, S48; widely re-implemented in Bevy, Godot, Unity):
- Keep a **trauma** value 0-1. Events add trauma (an explosion +0.6, a footstep +0.05). Trauma decays linearly over time (for example -1.0 per second).
- Visible shake = **trauma² (or ³)** x max offset. Small events barely register; big events hit hard and fall off fast.
- Drive offsets with **smooth noise** (Perlin/OpenSimplex), never `random()` per frame. Random per frame is a vibrating, cheap look.
- Shake **rotation** more than position for a camera far from the subject (rotation reads as the operator); shake **position** for a close camera (a body bump). Roll shake is small (about 1/3 of pitch/yaw).

Shake profiles (start values, 24-30 fps; tune by eye):
| Profile | Frequency | Amplitude (rotation) | Notes |
|---|---|---|---|
| Steadicam sway | 0.2-0.5 Hz | 0.1-0.3° | almost subliminal, gives life to a still render |
| Handheld calm | 0.5-1.5 Hz + small 4-8 Hz layer | 0.3-0.8° | two noise layers: body sway + hand tremor |
| Handheld urgent / running | 1.5-3 Hz (step rate) + 8-12 Hz | 1-3° | vertical bob on the step rate |
| Vehicle / engine | 10-25 Hz | 0.1-0.3° | high frequency, low amplitude, constant |
| Impact | trauma pulse, decays 0.3-0.8 s | 2-6° peak | trauma² curve; no shake before the impact frame |
| Earthquake / rumble | 2-6 Hz | 1-2°, slow ramp | ramp up and down; avoid on text |

Rules: no shake while text is on screen; no shake in M06 explainers except a single impact beat with a reason; never shake every axis with the same noise seed.

Blender: F-curve Noise modifier on rotation channels. `Scale` = period in frames (fps / Hz; 30-60 frames for a slow sway at 30 fps), `Strength` ≈ peak-to-peak amplitude in radians (0.01 ≈ ±0.3°), different `Phase`/offset per axis, `Influence` keyed for the trauma envelope. Use restricted frame range with blend in/out for impacts.

## 7. Rigs (build the move like real equipment)
A virtual camera on a rig moves with believable arcs and is easier to edit than raw keys on the camera.

- **Two-empty rig (aim + body)**: `CAM_body` (location, parented to rig parts) + `CAM_aim` empty; camera has Track To / Damped Track to `CAM_aim`. Animate where the camera IS and what it LOOKS AT separately. Default for most Blender shots.
- **Orbit rig**: empty at the subject, camera parented with an offset; rotate the empty Z. Change radius = dolly in/out during the orbit. Add a Track To to keep framing exact.
- **Crane rig**: base -> arm pivot (pitch/yaw) -> arm length -> camera head. Moving the arm gives a real arc in height and distance together. Blender's bundled **Add Camera Rigs** extension adds Dolly, Crane (extra Arm Height and Arm Length bones) and 2D rigs (S49); enable "Auto Run Python Scripts" if the aim does not track. Unreal: Camera Rig Crane (Crane Pitch, Crane Yaw, arm length) and Camera Rig Rail (spline track, "Current Position on Rail" 0-1 keyed in Sequencer); a rail can carry a crane for a dolly + crane move (S51).
- **Path / rail**: Follow Path constraint on a curve; timing comes from the curve's Path Animation frames and the constraint offset (S50). Use the "Fixed position" offset keyed 0-1 with an ease curve for control. Combine with a tracking constraint to aim; use Locked Track with an up-target to control roll on flying paths (S50).
- **Target hand-off**: two tracking constraints on the camera (or on the aim empty), key their influence 1->0 and 0->1 over 0.5-1.5 s. Watch for flips; key an up-vector or use Damped Track (S50, user reports).
- **Physical cam rig (2D)**: world group with scale = zoom, translate = truck/pedestal, rotate = roll (`adapters/motion_graphics_2d.md`).

## 8. Virtual-camera move vocabulary (beyond the base list)
Each still needs a motivation from `movement_and_zoom.md` §1.

**Drone vocabulary (real drones and virtual aerials, S52)**
| Move | What | Motivation | Note |
|---|---|---|---|
| Fly-over / crane reveal | low over a foreground edge, rise and tilt to reveal the place | REVEAL, ORIENT | the foreground hide makes the reveal |
| Dronie (pull-back rise) | start close on a person, fly back and up together | WITHDRAW, REVEAL | ending or "small in a big world" |
| Top-down (nadir) | straight down, optionally rotating or rising | ORIENT, pattern | you cannot see where you fly; slow |
| Aerial pedestal | straight up/down, camera fixed | REVEAL scale | buildings, mountains, freedom |
| Strafe | sideways flight along a feature | FOLLOW, REVEAL | stands out because most aerials go forward/back |
| Aerial orbit / parallax orbit | circle a point at a fixed radius; parallax version keeps a near object in the foreground | RELATE, hero | parallax orbit gives the strongest depth |
| Tilt-down reveal | fly forward with the camera looking down, tilt up to the horizon | REVEAL | landing a sequence |
| Fly-through / FPV | through a gap, door, window or crowd at speed | SUBJECTIVE, EXPRESSIVE | needs banked turns, motion blur, a clear path |

**Virtual-only moves (impossible for a real camera)**

### Fly-through object
What: the camera passes through a wall, a screen, a keyhole, or a chip into the circuit. Effect: going "inside" an idea, one level deeper.
Use when: the story moves from the device to the data, from the outside to the mechanism (M06). Avoid when: no new level follows; more than twice per video. Execution: hide the pass-through with a dark frame or a match of shapes; motion blur on. Move name `fly_through`. Source: craft convention.

### Infinite zoom (scale journey)
What: one continuous zoom across scale levels (galaxy -> city -> desk -> cell). Effect: the relation of scales becomes one idea.
Use when: the point IS the scale relation. Avoid when: more than once per video; the levels have no link. Execution: nested scenes with matched positions; in 2D, stack layers and crossfade at the matched scale. Move name `infinite_zoom`. Source: craft convention.

### Time-freeze orbit
What: the camera orbits around a frozen moment. Effect: the moment is examined from all sides.
Use when: a key frame of a process or an impact must be studied. Avoid when: there is nothing new from the other sides. Source: craft convention.

### Camera projection (2.5D)
What: project a photo onto simple geometry and move a camera a SHORT way inside it. Effect: a real archive photo gains true depth.
Use when: archive photos of rooms or streets (better than flat layer parallax). Avoid when: large angles (the projection breaks), or faces close to camera. Execution: match the camera to the photo first (fSpy or manual focal match). Source: craft convention.

### Scale change (miniature / macro world)
What: the camera "shrinks" - very close, wide FOV, shallow DOF at small focus distances. Effect: a tiny world the viewer enters.
Use when: inside a device, on a desk, a model city. Avoid when: real scale matters for the facts. Execution: set DOF for the new scale (miniature look = shallow DOF). Source: craft convention.

## 9. Moves across cuts and blends between cameras
- **Direction continuity**: a camera moving left, then a cut to a camera moving right reads as a collision. Keep the same screen direction across a cut unless the reversal is the meaning (craft convention; motion match, S54).
- **Speed match**: when cutting moving-to-moving, keep the screen speed close (within ~30 %, start value) so the motion carries through the cut.
- **Moving-to-static**: land the move (ease-out + designed end frame) before the cut, OR cut during the move into a static shot on a strong action. Never cut a move in its acceleration phase without a reason.
- **Match move transition**: end a move on a shape or a colour field, start the next shot on the same shape moving the same way (whip, push into black, pass behind a pillar). Hide the cut inside the frame that covers the screen.
- **Camera blends (virtual cut vs morph)**: a game-engine "blend" moves ONE camera from shot A to shot B (Cinemachine styles: Cut, Ease In Out (default S-curve), Ease In, Ease Out, Hard In, Hard Out, Linear, Custom; S47). Use a blend only when the travel between the two views has meaning (we see the path); otherwise cut. A blend through a wall or past the subject's face is a mistake - check the path.

## 10. Framing more than one subject (group framing)
- Fit the bounding box of all subjects plus a margin (10-20 % each side, start value). Change it by **dolly** first (keeps perspective consistent), by zoom only for a documentary gaze.
- Distance to fit width W with horizontal FOV h: `d = (W/2) / tan(h/2)`.
- When subjects separate a lot, prefer a cut to two singles over a fast pull-out.

## 11. Camera math (use real numbers)
- Horizontal FOV: `h = 2 * atan(sensor_width / (2 * f))`. 36 mm sensor: 24 mm ≈ 74°, 35 mm ≈ 54°, 50 mm ≈ 40°, 85 mm ≈ 24°.
- 9:16 vertical: in Blender set `sensor_fit = 'VERTICAL'` or think in vertical FOV; a 50 mm on a 36 mm sensor fitted to the HEIGHT gives a much narrower horizontal view than in 16:9. State which axis the sensor fits.
- Dolly zoom: keep subject width constant: `f / d = constant` (f focal length, d distance). Example: 35 mm at 2 m -> 70 mm at 4 m.
- Parallax: screen shift of a layer ∝ camera move / layer depth. A layer at twice the distance moves half as much. 2D multiplane: layer speed = camera speed x (reference depth / layer depth).
- Push-in amount: subject size grows by `d0 / d1`. A 10 % size change = move 9 % of the distance closer.
- Angular speed of a pan: degrees per second = (h x screen widths per second). See §5.
- Focus during a dolly: keep `focus_distance` = camera-to-subject distance every frame (use a Focus Object, not keys, when the camera moves).

## 12. Virtual-camera mistakes (audit list)
- Linear keys on a designed move (mechanical start/stop).
- Camera glued to the subject (no dead zone): the background swims and the subject never moves in frame.
- Random per-frame jitter used as "handheld".
- Fast move with motion blur OFF (strobing).
- Two curves for one move (rotation and position not in sync - the camera "swims").
- A blend or path that passes through geometry or the subject's head.
- Orbit with the Track To on the subject's feet or origin, not the eyes (framing drifts).
- Every shot moving: no static frame to rest the eye (`movement_and_zoom.md` §2).
- Perfect mathematical moves on a story that wants a human operator (use a body with lag and settle).
- 2D scale called a dolly (`adapters/motion_graphics_2d.md`).

## 13. Blueprint fields for virtual moves
Add these to a shot blueprint camera event when the target is virtual (all optional, free text in `timeline.json` events):
`body` (tripod | dolly | crane | gimbal | handheld | drone | fpv | moco), `ease` (named curve), `overshoot_pct`, `settle_s`, `follow` ({dead_zone_pct, damping_s, lookahead_s}), `shake` ({profile, hz, deg, trauma_events}), `rig` (two_empty | orbit | crane | path | add_camera_rigs | ue_rail | ue_crane), `motion_blur` (shutter fraction).
