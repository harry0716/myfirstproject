# Score Calculation Specification

## Attendance final definition

- `attendance_score` is the final attendance value used in score calculation.
- Current rule: `attendance_score = att_raw` (no additional transformation).

## Base score calculation

`base_score` must be calculated from `course_config` weights:

- `weight_exam`
- `weight_report`
- `weight_attendance`

The weight sum must be either `1.0` or `100` before score calculation.
