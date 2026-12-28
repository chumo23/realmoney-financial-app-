"""The one door on the home network: pairing a phone and swapping changes with it.

It answers only two sealed requests. Without the key that a phone got by scanning the code on this PC's
screen, a request cannot be read and gets the same refusal whatever it says. The app's own service stays
closed to the network.
"""

import base64
import hashlib
import hmac
import ipaddress
import json
import logging
import secrets
import socket
import threading
import time
import uuid
from collections.abc import Callable
from typing import Any

import uvicorn
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from fastapi import FastAPI, Request, Response
from fastapi.concurrency import run_in_threadpool

from finance import changes, merge
from finance.changes import Change
from finance.errors import UserError
from finance.store import Store, sql

log = logging.getLogger("finance.phone")
PORT = 5211
PAIR_SECONDS = 300
MAX_BODY = 60_000_000
FAULTS = (ValueError, TypeError, KeyError, AttributeError, sql.DatabaseError)


def b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def derive(secret: bytes, salt: bytes, purpose: str, size: int = 32) -> bytes:
    return HKDF(hashes.SHA256(), size, salt, f"capitalworld {purpose}".encode()).derive(secret)


def seal(key: bytes, purpose: str, message: Any) -> str:
    """Encrypt a message. The purpose is checked on opening, so an answer cannot be passed off as a request."""
    nonce = secrets.token_bytes(12)
    return b64(nonce + AESGCM(key).encrypt(nonce, changes.compact(message).encode(), purpose.encode()))


def unseal(key: bytes, purpose: str, text: str) -> Any:
    data = unb64(text)
    return json.loads(AESGCM(key).decrypt(data[:12], data[12:], purpose.encode()))


def addresses() -> list[str]:
    """This PC's addresses on private networks, the one in use first."""
    found = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))  # sends nothing: it only asks Windows which way it would go
            found.append(s.getsockname()[0])
        except OSError:
            pass
    try:
        found += [str(a[4][0]) for a in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)]
    except OSError:
        pass
    usable = [a for a in dict.fromkeys(found) if _at_home(a) and not ipaddress.ip_address(a).is_loopback]
    return usable[:2]


def _at_home(address: str) -> bool:
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return False
    return ip.is_private


class Pairing:
    """One offer to pair, open for five minutes and for the first phone that answers."""

    def __init__(self, now: float):
        self.id, self.secret = str(uuid.uuid4()), secrets.token_bytes(16)
        self.ends = now + PAIR_SECONDS
        self.private = ec.generate_private_key(ec.SECP256R1())
        self.state = "waiting"
        self.phone: dict[str, str] = {}
        self.key = b""

    @property
    def public(self) -> bytes:
        return self.private.public_key().public_bytes(
            serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)

    @property
    def tag(self) -> str:
        """Names this offer without giving away its secret."""
        return hashlib.sha256(b"capitalworld offer" + self.secret).hexdigest()[:32]

    def meet(self, theirs: str, name: str) -> None:
        """Work out the lasting key. Whoever only sees the code on the screen later cannot."""
        point = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), unb64(theirs))
        self.key = derive(self.private.exchange(ec.ECDH(), point), self.secret, "key")
        self.phone = {"public": theirs, "name": name.strip()[:40] or "Phone"}
        self.state = "asking"

    @property
    def digits(self) -> str:
        number = int.from_bytes(derive(self.key, self.secret, "digits", 4), "big") % 1_000_000
        return f"{number:06}"


