#!/usr/bin/env python3
"""Verify a provably-fair spin result.

    result = SHA256(reveal_block_hash + spin_id) mod 38

The digest is read as a big-endian unsigned integer and reduced mod the
modulus. Because the spec's concatenation is ambiguous, three encodings are
evaluated:

  text        block_hash hex string (as revealed) + UUID string with dashes
  text_hex    block_hash hex string + UUID as 32 hex chars (no dashes)
  binary      raw 32 hash bytes + raw 16 UUID bytes

The `text` variant is treated as canonical (it is the literal reading of the
formula above). `--expect` asserts that canonical value.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import uuid
from dataclasses import dataclass, asdict

MODULUS = 38
DEFAULT_BLOCK_HASH = (
    "000000150cea6a1d56d4329f0fdcb9609cdb0db1ddaad1eaf202b4f4d1637d50"
)
DEFAULT_SPIN_ID = "279619f5-941b-496d-bc3b-d93585e8d94c"


@dataclass(frozen=True)
class Result:
    label: str
    payload: bytes
    digest: bytes
    modulus: int
    value: int

    @property
    def sha256(self) -> str:
        return self.digest.hex()

    @property
    def zero_based(self) -> int:
        return self.value

    @property
    def one_based(self) -> int:
        return self.value + 1


def parse_block_hash(raw: str) -> bytes:
    cleaned = raw.strip().lower()
    if cleaned.startswith("0x"):
        cleaned = cleaned[2:]
    if len(cleaned) != 64:
        raise ValueError(
            f"block hash must be 64 hex chars (32 bytes), got {len(cleaned)}"
        )
    try:
        return bytes.fromhex(cleaned)
    except ValueError as exc:
        raise ValueError(f"block hash is not valid hex: {exc}") from exc


def parse_spin_id(raw: str) -> uuid.UUID:
    try:
        return uuid.UUID(raw.strip())
    except ValueError as exc:
        raise ValueError(f"spin id is not a valid UUID: {exc}") from exc


def digest_mod(payload: bytes, modulus: int) -> tuple[bytes, int]:
    digest = hashlib.sha256(payload).digest()
    if len(digest) != 32:
        raise AssertionError("sha256 produced a non-32-byte digest")
    return digest, int.from_bytes(digest, "big") % modulus


def evaluate(
    block_hash: bytes, spin_uuid: uuid.UUID, modulus: int = MODULUS
) -> list[Result]:
    payloads = [
        ("text", block_hash.hex().encode() + str(spin_uuid).encode()),
        ("text_hex", block_hash.hex().encode() + spin_uuid.hex.encode()),
        ("binary", block_hash + spin_uuid.bytes),
    ]
    results = []
    for label, payload in payloads:
        digest, value = digest_mod(payload, modulus)
        results.append(Result(label, payload, digest, modulus, value))
    return results


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Verify SHA256(block_hash + spin_id) mod N.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--block-hash", default=DEFAULT_BLOCK_HASH,
                        help="revealed block hash, hex")
    parser.add_argument("--spin-id", default=DEFAULT_SPIN_ID,
                        help="spin identifier (UUID)")
    parser.add_argument("--modulus", type=int, default=MODULUS,
                        help="wheel size")
    parser.add_argument("--expect", type=int, default=None,
                        help="assert the canonical result equals this value")
    parser.add_argument("--json", action="store_true",
                        help="emit machine-readable output")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.modulus < 1:
        print("error: --modulus must be >= 1", file=sys.stderr)
        return 2

    try:
        block_hash = parse_block_hash(args.block_hash)
        spin_uuid = parse_spin_id(args.spin_id)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    results = evaluate(block_hash, spin_uuid, args.modulus)
    canonical = results[0]

    if args.expect is not None and canonical.zero_based != args.expect:
        if args.json:
            print(json.dumps({"match": False, "expected": args.expect,
                              "actual": canonical.zero_based}))
        print(
            f"FAIL: expected {args.expect}, got {canonical.zero_based}",
            file=sys.stderr,
        )
        return 1

    if args.json:
        payload = {
            "block_hash": block_hash.hex(),
            "spin_id": str(spin_uuid),
            "modulus": args.modulus,
            "canonical": canonical.label,
            "results": [
                {
                    **asdict(r),
                    "payload": r.payload.hex(),
                    "one_based": r.one_based,
                }
                for r in results
            ],
        }
        print(json.dumps(payload, indent=2))
        return 0

    print(f"block hash : {block_hash.hex()}")
    print(f"spin id    : {spin_uuid}")
    print(f"modulus    : {args.modulus}")
    print()
    print(f"{'encoding':<10} {'sha256':<64} {'mod':>4} {'+1':>4}")
    print("-" * 88)
    for r in results:
        mark = "*" if r is canonical else " "
        print(f"{r.label:<9}{mark} {r.sha256} {r.zero_based:>4} "
              f"{r.one_based:>4}")
    print()
    print(f"canonical result : {canonical.zero_based} "
          f"(zero-based) / {canonical.one_based} (one-based)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
