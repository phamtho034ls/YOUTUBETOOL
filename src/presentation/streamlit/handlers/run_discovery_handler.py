from __future__ import annotations

from src.application.dto.requests import NicheDiscoveryRequestDTO
from src.application.dto.responses import NicheDiscoveryResponseDTO
from src.presentation.streamlit.api_client import StreamlitApiClient


class RunDiscoveryHandler:
    def __init__(self, api_client: StreamlitApiClient) -> None:
        self._api_client = api_client

    def handle(self, request: NicheDiscoveryRequestDTO) -> NicheDiscoveryResponseDTO:
        payload = self._api_client.run_discovery(request)
        return NicheDiscoveryResponseDTO.model_validate(payload)
