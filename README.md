# Pulse

A tiny gadget that keeps you showing as active in your chat apps. It clips onto the side of your keyboard and taps a key every 1, 2, 3, 5 or 10 minutes. One AA battery, no code.

![Pulse](images/pulse.png)

## How it works

1. **Clip it on.** It bites the side of the keyboard. A thin tongue slides underneath, so the keyboard's weight holds it.
2. **Turn the dial.** 1, 2, 3, 5 or 10 minutes. **0 is off.** To change the time, pass through 0.
3. **It taps.** A timer chip runs a small motor that turns a cam once, and a soft tip presses the key.

![Inside](images/inside.png)

## 1. Print

Download these 3 files and print each one. They're ready to go: no supports, no setup.

| File | Filament |
|---|---|
| [1_grey_PETG.stl](https://github.com/hadarrot/pulse/raw/main/print/1_grey_PETG.stl) | Dark grey PETG |
| [2_blue_PETG.stl](https://github.com/hadarrot/pulse/raw/main/print/2_blue_PETG.stl) | Blue PETG |
| [3_soft_TPU.stl](https://github.com/hadarrot/pulse/raw/main/print/3_soft_TPU.stl) | TPU (any colour) |

Settings: 0.2 mm layers, 3 walls, 20% infill. About 50 g and 3 to 4 hours in total.

The grey file includes two clip sizes (thin and thick) and three plunger lengths. That's on purpose: the one that fits best gets used.

![Parts](images/parts.png)

## 2. Buy

- Adafruit TPL5110 Low Power Timer breakout
- Pololu U1V11F3 3.3 V step-up regulator
- N20 gear motor, 3 V, 100 rpm, 3 mm D shaft
- KW10-type lever micro switch with COM, NO and NC tabs
- Mini rotary switch, 2 poles × 6 positions, 16 mm body, 6 mm shaft
- 1% resistors: 22.1k, 29.4k, 34.8k, 42.2k, 54.9k, plus two 100k
- AO3400 MOSFET, 1N5819 diode, 470 µF and 2.2 µF capacitors
- 1×AA holder with wires (up to 58 × 17 mm) and an AA battery
- Small perfboard, 3 × M2×10 self-tapping screws, thin wire, solder, super glue

## 3. Wire

- **Power and off:** AA + to the common pin of dial pole A. Join pole A's positions 1–5 and wire them to the booster's VIN. Leave position 0 empty, so 0 cuts the battery. AA − to GND. Booster VOUT is the 3.3 V line, with 470 µF across 3.3 V and GND.
- **Timer:** VDD to 3.3 V, GND to GND. Cut the trace on the back that connects its built-in knob. Delay pad to the common pin of dial pole B.
- **Times:** from dial pole B, positions 1–5, one resistor each to GND: 22.1k (1 min), 29.4k (2 min), 34.8k (3 min), 42.2k (5 min), 54.9k (the "10" setting, which really taps every 9 min).
- **Motor:** motor + to 3.3 V, motor − to MOSFET drain, source to GND. Timer DRV to the gate, plus 100k from gate to GND. Diode across the motor, stripe toward +.
- **Stop switch:** COM to motor −, NC to GND. It keeps the motor running until the cam's bump comes back up, so each run is exactly one turn.
- **Done:** timer DRV to DONE through 100k, and 2.2 µF from DONE to GND.

## 4. Assemble

1. Pick the clip that fits your keyboard (thin for laptops like a MacBook Air, thick for laptops like a MacBook Pro). Glue it under the base, centered, with its back end flush with the back of the base.
2. Glue the AA holder into its cradle. Drop the plunger into its tube from above, then push the soft tip on from below.
3. Press the cam onto the motor shaft and push the motor up into the clamp inside the lid. Glue the stop switch into its pocket so it clicks when the cam's bump points up. Bend its lever a little if needed.
4. Put the dial switch through the lid and tighten its nut. Turn it to off and press the dial on, pointing at the first mark. Glue the blue strips into the side grooves.
5. Solder as above, lay the boards on top of the battery holder, and close the lid with 3 screws from below.
6. Clip it on and set the dial to 1. If the key doesn't click, use the long plunger. If Pulse lifts, use the short one.

## Sizes

![Dimensions](images/dimensions.png)

## Change the clip for your keyboard

The clip depends on two measurements: the height from the desk to the top of the keyboard surface, and the distance from the side of the keyboard to the spot to tap. Set `DECK_H` and `REACH` in [`cad/pulse_model.py`](cad/pulse_model.py), then run:

```
pip install -r cad/requirements.txt
python cad/pulse_model.py
```
