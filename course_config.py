"""Course configuration and validation helpers."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class CourseConfig:
    """Course score weight configuration."""

    weight_exam: float
    weight_report: float
    weight_attendance: float

    def normalized_weights(self) -> tuple[float, float, float]:
        """Return normalized weights in [0, 1]."""
        total = self.weight_exam + self.weight_report + self.weight_attendance
        if abs(total - 100.0) <= 1e-9:
            return (
                self.weight_exam / 100.0,
                self.weight_report / 100.0,
                self.weight_attendance / 100.0,
            )
        return self.weight_exam, self.weight_report, self.weight_attendance


def validate_weight_sum(weight_exam: float, weight_report: float, weight_attendance: float) -> tuple[bool, str]:
    """Validate that the three weights sum to either 1.0 or 100."""
    total_weight = weight_exam + weight_report + weight_attendance
    epsilon = 1e-9

    if abs(total_weight - 1.0) <= epsilon:
        return True, ""
    if abs(total_weight - 100.0) <= epsilon:
        return True, ""

    return False, (
        "權重總和必須為 1.0 或 100，"
        f"目前總和為 {total_weight:.6g}。"
    )
