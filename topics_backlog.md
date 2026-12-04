# MAE Academy — Reel Topics Backlog

Format: Instagram Reels, 9:16 (1080×1920), 15–45 s, animated explainer (Manim-style math/diagram animation),
mascot **MAE**, English on-screen text, one idea per Reel, strong 1-second hook, one clear takeaway.

## Guidelines for generating fresh ideas
1. **One concept, one visual payoff.** The core idea must be understandable from the animation alone.
2. **Hook first**: a counter-intuitive claim, a "why does X happen?", or a 1-line surprising result.
3. **Correct math is non-negotiable**: give exact equations/values in the brief; no hand-waved numbers.
4. **Never repeat**: check `published_history.json`; a reworded title of the same concept is a duplicate.
5. **Rotate domains** — don't pick the same domain as the last 2 published Reels.
6. **Visual-first topics win**: root locus migrating, step responses morphing with gain, waveforms, phasors, flux, gears, pneumatic strokes.
7. **Safe-zone aware**: keep key content out of top 14 %, bottom 35 %, right 12 % of the frame.
8. **Beginner-to-intermediate depth**, assuming an engineering-student audience.
9. If the backlog is exhausted, invent new topics in the same domains below (e.g. adjacent concepts, "common mistake" and "intuition behind formula" angles).

## Backlog (unchecked = available)

### Control systems
- [ ] Why a PID's derivative term "predicts the future"
- [ ] Root locus: what happens to the poles as gain K increases
- [ ] Damping ratio ζ — how overshoot changes from ζ = 0.1 to 1.2
- [ ] Steady-state error and system type (Type 0, 1, 2) in one picture
- [ ] Integral windup — why the output keeps rising after saturation
- [ ] Transfer function vs. state-space: same system, two views
- [ ] Why right-half-plane poles mean instability
- [ ] Rise time vs. bandwidth rule of thumb (t_r ≈ 0.35 / BW)
- [ ] Ziegler–Nichols tuning in 30 seconds
- [ ] Gain margin and phase margin on a Bode plot

### Power electronics
- [ ] Buck converter: why Vout = D·Vin
- [ ] Boost converter: how a switch makes voltage go up
- [ ] Why a diode bridge turns AC into pulsating DC
- [ ] PWM: duty cycle as an "average voltage" knob
- [ ] Inductor volt-second balance explained visually
- [ ] Thyristor firing angle and output voltage

### Electrical drives & machines
- [ ] Why a DC motor's back-EMF limits its speed
- [ ] How a rotating magnetic field is made by 3 phases
- [ ] Induction motor slip — why the rotor never catches up
- [ ] Torque–speed curve of a DC shunt motor
- [ ] Stepper motor full-step vs. half-step sequence

### Embedded, PLC & pneumatics
- [ ] 8086: how MOV, ADD and flags change step by step
- [ ] Ladder logic: the seal-in (latch) circuit
- [ ] Single-acting vs. double-acting pneumatic cylinder
- [ ] On-delay vs. off-delay timer in a PLC
- [ ] Binary, hex and two's complement in 20 seconds

### Sensors & instrumentation
- [ ] How a strain gauge + Wheatstone bridge measures force
- [ ] LVDT: why the output voltage flips phase at the null point
- [ ] Thermocouple: the Seebeck effect in one animation
- [ ] Capacitive vs. inductive proximity sensors

### Math & signals
- [ ] Fourier series: building a square wave from sine waves
- [ ] Convolution as "flip, slide, multiply, sum"
- [ ] Euler's formula e^{jθ} as a rotating phasor
- [ ] Laplace transform: why s = σ + jω
- [ ] Why the derivative of sin(x) is cos(x) (unit-circle view)
- [ ] Nyquist sampling theorem and aliasing
