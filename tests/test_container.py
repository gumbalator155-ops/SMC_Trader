"""Tests for the DI container."""

from __future__ import annotations

import pytest
from config.settings import AppSettings
from src.core.container import Container
from src.mt5.connector import MT5Connector
from src.data.interfaces import DataProvider
from src.data.providers.mt5_provider import MT5DataProvider


def test_container_singleton():
    """Test that the container returns the same instance (singleton)."""
    settings = AppSettings()
    container = Container(settings)
    
    connector1 = container.get(MT5Connector)
    connector2 = container.get(MT5Connector)
    
    assert connector1 is connector2


def test_container_data_provider():
    """Test that the container provides a DataProvider implementation."""
    settings = AppSettings()
    container = Container(settings)
    
    provider = container.get(DataProvider)
    assert isinstance(provider, MT5DataProvider)


def test_container_settings():
    """Test that the container returns the provided settings."""
    settings = AppSettings()
    container = Container(settings)
    
    retrieved_settings = container.get(AppSettings)
    assert retrieved_settings is settings
