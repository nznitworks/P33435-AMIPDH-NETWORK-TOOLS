"""Async service functions for HTTP, DNS, and TCP diagnostics."""

import asyncio
import socket
import time

import httpx

from app.schemas.checks import (
    DnsCheckRequest,
    DnsCheckResponse,
    EgressCheckRequest,
    EgressCheckResponse,
    EgressUrlResult,
    HttpCheckRequest,
    HttpCheckResponse,
    TcpCheckRequest,
    TcpCheckResponse,
)


async def check_http(payload: HttpCheckRequest) -> HttpCheckResponse:
    """Execute an HTTP request and validate expected status code."""
    started = time.perf_counter()
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=payload.timeout_seconds) as client:
            response = await client.get(str(payload.url))
        latency_ms = (time.perf_counter() - started) * 1000
        is_expected = response.status_code == payload.expected_status
        detail = (
            f"Received expected status {payload.expected_status}."
            if is_expected
            else f"Expected {payload.expected_status}, got {response.status_code}."
        )
        return HttpCheckResponse(
            ok=is_expected,
            url=str(payload.url),
            status_code=response.status_code,
            latency_ms=round(latency_ms, 2),
            detail=detail,
        )
    except httpx.HTTPError as exc:
        return HttpCheckResponse(
            ok=False,
            url=str(payload.url),
            detail=f"HTTP check failed: {exc}",
        )


async def check_egress_urls(payload: EgressCheckRequest) -> EgressCheckResponse:
    """Check outbound reachability to a set of URLs from within the namespace."""
    results: list[EgressUrlResult] = []

    async with httpx.AsyncClient(follow_redirects=True, timeout=payload.timeout_seconds) as client:
        for url in payload.urls:
            started = time.perf_counter()
            try:
                response = await client.get(str(url))
                latency_ms = (time.perf_counter() - started) * 1000
                is_expected = response.status_code == payload.expected_status
                detail = (
                    f"Received expected status {payload.expected_status}."
                    if is_expected
                    else f"Expected {payload.expected_status}, got {response.status_code}."
                )
                results.append(
                    EgressUrlResult(
                        url=str(url),
                        ok=is_expected,
                        status_code=response.status_code,
                        latency_ms=round(latency_ms, 2),
                        detail=detail,
                    )
                )
            except httpx.HTTPError as exc:
                results.append(
                    EgressUrlResult(
                        url=str(url),
                        ok=False,
                        detail=f"HTTP check failed: {exc}",
                    )
                )

    success_count = sum(1 for result in results if result.ok)
    failure_count = len(results) - success_count
    return EgressCheckResponse(
        ok=failure_count == 0,
        total=len(results),
        success_count=success_count,
        failure_count=failure_count,
        results=results,
        detail="All outbound URL checks passed." if failure_count == 0 else "One or more outbound URL checks failed.",
    )


async def check_dns(payload: DnsCheckRequest) -> DnsCheckResponse:
    """Resolve A/AAAA records using the system resolver."""
    family = socket.AF_INET if payload.record_type == "A" else socket.AF_INET6
    try:
        loop = asyncio.get_running_loop()
        infos = await loop.getaddrinfo(payload.hostname, None, family=family, type=socket.SOCK_STREAM)
        addresses = sorted({item[4][0] for item in infos})
        return DnsCheckResponse(
            ok=len(addresses) > 0,
            hostname=payload.hostname,
            record_type=payload.record_type,
            addresses=addresses,
            detail="Resolution successful." if addresses else "No address returned.",
        )
    except socket.gaierror as exc:
        return DnsCheckResponse(
            ok=False,
            hostname=payload.hostname,
            record_type=payload.record_type,
            detail=f"DNS lookup failed: {exc}",
        )


async def check_tcp(payload: TcpCheckRequest) -> TcpCheckResponse:
    """Attempt TCP socket connection and capture latency."""
    started = time.perf_counter()
    writer = None
    try:
        _, writer = await asyncio.wait_for(
            asyncio.open_connection(payload.host, payload.port),
            timeout=payload.timeout_seconds,
        )
        latency_ms = (time.perf_counter() - started) * 1000
        return TcpCheckResponse(
            ok=True,
            host=payload.host,
            port=payload.port,
            latency_ms=round(latency_ms, 2),
            detail="TCP connection established.",
        )
    except (TimeoutError, OSError) as exc:
        return TcpCheckResponse(
            ok=False,
            host=payload.host,
            port=payload.port,
            detail=f"TCP check failed: {exc}",
        )
    finally:
        if writer is not None:
            writer.close()
            await writer.wait_closed()
