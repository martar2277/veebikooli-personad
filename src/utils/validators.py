"""Data validation utilities."""

from typing import List, Optional, Set
import pandas as pd


class ValidationError(Exception):
    """Raised when data validation fails."""
    pass


def validate_dataframe(
    df: pd.DataFrame,
    required_columns: Optional[List[str]] = None,
    min_rows: int = 1
) -> None:
    """
    Validate DataFrame structure and content.

    Args:
        df: DataFrame to validate
        required_columns: List of required column names
        min_rows: Minimum number of rows required

    Raises:
        ValidationError: If validation fails
    """
    if df is None:
        raise ValidationError("DataFrame is None")

    if df.empty:
        raise ValidationError("DataFrame is empty")

    if len(df) < min_rows:
        raise ValidationError(f"DataFrame has {len(df)} rows, minimum {min_rows} required")

    if required_columns:
        missing_cols = set(required_columns) - set(df.columns)
        if missing_cols:
            raise ValidationError(f"Missing required columns: {missing_cols}")


def validate_profile_structure(profile_dict: dict, expected_keys: Set[str]) -> bool:
    """
    Validate profile dictionary has expected keys.

    Args:
        profile_dict: Profile dictionary from LLM response
        expected_keys: Set of expected key names

    Returns:
        True if valid, False otherwise
    """
    if not isinstance(profile_dict, dict):
        return False

    return expected_keys.issubset(profile_dict.keys())


def validate_csv_file(file_path: str, required_columns: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Validate and load CSV file.

    Args:
        file_path: Path to CSV file
        required_columns: List of required column names

    Returns:
        Loaded DataFrame

    Raises:
        ValidationError: If file invalid or missing required columns
    """
    try:
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        raise ValidationError(f"CSV file not found: {file_path}")
    except Exception as e:
        raise ValidationError(f"Error reading CSV file: {e}")

    validate_dataframe(df, required_columns)
    return df


def validate_json_response(raw_text: str, expected_keys: Set[str]) -> tuple[bool, Optional[dict], str]:
    """
    Validate JSON response from LLM.

    Args:
        raw_text: Raw JSON text
        expected_keys: Set of expected top-level keys

    Returns:
        Tuple of (is_valid, parsed_dict, error_message)
    """
    import json

    try:
        obj = json.loads(raw_text)

        if not isinstance(obj, dict):
            return False, None, "Response is not a JSON object"

        if not expected_keys.issubset(obj.keys()):
            missing = expected_keys - obj.keys()
            return False, None, f"Missing required keys: {missing}"

        return True, obj, ""

    except json.JSONDecodeError as e:
        return False, None, f"Invalid JSON: {e}"
    except Exception as e:
        return False, None, f"Validation error: {e}"
