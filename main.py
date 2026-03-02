from __future__ import annotations

import argparse
import math
from dataclasses import dataclass


CM3_PER_MOL_STP = 22414
MOLAR_MASS_O2 = 32.0

# Permeability values in cm^3*mm/(m^2*day*atm).
DEFAULT_MATERIALS = {
    "EVOH": (0.2, 2),
    "PA6 (Nylon 6)": (15, 40),
    "PVC (flexible tubing)": (40, 150),
    "PA12 (Nylon 12)": (80, 250),
    "HDPE": (200, 450),
    "LLDPE": (600, 1200),
    "LDPE": (800, 2000),
}


@dataclass(frozen=True)
class TubeConfig:
    length_m: float = 6.0
    od_mm: float = 9.5
    id_mm: float = 6.35
    volume_l: float = 20.0
    delta_p_atm: float = 0.21

    def validate(self) -> None:
        if self.length_m <= 0:
            raise ValueError("Tube length must be greater than zero.")
        if self.od_mm <= 0 or self.id_mm <= 0:
            raise ValueError("Tube diameters must be greater than zero.")
        if self.od_mm <= self.id_mm:
            raise ValueError("Outer diameter must be larger than inner diameter.")
        if self.volume_l <= 0:
            raise ValueError("Liquid volume must be greater than zero.")
        if self.delta_p_atm <= 0:
            raise ValueError("Pressure differential must be greater than zero.")

    @property
    def wall_thickness_mm(self) -> float:
        return (self.od_mm - self.id_mm) / 2

    @property
    def logarithmic_mean_area_m2(self) -> float:
        od_m = self.od_mm / 1000
        id_m = self.id_mm / 1000
        outer_radius_m = od_m / 2
        inner_radius_m = id_m / 2
        return (
            2
            * math.pi
            * self.length_m
            * (outer_radius_m - inner_radius_m)
            / math.log(outer_radius_m / inner_radius_m)
        )


@dataclass(frozen=True)
class IngressResult:
    cm3_per_day: float
    ug_per_day: float
    ppb_per_day: float


def oxygen_ingress(config: TubeConfig, permeability: float) -> IngressResult:
    cm3_per_day = (
        permeability
        * config.logarithmic_mean_area_m2
        * config.delta_p_atm
        / config.wall_thickness_mm
    )
    mol_per_day = cm3_per_day / CM3_PER_MOL_STP
    grams_per_day = mol_per_day * MOLAR_MASS_O2
    ug_per_day = grams_per_day * 1e6
    ppb_per_day = ug_per_day / config.volume_l
    return IngressResult(
        cm3_per_day=cm3_per_day,
        ug_per_day=ug_per_day,
        ppb_per_day=ppb_per_day,
    )


def format_ppb(value: float) -> str:
    return f"{value:.1f}" if value < 10 else f"{value:.0f}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Estimate oxygen ingress through flexible tubing."
    )
    parser.add_argument("--length-m", type=float, default=TubeConfig.length_m)
    parser.add_argument("--od-mm", type=float, default=TubeConfig.od_mm)
    parser.add_argument("--id-mm", type=float, default=TubeConfig.id_mm)
    parser.add_argument("--volume-l", type=float, default=TubeConfig.volume_l)
    parser.add_argument(
        "--delta-p-atm",
        type=float,
        default=TubeConfig.delta_p_atm,
        help="Oxygen partial pressure difference in atm.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    config = TubeConfig(
        length_m=args.length_m,
        od_mm=args.od_mm,
        id_mm=args.id_mm,
        volume_l=args.volume_l,
        delta_p_atm=args.delta_p_atm,
    )
    try:
        config.validate()
    except ValueError as exc:
        parser.error(str(exc))

    print(
        "Tube: "
        f"{config.length_m:.1f} m, "
        f"OD {config.od_mm:.2f} mm, "
        f"ID {config.id_mm:.2f} mm, "
        f"{config.volume_l:.1f} L"
    )
    print()
    print("O2 ingress (ppb/day):")
    for material, (min_perm, max_perm) in DEFAULT_MATERIALS.items():
        min_result = oxygen_ingress(config, min_perm)
        max_result = oxygen_ingress(config, max_perm)
        print(
            f"  {material}: "
            f"{format_ppb(min_result.ppb_per_day)}"
            f" -> "
            f"{format_ppb(max_result.ppb_per_day)}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
