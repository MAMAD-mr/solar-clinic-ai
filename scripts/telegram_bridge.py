#!/usr/bin/env python3
"""On-demand Telegram bridge for Solar Beauty & Hair Clinic.

Subcommands:
  fetch    Pull new messages from Telegram Bot API into data/telegram_inbox.json
  context  Print live clinic offers, available slots, and critical inventory as JSON
  send     Send a Telegram message and log interaction (optionally booking a slot)
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import openpyxl

try:
    import requests
except ImportError:  # Fallback to stdlib urllib when requests is unavailable
    requests = None

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
ENV_PATH = PROJECT_ROOT / ".env"

OFFERS_PATH = DATA_DIR / "offers.csv"
AVAILABILITY_PATH = DATA_DIR / "availability.json"
EXCEL_PATH = DATA_DIR / "clinic_business_data.xlsx"
OFFSET_PATH = DATA_DIR / "telegram_offset.txt"
TELEGRAM_INBOX_PATH = DATA_DIR / "telegram_inbox.json"
BOOKINGS_INBOX_PATH = DATA_DIR / "bookings_inbox.json"

INVENTORY_SHEET_NAME = "مصرف مواد و انبار"
TEHRAN_TZ = dt.timezone(dt.timedelta(hours=3, minutes=30))
TOKEN_PLACEHOLDER = "PUT_YOUR_BOTFATHER_TOKEN_HERE"


def configure_stdio() -> None:
    """Ensure UTF-8 output on Windows consoles for Persian text."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def now_tehran_iso() -> str:
    """Return current timestamp in Asia/Tehran (+03:30) ISO-8601 format."""
    return dt.datetime.now(TEHRAN_TZ).isoformat(timespec="seconds")


def load_env_file(env_path: Path = ENV_PATH) -> dict[str, str]:
    """Parse key=value pairs from a local .env file using stdlib only."""
    values: dict[str, str] = {}
    if not env_path.exists():
        return values

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1]
        if key:
            values[key] = val
    return values


def get_telegram_config() -> tuple[str, str | None]:
    """Load TELEGRAM_BOT_TOKEN and optional TELEGRAM_PROXY_URL from .env / env."""
    env_values = load_env_file()
    token = os.environ.get("TELEGRAM_BOT_TOKEN") or env_values.get("TELEGRAM_BOT_TOKEN", "")
    proxy_url = os.environ.get("TELEGRAM_PROXY_URL") or env_values.get("TELEGRAM_PROXY_URL", "")

    token = token.strip()
    proxy_url = proxy_url.strip() or None

    if not token or token == TOKEN_PLACEHOLDER:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN در فایل .env تنظیم نشده است. "
            "لطفاً توکن دریافتی از @BotFather را در فایل .env وارد کنید."
        )
    return token, proxy_url


