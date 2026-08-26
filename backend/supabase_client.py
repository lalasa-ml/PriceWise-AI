import httpx
import os
from typing import Optional


class SupabaseClient:
    def __init__(self):
        self.url = os.getenv("SUPABASE_URL", "").rstrip("/")
        self.key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

    @property
    def _headers(self):
        return {
            "apikey": self.key,
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json",
        }

    def get_user(self, token: str) -> dict:
        """Verify user token and return user data."""
        r = httpx.get(
            f"{self.url}/auth/v1/user",
            headers={"apikey": self.key, "Authorization": f"Bearer {token}"},
            timeout=10,
        )
        if r.status_code != 200:
            raise Exception(f"Auth failed ({r.status_code})")
        return r.json()

    def get_user_email(self, user_id: str) -> str:
        """Get a user's email by their ID."""
        r = httpx.get(
            f"{self.url}/auth/v1/admin/users/{user_id}",
            headers=self._headers,
            timeout=10,
        )
        if r.status_code == 200:
            return r.json().get("email", "")
        return ""

    def select_one(self, table: str, columns: str = "*", **filters) -> Optional[dict]:
        """Fetch a single row. Returns None if not found."""
        params = {"select": columns}
        for k, v in filters.items():
            params[k] = f"eq.{v}"
        r = httpx.get(
            f"{self.url}/rest/v1/{table}",
            headers={**self._headers, "Accept": "application/vnd.pgrst.object+json"},
            params=params,
            timeout=10,
        )
        if r.status_code in (404, 406):
            return None
        if r.status_code != 200:
            raise Exception(f"Query failed: {r.text}")
        return r.json()

    def select_many(
        self,
        table: str,
        columns: str = "*",
        order: str = None,
        limit: int = None,
        offset: int = None,
        **filters,
    ) -> list:
        """Fetch multiple rows with optional filters, ordering, and pagination."""
        params = {"select": columns}
        for k, v in filters.items():

            if isinstance(v, str) and (
            v.startswith("gte.")
            or v.startswith("lte.")
            or v.startswith("gt.")
            or v.startswith("lt.")
            or v.startswith("neq.")
            or v.startswith("like.")
        ):
                params[k] = v
            else:
                params[k] = f"eq.{v}"
        if order:
            params["order"] = order
        if limit is not None:
            params["limit"] = limit
        if offset is not None:
            params["offset"] = offset
        r = httpx.get(
            f"{self.url}/rest/v1/{table}",
            headers=self._headers,
            params=params,
            timeout=10,
        )
        if r.status_code != 200:
            raise Exception(f"Query failed: {r.text}")
        return r.json() or []

    def insert(self, table: str, data: dict) -> dict:
        """Insert a row and return the created row."""
        r = httpx.post(
            f"{self.url}/rest/v1/{table}",
            headers={**self._headers, "Prefer": "return=representation"},
            json=data,
            timeout=10,
        )
        if r.status_code not in (200, 201):
            raise Exception(f"Insert failed: {r.text}")
        result = r.json()
        return result[0] if isinstance(result, list) else result

    def update(self, table: str, data: dict, **filters) -> list:
        """Update rows matching filters and return updated rows."""
        params = {}
        for k, v in filters.items():
            params[k] = f"eq.{v}"
        r = httpx.patch(
            f"{self.url}/rest/v1/{table}",
            headers={**self._headers, "Prefer": "return=representation"},
            json=data,
            params=params,
            timeout=10,
        )
        if r.status_code not in (200, 204):
            raise Exception(f"Update failed: {r.text}")
        return r.json() if r.text else []