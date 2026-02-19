"""Score calculation services."""

from __future__ import annotations

from dataclasses import asdict

from course_config import CourseConfig, validate_weight_sum


class ScoreCalculationError(ValueError):
    """Raised when score calculation inputs are invalid."""


def calculate_base_score(
    exam_score: float,
    report_score: float,
    att_raw: float,
    course_config: CourseConfig,
) -> dict[str, float]:
    """Calculate score details using configured weights.

    Attendance final definition:
    - attendance_score = att_raw
    """
    is_weight_valid, error_message = validate_weight_sum(
        course_config.weight_exam,
        course_config.weight_report,
        course_config.weight_attendance,
    )
    if not is_weight_valid:
        raise ScoreCalculationError(error_message)

    # 明確定義中間變數，避免同義不同名。
    exam_component_score = exam_score
    report_component_score = report_score
    attendance_score = att_raw

    normalized_weight_exam, normalized_weight_report, normalized_weight_attendance = (
        course_config.normalized_weights()
    )

    weighted_exam_score = exam_component_score * normalized_weight_exam
    weighted_report_score = report_component_score * normalized_weight_report
    weighted_attendance_score = attendance_score * normalized_weight_attendance

    base_score = weighted_exam_score + weighted_report_score + weighted_attendance_score

    return {
        "exam_component_score": exam_component_score,
        "report_component_score": report_component_score,
        "attendance_score": attendance_score,
        "weighted_exam_score": weighted_exam_score,
        "weighted_report_score": weighted_report_score,
        "weighted_attendance_score": weighted_attendance_score,
        "base_score": base_score,
        "course_config": asdict(course_config),
    }
