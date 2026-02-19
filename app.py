"""Simple UI for editing and saving course configuration."""

from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from course_config import validate_weight_sum


HTML_TEMPLATE = """
<!doctype html>
<html lang="zh-Hant">
  <head>
    <meta charset="utf-8">
    <title>Course Config</title>
  </head>
  <body>
    <h1>課程權重設定</h1>
    <form id="config-form">
      <label>Exam weight: <input id="weight_exam" type="number" step="0.01" required></label><br>
      <label>Report weight: <input id="weight_report" type="number" step="0.01" required></label><br>
      <label>Attendance weight: <input id="weight_attendance" type="number" step="0.01" required></label><br>
      <button type="submit">儲存</button>
    </form>
    <p id="message"></p>

    <script>
      const form = document.getElementById('config-form');
      const message = document.getElementById('message');

      function parseValue(id) {
        return Number(document.getElementById(id).value);
      }

      function validateWeightSumFrontend(weightExam, weightReport, weightAttendance) {
        const totalWeight = weightExam + weightReport + weightAttendance;
        const epsilon = 1e-9;
        return Math.abs(totalWeight - 1.0) <= epsilon || Math.abs(totalWeight - 100.0) <= epsilon;
      }

      form.addEventListener('submit', async (event) => {
        event.preventDefault();
        const payload = {
          weight_exam: parseValue('weight_exam'),
          weight_report: parseValue('weight_report'),
          weight_attendance: parseValue('weight_attendance'),
        };

        if (!validateWeightSumFrontend(payload.weight_exam, payload.weight_report, payload.weight_attendance)) {
          message.textContent = '前端檢查失敗：權重總和必須為 1.0 或 100。';
          return;
        }

        const response = await fetch('/save_config', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify(payload),
        });

        const data = await response.json();
        message.textContent = data.message;
      });
    </script>
  </body>
</html>
"""


class AppHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        if self.path != "/":
            self.send_error(HTTPStatus.NOT_FOUND, "Not Found")
            return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_TEMPLATE.encode("utf-8"))

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/save_config":
            self.send_error(HTTPStatus.NOT_FOUND, "Not Found")
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(content_length).decode("utf-8"))

        weight_exam = float(payload.get("weight_exam", 0.0))
        weight_report = float(payload.get("weight_report", 0.0))
        weight_attendance = float(payload.get("weight_attendance", 0.0))

        is_valid, error_message = validate_weight_sum(
            weight_exam,
            weight_report,
            weight_attendance,
        )

        if not is_valid:
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"message": f"後端檢查失敗：{error_message}"},
            )
            return

        self._send_json(HTTPStatus.OK, {"message": "儲存成功。"})

    def _send_json(self, status_code: int, data: dict[str, str]) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


def run_server(host: str = "0.0.0.0", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), AppHandler)
    server.serve_forever()


if __name__ == "__main__":
    run_server()
