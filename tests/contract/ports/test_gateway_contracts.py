from __future__ import annotations

import unittest

from src.infrastructure.gateways.clustering_gateway_openai import ClusteringGatewayOpenAI
from src.infrastructure.gateways.keyword_miner_openai import KeywordMinerOpenAIGateway


class TestGatewayContracts(unittest.TestCase):
    def test_keyword_miner_contract_shape(self) -> None:
        gateway = KeywordMinerOpenAIGateway()
        self.assertTrue(callable(getattr(gateway, "mine_keywords", None)))

    def test_cluster_contract_shape(self) -> None:
        gateway = ClusteringGatewayOpenAI()
        self.assertTrue(callable(getattr(gateway, "cluster_keywords", None)))


if __name__ == "__main__":
    unittest.main()
