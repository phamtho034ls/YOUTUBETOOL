"""
Backward-compatible entrypoint delegating to Niche Discovery Pipeline V2.
"""

from __future__ import annotations

from autokey.niche_discovery_pipeline import NicheDiscoveryResult, run_niche_discovery


def run_pipeline(topic: str) -> NicheDiscoveryResult:
    return run_niche_discovery(topic)


if __name__ == "__main__":
    import sys

    topic_arg = sys.argv[1] if len(sys.argv) > 1 else "smart home gadgets"
    print(run_pipeline(topic_arg))
