"""Defensive Input Validation and Sanitization Module."""

import re
from datetime import datetime
from typing import Optional, List, Tuple


def sanitize_string(value: str) -> str:
    """Strips leading/trailing whitespaces and removes control characters."""
    if not value:
        return ""
    # Remove control characters except standard whitespace
    cleaned = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', value)
    return cleaned.strip()


def validate_title(title: str) -> Tuple[bool, str]:
    """Validates reminder title (must not be empty, length between 2 and 100)."""
    sanitized = sanitize_string(title)
    if not sanitized:
        return False, "Title cannot be blank or empty."
    if len(sanitized) < 2:
        return False, "Title must be at least 2 characters long."
    if len(sanitized) > 100:
        return False, "Title cannot exceed 100 characters."
    return True, sanitized


def validate_description(description: str) -> Tuple[bool, str]:
    """Validates reminder description (optional, max 500 characters)."""
    sanitized = sanitize_string(description)
    if len(sanitized) > 500:
        return False, "Description cannot exceed 500 characters."
    return True, sanitized


def validate_date_string(date_str: str, allow_past: bool = True) -> Tuple[bool, Optional[datetime], str]:
    """
    Validates date string in formats:
    - YYYY-MM-DD
    - YYYY-MM-DD HH:MM
    - YYYY-MM-DD HH:MM:SS
    Returns (is_valid, parsed_datetime, error_message).
    """
    cleaned = sanitize_string(date_str)
    if not cleaned:
        return False, None, "Date cannot be empty."

    parsed_dt = None
    formats = ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"]
    for fmt in formats:
        try:
            dt = datetime.strptime(cleaned, fmt)
            if fmt == "%Y-%m-%d":
                dt = dt.replace(hour=23, minute=59, second=59)
            parsed_dt = dt
            break
        except ValueError:
            continue

    if not parsed_dt:
        return False, None, "Invalid date format. Expected 'YYYY-MM-DD' or 'YYYY-MM-DD HH:MM'."

    # Boundary check: year must be reasonable (e.g. 2000 to 2100)
    if parsed_dt.year < 2000 or parsed_dt.year > 2100:
        return False, None, f"Year {parsed_dt.year} is out of realistic range (2000 - 2100)."

    if not allow_past and parsed_dt < datetime.now():
        return False, None, "Due date cannot be set in the past for new reminders."

    return True, parsed_dt, ""


def validate_category(category_str: str, allowed_categories: List[str]) -> Tuple[bool, str]:
    """Validates category against allowed list, case-insensitively."""
    cleaned = sanitize_string(category_str)
    for cat in allowed_categories:
        if cat.lower() == cleaned.lower():
            return True, cat
    return False, f"Invalid category. Allowed: {', '.join(allowed_categories)}"


def validate_priority(priority_str: str, allowed_priorities: List[str]) -> Tuple[bool, str]:
    """Validates priority against allowed list, case-insensitively."""
    cleaned = sanitize_string(priority_str)
    for prio in allowed_priorities:
        if prio.lower() == cleaned.lower():
            return True, prio
    return False, f"Invalid priority. Allowed: {', '.join(allowed_priorities)}"


# --- Centralized Input Wrappers for CLI ---

def prompt_text(prompt_msg: str, min_len: int = 1, max_len: int = 200, allow_blank: bool = False) -> str:
    """Loops until user enters valid text within boundary constraints."""
    while True:
        try:
            val = input(prompt_msg)
            cleaned = sanitize_string(val)
            if allow_blank and not cleaned:
                return ""
            if not cleaned:
                print("  [!] Input cannot be blank. Please try again.")
                continue
            if len(cleaned) < min_len:
                print(f"  [!] Input must be at least {min_len} character(s).")
                continue
            if len(cleaned) > max_len:
                print(f"  [!] Input cannot exceed {max_len} characters.")
                continue
            return cleaned
        except (KeyboardInterrupt, EOFError):
            print("\n  [Operation Cancelled]")
            return ""


def prompt_date(prompt_msg: str, allow_past: bool = True) -> str:
    """Loops until user enters a valid date/datetime string."""
    while True:
        try:
            val = input(prompt_msg)
            if not val.strip():
                print("  [!] Date cannot be blank. Example: 2026-12-15 or 2026-12-15 14:30")
                continue
            is_valid, dt, err = validate_date_string(val, allow_past=allow_past)
            if not is_valid:
                print(f"  [!] {err}")
                continue
            return sanitize_string(val)
        except (KeyboardInterrupt, EOFError):
            print("\n  [Operation Cancelled]")
            return ""


def prompt_choice(prompt_msg: str, choices: List[str], default_index: Optional[int] = 0) -> str:
    """Presents a numbered choice prompt and loops until valid selection."""
    print(prompt_msg)
    for idx, c in enumerate(choices, 1):
        default_marker = " (default)" if default_index is not None and (idx - 1) == default_index else ""
        print(f"    [{idx}] {c}{default_marker}")
    
    while True:
        try:
            resp = input(f"  Enter choice (1-{len(choices)})" + (f" [{default_index + 1}]: " if default_index is not None else ": "))
            resp = resp.strip()
            if not resp and default_index is not None:
                return choices[default_index]
            if resp.isdigit():
                num = int(resp)
                if 1 <= num <= len(choices):
                    return choices[num - 1]
            print(f"  [!] Please enter a valid number between 1 and {len(choices)}.")
        except (KeyboardInterrupt, EOFError):
            print("\n  [Operation Cancelled]")
            return choices[default_index] if default_index is not None else choices[0]


def prompt_int(prompt_msg: str, min_val: int, max_val: int, default: Optional[int] = None) -> int:
    """Loops until user enters a valid integer within [min_val, max_val]."""
    while True:
        try:
            default_str = f" [{default}]" if default is not None else ""
            resp = input(f"{prompt_msg}{default_str}: ").strip()
            if not resp and default is not None:
                return default
            val = int(resp)
            if min_val <= val <= max_val:
                return val
            print(f"  [!] Value must be between {min_val} and {max_val}.")
        except ValueError:
            print("  [!] Invalid numeric value. Please enter an integer.")
        except (KeyboardInterrupt, EOFError):
            print("\n  [Operation Cancelled]")
            return default if default is not None else min_val
