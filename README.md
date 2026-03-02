# Tubing Oxygen Permeability Calculator

Small Python CLI for estimating oxygen ingress through tubing walls from published material permeability ranges.

## What it does

Given tubing dimensions, liquid volume, and oxygen partial pressure differential, the script estimates oxygen ingress for several common tubing materials and reports the result as `ppb/day`.

The current material set includes:

- `EVOH`
- `PA6 (Nylon 6)`
- `PVC (flexible tubing)`
- `PA12 (Nylon 12)`
- `HDPE`
- `LLDPE`
- `LDPE`

## Requirements

- Python 3.9+

## Usage

Run with the built-in defaults:

```bash
python3 main.py
```

Override any input from the command line:

```bash
python3 main.py \
  --length-m 10 \
  --od-mm 9.5 \
  --id-mm 6.35 \
  --volume-l 30 \
  --delta-p-atm 0.21
```

Show available flags:

```bash
python3 main.py --help
```

## Default assumptions

- Tube length: `6.0 m`
- Outer diameter: `9.5 mm`
- Inner diameter: `6.35 mm`
- Liquid volume: `20.0 L`
- Oxygen partial pressure differential: `0.21 atm`

Permeability values are expressed in `cm^3*mm/(m^2*day*atm)` and use STP convention for gas volume.

## Notes

- Results are estimates and depend heavily on the permeability data source, tubing formulation, wall condition, and operating temperature.
- The script validates basic geometry and volume inputs before calculating.
