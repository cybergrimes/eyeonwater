"""Tests for the local patch to the vendored pyonwater (see its VENDORED.md)."""

import json
import logging
from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.eyeonwater.pyonwater import EyeOnWaterAPIError, MeterReader

ACCOUNT = {"full_name": "Jane Example", "billing_address": "123 Sample St"}


@pytest.mark.asyncio
async def test_meter_info_validation_error_has_no_payload(caplog) -> None:
    """The exception names the broken field but carries no account data."""
    source = {
        "register_0": {
            "latest_read": {
                "full_read": None,
                "units": "GAL",
                "read_time": "2026-12-16T06:00:00",
            },
        },
        "account": ACCOUNT,
    }
    client = MagicMock()
    client.request = AsyncMock(
        return_value=json.dumps(
            {"elastic_results": {"hits": {"hits": [{"_source": source}]}}},
        ),
    )
    reader = MeterReader(meter_uuid="uuid", meter_id="id")

    with (
        caplog.at_level(logging.DEBUG, logger="custom_components.eyeonwater"),
        pytest.raises(EyeOnWaterAPIError) as err,
    ):
        await reader.read_meter_info(client)

    message = str(err.value)
    assert "register_0.latest_read.full_read" in message
    assert "Jane Example" not in message
    assert "123 Sample St" not in message
    loud = [r for r in caplog.records if r.levelno >= logging.WARNING]
    assert not any("Jane Example" in r.getMessage() for r in loud)
    assert any(
        "Jane Example" in r.getMessage()
        for r in caplog.records
        if r.levelno == logging.DEBUG
    )


def test_unsupported_export_url_not_in_message() -> None:
    """Export URLs (which may be signed) stay out of the exception message."""
    with pytest.raises(EyeOnWaterAPIError) as err:
        MeterReader.normalize_export_path("ftp://host/file?token=abc")
    assert "token=abc" not in str(err.value)
