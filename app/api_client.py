"""Cliente HTTP hacia la API de NominaFlex.

La WebApp nunca toca la base de la API: todo pasa por aquí. Solo depende de
`requests`, así que se puede probar de forma aislada.
"""
import requests


class ApiError(Exception):
    def __init__(self, status: int, detail: str) -> None:
        super().__init__(detail)
        self.status = status
        self.detail = detail


class ApiUnavailable(ApiError):
    def __init__(self) -> None:
        super().__init__(503, "No se pudo conectar con el servicio de la API. Intente de nuevo en unos segundos.")


def _detail(response: requests.Response) -> str:
    """Convierte el cuerpo de error de la API en un texto legible."""
    try:
        detail = response.json().get("detail")
    except ValueError:
        detail = None
    if isinstance(detail, list):  # 422 de Pydantic
        parts = []
        for item in detail:
            field = ".".join(str(p) for p in item.get("loc", []) if p != "body")
            parts.append(f"{field}: {item.get('msg', 'valor inválido')}" if field else item.get("msg", "valor inválido"))
        return "; ".join(parts)
    return detail or f"Error {response.status_code} de la API"


class ApiClient:
    def __init__(self, base_url: str, service_key: str, timeout: float = 15.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.service_key = service_key
        self.timeout = timeout

    def _call(self, method: str, path: str, token: str | None = None, headers: dict | None = None, **kwargs):
        hdrs = dict(headers or {})
        if token:
            hdrs["Authorization"] = f"Bearer {token}"
        try:
            response = requests.request(
                method, f"{self.base_url}{path}", headers=hdrs, timeout=self.timeout, **kwargs
            )
        except requests.RequestException:
            raise ApiUnavailable()
        if response.status_code >= 400:
            raise ApiError(response.status_code, _detail(response))
        return response.json()

    # --- autenticación (servicio a servicio) ---
    def get_token(self, user_id: int, username: str, level: str) -> str:
        data = self._call(
            "POST",
            "/auth/token",
            headers={"X-Service-Key": self.service_key},
            json={"user_id": user_id, "username": username, "level": level},
        )
        return data["access_token"]

    # --- empleados ---
    def employees(self, token, q=None, only_active=False):
        params = {"only_active": "true" if only_active else "false"}
        if q:
            params["q"] = q
        return self._call("GET", "/employees", token, params=params)

    def employee(self, token, employee_id):
        return self._call("GET", f"/employees/{employee_id}", token)

    def create_employee(self, token, payload):
        return self._call("POST", "/employees", token, json=payload)

    def update_employee(self, token, employee_id, payload):
        return self._call("PUT", f"/employees/{employee_id}", token, json=payload)

    # --- marcaciones ---
    def check(self, token, kind, employee_id):
        return self._call("POST", f"/attendance/{kind}", token, json={"employee_id": employee_id})

    def attendance(self, token, employee_id=None, date_from=None, date_to=None):
        params = {k: v for k, v in {"employee_id": employee_id, "date_from": date_from, "date_to": date_to}.items() if v}
        return self._call("GET", "/attendance", token, params=params)

    # --- vacaciones ---
    def vacation_balance(self, token, employee_id):
        return self._call("GET", f"/employees/{employee_id}/vacations", token)

    def register_vacation(self, token, employee_id, start_date, end_date):
        return self._call(
            "POST",
            f"/employees/{employee_id}/vacations",
            token,
            json={"start_date": start_date, "end_date": end_date},
        )

    # --- planilla ---
    def payrolls(self, token):
        return self._call("GET", "/payroll", token)

    def payroll(self, token, payroll_id):
        return self._call("GET", f"/payroll/{payroll_id}", token)

    def generate_payroll(self, token, period):
        return self._call("POST", "/payroll", token, json={"period": period})