class Phone:
    """The paired phone, if there is one. Kept in the encrypted records file and never in a backup."""

    def __init__(self, store: Store, clock: Callable[[], float] = time.monotonic, port: int = PORT):
        self.store, self.clock, self.port = store, clock, port
        self.offer: Pairing | None = None
        self.lock = threading.RLock()
        self.server: uvicorn.Server | None = None

    # What the PC's screens ask

    def _saved(self, con: Any) -> dict[str, Any] | None:
        row = con.execute("SELECT value FROM meta WHERE key = 'phone'").fetchone()
        return json.loads(row[0]) if row else None

    def _save(self, con: Any, phone: dict[str, Any]) -> None:
        con.execute("INSERT OR REPLACE INTO meta VALUES ('phone', ?)", (json.dumps(phone),))

    def status(self) -> dict[str, Any]:
        with self.lock:
            with self.store.read() as con:
                saved = self._saved(con)
            offer = self._open_offer()
            return {
                "phone": {k: saved.get(k) for k in ("name", "paired_at", "synced_at", "problem")} if saved else None,
                "offer": offer and {
                    "state": offer.state, "name": offer.phone.get("name"),
                    "digits": offer.digits if offer.key else None,
                    "link": self._link(offer),
                    "seconds": max(int(offer.ends - self.clock()), 0),
                },
                "addresses": [f"{a}:{self.port}" for a in addresses()],
            }

    def _link(self, offer: Pairing) -> str:
        return f"capitalworld://pair?a={','.join(addresses())}&p={self.port}&s={b64(offer.secret)}"

    def _open_offer(self) -> Pairing | None:
        if self.offer and self.clock() > self.offer.ends:
            self.offer = None
        return self.offer

    def start_pairing(self) -> None:
        with self.lock:
            with self.store.read() as con:
                if self._saved(con):
                    raise UserError("Remove the paired phone first.")
            if not addresses():
                raise UserError("This PC is not on a home network. Connect it to your Wi-Fi first.")
            self.offer = Pairing(self.clock())
            self.open()

    def decide(self, allow: bool) -> None:
        with self.lock:
            offer = self._open_offer()
            if offer is None or offer.state != "asking":
                raise UserError("No phone is waiting. Show a new code and scan it again.", 409)
            if not allow:
                self.offer = None
                self.close_if_unused()
                return
            with self.store.write() as con:
                self._save(con, {"id": offer.id, "key": b64(offer.key), "name": offer.phone["name"],
                                 "paired_at": changes.now(), "synced_at": None, "problem": None})
                me = changes.this_device(con)
                if not changes.of_item(con, "device", me):
                    changes.write(con, "device", me, {"name": "PC"})
            offer.state = "allowed"

    def cancel(self) -> None:
        with self.lock:
            self.offer = None
            self.close_if_unused()

    def remove(self) -> None:
        with self.lock:
            with self.store.write() as con:
                con.execute("DELETE FROM meta WHERE key = 'phone'")
            self.cancel()

    # What the phone asks

    def pair(self, body: dict[str, Any]) -> str | None:
        with self.lock:
            offer = self._open_offer()
            if offer is None or not hmac.compare_digest(str(body.get("offer", "")).encode(), offer.tag.encode()):
                return None
            asked = unseal(derive(offer.secret, b"", "code"), "pair", str(body["sealed"]))
            if offer.state == "waiting":
                offer.meet(asked["public"], str(asked["name"]))
            elif asked["public"] != offer.phone["public"]:
                return None
            answer = {"state": offer.state, "public": b64(offer.public)}
            if offer.state == "allowed":
                answer["id"] = offer.id
            return seal(derive(offer.secret, b"", "code"), "paired", answer)

    def sync(self, body: dict[str, Any]) -> str | None:
        with self.lock:
            with self.store.read() as con:
                phone = self._saved(con)
            if phone is None or not hmac.compare_digest(str(body.get("phone", "")).encode(), phone["id"].encode()):
                return None
            key = unb64(phone["key"])
            asked = unseal(key, "sync", str(body["sealed"]))
            self.offer = None  # the phone has its key, so the code on the screen is spent
            if asked.get("fill") and not self._fill(asked, phone):
                return seal(key, "synced", {"to": asked["ask"], "refused": True})
            return seal(key, "synced", self._swap(asked, phone))

    def _fill(self, asked: dict[str, Any], phone: dict[str, Any]) -> bool:
        """A new or erased PC takes over the phone's records. One that has other entries refuses."""
        with self.store.read() as con:
            if con.execute("SELECT 1 FROM change WHERE kind = 'entry'").fetchone():
                mine = changes.seen(con)  # the phone asks again if the first answer got lost
                return all(mine.get(d, 0) >= n for d, n in asked["seen"].items())
        try:
            self.store.adopt([Change(**c) for c in asked["changes"]])
        except UserError:
            return False
        with self.store.write() as con:
            self._save(con, phone)
            changes.write(con, "device", changes.this_device(con), {"name": "PC"})
        return True

    def _swap(self, asked: dict[str, Any], phone: dict[str, Any]) -> dict[str, Any]:
        with self.store.read() as con:
            con.execute("BEGIN IMMEDIATE")
            try:
                theirs = {str(d): int(n) for d, n in asked["seen"].items()}
                got = merge.bring_in(con, [Change(**c) for c in asked["changes"]])
                merge.verify(con)
                for c in asked["changes"]:
                    theirs[c["device"]] = max(theirs.get(c["device"], 0), c["seq"])
                # The phone compares the fingerprint after each sync and says here if the last one differed.
                phone |= {"synced_at": changes.now(), "problem": "differs" if asked.get("differs") else None}
                self._save(con, phone)
                answer = {
                    "to": asked["ask"], "got": got, "seen": changes.seen(con),
                    "changes": [c._asdict() for c in merge.missing(con, theirs)],
                    "fingerprint": merge.fingerprint(con), "addresses": addresses(),
                }
                con.execute("COMMIT")
                return answer
            except FAULTS as error:
                con.execute("ROLLBACK")
                log.error("A sync was refused: %s", type(error).__name__)
        with self.store.write() as con:
            self._save(con, {**phone, "problem": "refused"})
        return {"to": asked["ask"], "refused": True}

    # The door

    def app(self) -> FastAPI:
        app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

        @app.post("/{what}")
        async def door(what: str, request: Request) -> Response:
            if request.client is None or not _at_home(request.client.host) or what not in ("pair", "sync"):
                return Response(status_code=403)
            parts, size = [], 0
            async for part in request.stream():
                size += len(part)
                if size > (MAX_BODY if what == "sync" else 4_000):
                    return Response(status_code=403)
                parts.append(part)
            data = b"".join(parts)
            work = self.pair if what == "pair" else self.sync
            try:
                answer = await run_in_threadpool(lambda: work(json.loads(data)))
            except (InvalidTag, RecursionError, UserError, *FAULTS):
                answer = None
            except Exception as error:  # noqa: BLE001
                log.error("A phone request failed: %s", type(error).__name__)
                answer = None
            return Response(answer, media_type="text/plain") if answer else Response(status_code=403)

        return app

    def open(self) -> None:
        with self.lock:
            if self.server is not None:
                return
            config = uvicorn.Config(self.app(), host="0.0.0.0", port=self.port, access_log=False,  # nosec B104
                                    log_level="warning", server_header=False, limit_concurrency=8)
            self.server = uvicorn.Server(config)
            threading.Thread(target=self.server.run, daemon=True).start()

    def open_if_paired(self) -> None:
        with self.store.read() as con:
            paired = self._saved(con) is not None
        if paired:
            self.open()

    def close_if_unused(self) -> None:
        with self.store.read() as con:
            paired = self._saved(con) is not None
        if self.server is not None and not paired and self.offer is None:
            self.server.should_exit = True
            self.server = None
