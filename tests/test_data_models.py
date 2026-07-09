"""Tests for data models."""

from __future__ import annotations

import pytest
from datetime import datetime
from src.data.models import Bar, Tick


def test_bar_creation():
    """Test that a Bar can be created correctly."""
    now = datetime.now()
    bar = Bar(
        time=now,
        open=1.1,
        high=1.2,
        low=1.0,
        close=1.15,
        tick_volume=100,
        spread=10,
        real_volume=50,
    )
    assert bar.time == now
    assert bar.open == 1.1
    assert bar.high == 1.2
    assert bar.low == 1.0
    assert bar.close == 1.15
    assert bar.tick_volume == 100
    assert bar.spread == 10
    assert bar.real_volume == 50


def test_tick_creation():
    """Test that a Tick can be created correctly."""
    now = datetime.now()
    tick = Tick(
        time=now,
        bid=1.1,
        ask=1.11,
        last=1.105,
        volume=10,
        flags=0,
    )
    assert tick.time == now
    assert tick.bid == 1.1
    assert tick.ask == 1.11
    assert tick.last == 1.105
    assert tick.volume == 10
    assert tick.flags == 0