def telegram_api_request(
    method: str,
    token: str,
    proxy_url: str | None = None,
    params: dict[str, Any] | None = None,
    json_body: dict[str, Any] | None = None,
    timeout: int = 20,
) -> dict[str, Any]:
    """Call a Telegram Bot API method using requests (or urllib fallback)."""
    url = f"https://api.telegram.org/bot{token}/{method}"

    if requests is not None:
        proxies = {"http": proxy_url, "https": proxy_url} if proxy_url else None
        try:
            if json_body is not None:
                resp = requests.post(url, json=json_body, proxies=proxies, timeout=timeout)
            else:
                resp = requests.get(url, params=params, proxies=proxies, timeout=timeout)
            data = resp.json()
        except requests.RequestException as exc:
            raise RuntimeError(f"خطا در ارتباط با API تلگرام: {exc}") from exc
    else:
        handlers: list[urllib.request.BaseHandler] = []
        if proxy_url:
            if proxy_url.lower().startswith("socks"):
                raise RuntimeError(
                    "برای استفاده از پروکسی SOCKS نصب کتابخانه requests[socks] لازم است "
                    "یا از پروکسی HTTP در TELEGRAM_PROXY_URL استفاده کنید."
                )
            handlers.append(urllib.request.ProxyHandler({"http": proxy_url, "https": proxy_url}))
        opener = urllib.request.build_opener(*handlers)

        if json_body is not None:
            payload = json.dumps(json_body, ensure_ascii=False).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=payload,
                headers={"Content-Type": "application/json; charset=utf-8"},
                method="POST",
            )
        else:
            query = urllib.parse.urlencode({k: v for k, v in (params or {}).items() if v is not None})
            full_url = f"{url}?{query}" if query else url
            req = urllib.request.Request(full_url, method="GET")

        try:
            with opener.open(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"خطای HTTP {exc.code} از تلگرام: {body}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"خطا در ارتباط با API تلگرام: {exc.reason}") from exc

    if not data.get("ok"):
        desc = data.get("description", "خطای نامشخص از API تلگرام")
        raise RuntimeError(f"پاسخ ناموفق تلگرام ({method}): {desc}")
    return data


def read_json_list(path: Path) -> list[dict[str, Any]]:
    """Read a JSON list from disk, returning [] if missing or empty."""
    if not path.exists():
        return []
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return []
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError(f"انتظار می‌رفت {path} یک آرایه JSON باشد.")
    return data


def write_json(path: Path, data: Any) -> None:
    """Write formatted UTF-8 JSON to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_offset() -> int | None:
    """Read the next Telegram update offset from data/telegram_offset.txt."""
    if not OFFSET_PATH.exists():
        return None
    raw = OFFSET_PATH.read_text(encoding="utf-8").strip()
    if not raw:
        return None
    return int(raw)


def write_offset(next_offset: int) -> None:
    """Persist the next Telegram update offset to data/telegram_offset.txt."""
    OFFSET_PATH.parent.mkdir(parents=True, exist_ok=True)
    OFFSET_PATH.write_text(f"{next_offset}\n", encoding="utf-8")


def parse_number(value: str) -> int | float:
    """Convert numeric CSV strings to int or float cleanly."""
    cleaned = value.strip()
    if "." in cleaned:
        return float(cleaned)
    return int(cleaned)


def load_offers() -> list[dict[str, Any]]:
    """Load the clinic service catalog from data/offers.csv (read-only)."""
    offers: list[dict[str, Any]] = []
    int_fields = {
        "min_price_toman",
        "max_price_toman",
        "base_price_toman",
        "est_material_cost_toman",
        "commission_pct",
        "deposit_pct",
    }
    with OFFERS_PATH.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            item: dict[str, Any] = {}
            for key, val in row.items():
                if key in int_fields:
                    item[key] = int(val)
                elif key == "chair_hours":
                    item[key] = parse_number(val)
                else:
                    item[key] = val.strip() if isinstance(val, str) else val
            offers.append(item)
    return offers


def load_available_slots() -> dict[str, Any]:
    """Load available slots and schedule metadata from data/availability.json."""
    data = json.loads(AVAILABILITY_PATH.read_text(encoding="utf-8"))
    slots = data.get("slots", [])
    available = [slot for slot in slots if slot.get("status") == "available"]
    return {
        "period_label": data.get("period_label"),
        "deposit_policy": data.get("deposit_policy"),
        "telegram_handle": data.get("telegram_handle"),
        "updated_at": data.get("updated_at"),
        "available_count": len(available),
        "available_slots": available,
    }


def _to_number(value: Any) -> float | int | None:
    """Return numeric value or None if non-numeric."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return value
    return None


def load_critical_inventory() -> list[dict[str, Any]]:
    """Read critical items (ending_stock <= threshold) from Excel sheet read-only."""
    wb = openpyxl.load_workbook(EXCEL_PATH, read_only=True, data_only=True)
    try:
        if INVENTORY_SHEET_NAME not in wb.sheetnames:
            raise KeyError(f"شیت «{INVENTORY_SHEET_NAME}» در فایل اکسل یافت نشد.")
        ws = wb[INVENTORY_SHEET_NAME]
        rows = ws.iter_rows(values_only=True)
        header_row = next(rows, None)
        if not header_row:
            return []

        headers = [str(cell).strip() if cell is not None else "" for cell in header_row]
        col_idx = {name: idx for idx, name in enumerate(headers) if name}

        def cell(row: tuple[Any, ...], col_name: str) -> Any:
            idx = col_idx.get(col_name)
            if idx is None or idx >= len(row):
                return None
            return row[idx]

        critical_items: list[dict[str, Any]] = []
        for row in rows:
            if not row or not any(v is not None for v in row):
                continue
            item_code = cell(row, "کد کالا")
            if item_code is None or str(item_code).strip() == "جمع کل":
                continue

            opening = _to_number(cell(row, "موجودی اول دوره"))
            used = _to_number(cell(row, "مصرف دوره"))
            ending = _to_number(cell(row, "موجودی پایان دوره"))
            threshold = _to_number(cell(row, "حد نصاب هشدار"))

            # When Excel formula values are not cached in data_only mode, evaluate E - F.
            if ending is None and opening is not None and used is not None:
                ending = opening - used

            if ending is None or threshold is None:
                continue

            if ending <= threshold:
                status_cell = cell(row, "وضعیت موجودی")
                status_text = (
                    str(status_cell).strip()
                    if status_cell is not None
                    else "نیاز به شارژ فوری"
                )
                critical_items.append(
                    {
                        "item_code": str(item_code).strip(),
                        "item_name": str(cell(row, "نام ماده مصرفی") or "").strip(),
                        "line": str(cell(row, "لاین مرتبط") or "").strip(),
                        "unit": str(cell(row, "واحد") or "").strip(),
                        "opening_stock": opening,
                        "used_stock": used,
                        "ending_stock": ending,
                        "alert_threshold": threshold,
                        "status": status_text,
                    }
                )
        return critical_items
    finally:
        wb.close()


def extract_message_record(update: dict[str, Any]) -> dict[str, Any] | None:
    """Normalize a Telegram update object into a clean inbox record."""
    msg = update.get("message") or update.get("edited_message")
    if not isinstance(msg, dict):
        return None

    chat = msg.get("chat") or {}
    sender = msg.get("from") or {}
    first_name = str(sender.get("first_name") or chat.get("first_name") or "").strip()
    last_name = str(sender.get("last_name") or chat.get("last_name") or "").strip()
    sender_name = " ".join(part for part in (first_name, last_name) if part) or str(
        chat.get("title") or ""
    ).strip()

    username = str(sender.get("username") or chat.get("username") or "").strip()
    text = msg.get("text")
    if text is None:
        text = msg.get("caption")
    if text is None:
        text = "[پیام غیرمتنی]"

    unix_date = msg.get("date")
    if isinstance(unix_date, (int, float)):
        iso_date = dt.datetime.fromtimestamp(unix_date, tz=TEHRAN_TZ).isoformat(timespec="seconds")
    else:
        iso_date = now_tehran_iso()

    return {
        "update_id": update.get("update_id"),
        "chat_id": chat.get("id"),
        "sender_name": sender_name,
        "username": username,
        "text": str(text),
        "date": iso_date,
    }


def cmd_fetch(_args: argparse.Namespace) -> int:
    """Fetch new Telegram messages, persist offset & inbox, and print them."""
    token, proxy_url = get_telegram_config()
    offset = read_offset()

    params: dict[str, Any] = {"timeout": 5}
    if offset is not None:
        params["offset"] = offset

    response = telegram_api_request("getUpdates", token, proxy_url=proxy_url, params=params)
    updates = response.get("result", [])

    inbox = read_json_list(TELEGRAM_INBOX_PATH)
    existing_ids = {item.get("update_id") for item in inbox if item.get("update_id") is not None}

    new_records: list[dict[str, Any]] = []
    max_update_id: int | None = None

    for update in updates:
        uid = update.get("update_id")
        if isinstance(uid, int):
            max_update_id = uid if max_update_id is None else max(max_update_id, uid)

        record = extract_message_record(update)
        if record is None:
            continue
        if record["update_id"] not in existing_ids:
            inbox.append(record)
            new_records.append(record)
            existing_ids.add(record["update_id"])

    if new_records:
        write_json(TELEGRAM_INBOX_PATH, inbox)
    if max_update_id is not None:
        write_offset(max_update_id + 1)

    output = {
        "fetched_at": now_tehran_iso(),
        "new_messages_count": len(new_records),
        "new_messages": new_records,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


def cmd_context(_args: argparse.Namespace) -> int:
    """Print live clinic offers, available slots, and critical inventory as JSON."""
    offers = load_offers()
    availability = load_available_slots()
    critical_inventory = load_critical_inventory()

    summary = {
        "generated_at": now_tehran_iso(),
        "clinic": "مرکز تخصصی پوست، مو و احیا سولار",
        "offers_count": len(offers),
        "offers": offers,
        "availability": availability,
        "critical_inventory_count": len(critical_inventory),
        "critical_inventory": critical_inventory,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def reserve_slot_in_availability(slot_id: str) -> dict[str, Any]:
    """Mark an available slot as booked in data/availability.json and update summary."""
    data = json.loads(AVAILABILITY_PATH.read_text(encoding="utf-8"))
    slots = data.get("slots", [])

    target_slot: dict[str, Any] | None = None
    for slot in slots:
        if slot.get("slot_id") == slot_id:
            target_slot = slot
            break

    if target_slot is None:
        raise ValueError(f"اسلات نوبت با شناسه «{slot_id}» در availability.json یافت نشد.")
    if target_slot.get("status") != "available":
        raise ValueError(
            f"اسلات «{slot_id}» در وضعیت «{target_slot.get('status')}» است و قابل رزرو نیست."
        )

    target_slot["status"] = "booked"
    available_count = sum(1 for slot in slots if slot.get("status") == "available")
    booked_count = sum(1 for slot in slots if slot.get("status") == "booked")

    summary = data.setdefault("summary", {})
    summary["total_slots"] = len(slots)
    summary["available_slots"] = available_count
    summary["booked_slots"] = booked_count
    data["updated_at"] = now_tehran_iso()

    write_json(AVAILABILITY_PATH, data)
    return target_slot


def validate_slot_available(slot_id: str) -> None:
    """Verify the target slot exists and is available before sending a booking reply."""
    data = json.loads(AVAILABILITY_PATH.read_text(encoding="utf-8"))
    for slot in data.get("slots", []):
        if slot.get("slot_id") == slot_id:
            if slot.get("status") != "available":
                raise ValueError(
                    f"اسلات «{slot_id}» در وضعیت «{slot.get('status')}» است و قابل رزرو نیست."
                )
            return
    raise ValueError(f"اسلات نوبت با شناسه «{slot_id}» در availability.json یافت نشد.")


def cmd_send(args: argparse.Namespace) -> int:
    """Send a Telegram message, log it in bookings_inbox.json, and optionally book a slot."""
    token, proxy_url = get_telegram_config()
    if args.booking_slot:
        validate_slot_available(args.booking_slot)

    payload = {
        "chat_id": args.chat_id,
        "text": args.text,
    }
    response = telegram_api_request("sendMessage", token, proxy_url=proxy_url, json_body=payload)
    sent_message = response.get("result", {})

    booked_slot_details: dict[str, Any] | None = None
    if args.booking_slot:
        booked_slot_details = reserve_slot_in_availability(args.booking_slot)

    log_entry: dict[str, Any] = {
        "timestamp": now_tehran_iso(),
        "chat_id": args.chat_id,
        "text": args.text,
        "telegram_message_id": sent_message.get("message_id"),
        "booking_slot": args.booking_slot,
        "slot_status_updated": bool(args.booking_slot),
    }
    if booked_slot_details is not None:
        log_entry["slot_details"] = {
            "slot_id": booked_slot_details.get("slot_id"),
            "date": booked_slot_details.get("date"),
            "date_fa": booked_slot_details.get("date_fa"),
            "day_name": booked_slot_details.get("day_name"),
            "time": booked_slot_details.get("time"),
            "line": booked_slot_details.get("line"),
            "specialist": booked_slot_details.get("specialist"),
            "status": booked_slot_details.get("status"),
        }

    bookings = read_json_list(BOOKINGS_INBOX_PATH)
    bookings.append(log_entry)
    write_json(BOOKINGS_INBOX_PATH, bookings)

    print(json.dumps(log_entry, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build CLI argument parser for telegram_bridge."""
    parser = argparse.ArgumentParser(
        description="پل تلگرام کلینیک تخصصی پوست، مو و احیا سولار (On-Demand)"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    fetch_parser = subparsers.add_parser("fetch", help="دریافت پیام‌های جدید از تلگرام")
    fetch_parser.set_defaults(func=cmd_fetch)

    context_parser = subparsers.add_parser(
        "context", help="نمایش وضعیت زنده خدمات، نوبت‌ها و انبار کلینیک"
    )
    context_parser.set_defaults(func=cmd_context)

    send_parser = subparsers.add_parser("send", help="ارسال پاسخ به مشتری و ثبت تعامل/نوبت")
    send_parser.add_argument("--chat-id", required=True, help="شناسه چت تلگرام مشتری")
    send_parser.add_argument("--text", required=True, help="متن پیام فارسی برای ارسال")
    send_parser.add_argument(
        "--booking-slot",
        default=None,
        help="شناسه اختیاری اسلات نوبت برای تغییر وضعیت به booked (مثلاً SLR-0805-1530)",
    )
    send_parser.set_defaults(func=cmd_send)

    return parser


def main() -> int:
    configure_stdio()
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
