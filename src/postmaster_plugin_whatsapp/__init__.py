"""Inert development-only source adapters for future Postmaster v10 WhatsApp WIT.

This Python package is NOT a v10 executable plugin, does not pair accounts,
and never opens sockets or reads private Postmaster Core files.
"""
from .media_intent import (
    MediaIntentDenied,MediaProviderDescriptor,OriginalMediaBrokerIntent,
)
__all__=("MediaIntentDenied","MediaProviderDescriptor","OriginalMediaBrokerIntent")
